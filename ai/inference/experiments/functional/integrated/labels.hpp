#pragma once
#include "common.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <numeric>
#include <random>
#include <utility>

namespace fc {
namespace label_search {
using Labels = std::vector<int>;
using Histogram = std::array<int, 16>;
using Row = std::array<int16_t, 128>;

inline int mode(const Histogram &h) {
  return int(std::max_element(h.begin(), h.end()) - h.begin());
}

// Learn groups from the same 128 reference Entities in every row.
inline Labels cluster(const std::vector<Row> &rows, int k, bool numeric) {
  const int n = rows.size();
  Labels id(n), distance(n, 1 << 24);
  std::vector<Row> centers(k);
  std::mt19937 rng(192);
  auto assign = [&](int c) {
    for (int i = 0; i < n; i++) {
      int cost = 0;
      if (numeric) {
        for (int j = 0; j < 128; j++) {
          int d = rows[i][j] - centers[c][j];
          cost += d * d;
        }
      } else {
        for (int j = 0; j < 128; j++)
          cost += rows[i][j] != centers[c][j];
      }
      if (cost < distance[i]) {
        distance[i] = cost;
        id[i] = c;
      }
    }
  };
  centers[0] = rows[0];
  assign(0);
  for (int c = 1; c < k; c++) {
    auto weight = [&](int i) -> uint64_t {
      return numeric ? distance[i] : uint64_t(distance[i]) * distance[i];
    };
    uint64_t total = 0;
    for (int i = 0; i < n; i++)
      total += weight(i);
    if (!total)
      break;
    uint64_t r = rng();
    r = ((r << 32) | rng()) % total;
    int point = 0;
    while (r >= weight(point)) {
      r -= weight(point);
      point++;
    }
    centers[c] = rows[point];
    assign(c);
  }
  for (int iter = 0; iter < 5; iter++) {
    auto before = id;
    std::vector<std::array<Histogram, 128>> hist(k);
    Labels count(k);
    for (int i = 0; i < n; i++) {
      count[id[i]]++;
      for (int j = 0; j < 128; j++)
        hist[id[i]][j][rows[i][j]]++;
    }
    std::fill(distance.begin(), distance.end(), 1 << 24);
    for (int c = 0; c < k; c++) {
      if (count[c] == 0)
        continue;
      for (int j = 0; j < 128; j++) {
        auto &h = hist[c][j];
        int sum = 0;
        for (int v = 0; v < 16; v++)
          sum += v * h[v];
        centers[c][j] = numeric ? (sum + count[c] / 2) / count[c] : mode(h);
      }
      assign(c);
    }
    if (id == before)
      break;
  }
  return id;
}

inline double bits(const Histogram &hist) {
  int n = 0;
  double subtotal = 0;
  for (int count : hist)
    if (count) {
      n += count;
      subtotal += count * std::log2(count);
    }
  return n ? n * std::log2(n) - subtotal : 0;
}

struct Search {
  const Table &table;
  std::vector<Row> rows;
  std::array<int, 128> refs;
  std::vector<Point> sample;
  explicit Search(const Table &data) : table(data), rows(data.n) {
    int n = table.n;
    std::mt19937 rng(713);
    for (int j = 0; j < 128; j++) {
      int a = j * n / 128, b = (j + 1) * n / 128;
      refs[j] = a + int(rng() % std::max(1, b - a));
      for (int i = 0; i < n; i++)
        rows[i][j] = table.get(i, refs[j]);
    }
    for (int j = 0; j < 8192; j++) {
      int a = rng() % n, b = rng() % (n - 1);
      b += (b >= a);
      if (a > b)
        std::swap(a, b);
      sample.push_back({a, b, 0, 0, table.get(a, b)});
    }
  }
  // Estimate the residual cost if a different function is used in each group
  // pair.
  double groupCost(const Labels &id, int count) const {
    std::vector<std::array<Histogram, 4>> groups(count * count);
    for (auto [a, b, x, y, v] : sample) {
      int l = id[a], r = id[b];
      if (l > r)
        std::swap(l, r);
      auto &h = groups[l * count + r];
      h[0][v]++;
      h[1][(v - a - b) & 15]++;
      h[2][(v + a - b) & 15]++;
      h[3][(v - (a ^ b)) & 15]++;
    }
    double total = 0;
    for (auto &hist : groups)
      if (std::accumulate(hist[0].begin(), hist[0].end(), 0)) {
        total += 48 + std::min({bits(hist[0]), bits(hist[1]), bits(hist[2]),
                                bits(hist[3])});
      }
    return total;
  }
  // Estimate whole-table coding cost using the proposed numbers as coordinates.
  double formulaCost(const Labels &id) const {
    std::array<Histogram, 6> hist{};
    for (auto [a, b, x, y, v] : sample) {
      x = id[a];
      y = id[b];
      hist[0][(v - x - y) & 15]++;
      hist[1][(v - (x ^ y)) & 15]++;
      hist[2][(v - std::abs(x - y)) & 15]++;
      hist[3][(v - std::max(x, y)) & 15]++;
      hist[4][(v - std::min(x, y)) & 15]++;
      hist[5][(v - std::popcount(unsigned(x ^ y))) & 15]++;
    }
    double score = 1e9;
    for (const auto &h : hist)
      score = std::min(score, bits(h));
    return score;
  }
  // A reference row supplies noisy coordinates up to an additive constant.
  Labels arithmetic(int anchor, bool useXor) const {
    Labels x(table.n);
    for (int i = 0; i < table.n; i++)
      x[i] = table.get(i, anchor);
    Histogram h{};
    for (auto [a, b, u, v, t] : sample)
      h[useXor ? t ^ x[a] ^ x[b] : (t - x[a] - x[b]) & 15]++;
    int offset = mode(h);
    for (int pass = 0; pass < 2; ++pass) {
      Labels old = x;
      for (int i = 0; i < table.n; i++) {
        Histogram alternatives{};
        for (int j = 0; j < 128; j++)
          if (refs[j] != i) {
            int r = rows[i][j], other = old[refs[j]];
            alternatives[useXor ? r ^ other ^ offset
                                : (r - other - offset) & 15]++;
          }
        x[i] = mode(alternatives);
      }
    }
    if (!useXor)
      for (int &z : x)
        z = (z + offset / 2) & 15;
    return x;
  }
  // Try the two-group sum / difference family from multiple/interaction.
  Labels interaction() const {
    if (table.n < 512)
      return {};
    const int n = table.n;
    std::vector<Bytes> patterns;
    Labels type(n);
    for (int i = 0; i < n; ++i) {
      Bytes row(n);
      int flip = table.get(i, 0);
      for (int j = 0; j < n; ++j)
        row[j] = (table.get(i, j) ^ flip) & 1;
      auto pos = std::find(patterns.begin(), patterns.end(), row);
      type[i] = int(pos - patterns.begin());
      if (pos == patterns.end())
        patterns.push_back(std::move(row));
      if (patterns.size() > 4)
        return {};
    }
    if (patterns.size() != 4)
      return {};
    for (int partner = 1; partner < 4; ++partner) {
      Labels z(n), side[2];
      for (int i = 0; i < n; ++i)
        side[type[i] != 0 && type[i] != partner].push_back(i);
      auto sums = [&](const Labels &ids) {
        if (ids.size() < 3)
          return false;
        int a = ids[0], b = ids[1], c = ids[2];
        int twice = (table.get(a, b) + table.get(a, c) - table.get(b, c)) & 15;
        if (twice & 1)
          return false;
        z[a] = twice / 2;
        for (int i : ids)
          if (i != a)
            z[i] = (table.get(i, a) - z[a]) & 15;
        for (int i : ids)
          for (int j : ids)
            if (i < j && ((z[i] + z[j]) & 15) != table.get(i, j))
              return false;
        return true;
      };
      if (!sums(side[0]) || !sums(side[1]))
        continue;
      auto differences = [&]() {
        for (int a : side[0])
          for (int b : side[1])
            if (table.get(a, b) == 15) {
              for (int i : side[0])
                z[i] += 16 * (15 - table.get(i, b));
              for (int i : side[1])
                z[i] += 256 + 16 * table.get(i, a);
              for (int i : side[0])
                for (int j : side[1])
                  if (std::abs((z[i] >> 4) - ((z[j] >> 4) & 15)) !=
                      table.get(i, j))
                    return false;
              return true;
            }
        return false;
      };
      if (differences())
        return z;
    }
    return {};
  }
  // Solve min(sum mod 16, absolute difference) by propagating singleton
  // domains. The pair with value 15 fixes both high nibbles up to reflection.
  Labels superposed() const {
    const int n = table.n;
    if (n < 256)
      return {};
    int p = -1, q = -1;
    for (auto point : sample)
      if (point.v == 15) {
        p = point.a;
        q = point.b;
        break;
      }
    if (p < 0)
      return {};
    auto pred = [](int a, int b) {
      return std::min((a + b) & 15, std::abs((a >> 4) - (b >> 4)));
    };
    auto attempt = [&](int initial) -> Labels {
      std::vector<Labels> domain(n);
      Labels queue{p, q}, z(n, -1);
      z[p] = initial;
      z[q] = 255 - initial;
      for (int i = 0; i < n; ++i)
        if (z[i] < 0) {
          domain[i].resize(256);
          std::iota(domain[i].begin(), domain[i].end(), 0);
        }
      for (size_t j = 0; j < queue.size(); ++j) {
        int a = queue[j];
        for (int i = 0; i < n; ++i)
          if (i != a) {
            int v = table.get(a, i);
            if (z[i] >= 0) {
              if (pred(z[i], z[a]) != v)
                return {};
              continue;
            }
            auto &d = domain[i];
            std::erase_if(d, [&](int t) { return pred(z[a], t) != v; });
            if (d.empty())
              return {};
            if (d.size() == 1) {
              z[i] = d.front();
              queue.push_back(i);
            }
          }
      }
      if (queue.size() != size_t(n))
        return {};
      return z;
    };
    for (int i = 0; i < 8; ++i) {
      auto z = attempt(i);
      if (!z.empty())
        return z;
    }
    return {};
  }
  std::vector<Labels> fit() const {
    Labels groups, formula, means(table.n);
    double gc = 1e9, fc = 1e9;
    auto consider = [&](Labels candidate) {
      if (*std::max_element(candidate.begin(), candidate.end()) >= table.n)
        return;
      double score = formulaCost(candidate);
      if (score < fc) {
        fc = score;
        formula = std::move(candidate);
      }
    };
    for (int k : {2, 4, 8})
      for (bool numeric : {false, true}) {
        auto q = cluster(rows, k, numeric);
        double score = groupCost(q, k);
        if (score < gc) {
          groups = q;
          gc = score;
        }
      }
    for (int i = 0; i < table.n; i++) {
      for (int j = 0; j < table.n; j++)
        means[i] += table.get(i, j);
    }
    int endpoint =
        int(std::max_element(means.begin(), means.end()) - means.begin());
    for (int i = 0; i < table.n; i++)
      means[i] = (means[i] + (table.n - 1) / 2) / (table.n - 1);
    for (int anchor : {0, endpoint, refs[77]}) {
      Labels dist(table.n);
      for (int i = 0; i < table.n; i++)
        dist[i] = table.get(i, anchor);
      consider(std::move(dist));
      consider(arithmetic(anchor, false));
      consider(arithmetic(anchor, true));
    }
    auto special = interaction();
    if (special.empty())
      special = superposed();
    if (!special.empty())
      means = std::move(special);
    std::vector<Labels> out;
    for (auto *q : {&groups, &formula, &means})
      if (!q->empty() &&
          *std::min_element(q->begin(), q->end()) !=
              *std::max_element(q->begin(), q->end()) &&
          *std::max_element(q->begin(), q->end()) < table.n &&
          std::find(out.begin(), out.end(), *q) == out.end())
        out.push_back(std::move(*q));
    return out;
  }
};
} // namespace label_search
inline std::vector<std::vector<int>> labels(const Table &table) {
  if (table.n < 2)
    return {};
  return label_search::Search(table).fit();
}
} // namespace fc
