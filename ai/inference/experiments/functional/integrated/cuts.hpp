#pragma once

#include "common.hpp"
#include "functions.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace fc {
namespace cuts_detail {
inline int feature(int id, const Point &p) {
  switch (id) {
  case 0:
    return p.a;
  case 1:
    return p.b;
  case 2:
    return p.b - p.a;
  case 3:
    return p.a + p.b;
  case 4:
    return p.a ^ p.b;
  case 5:
    return p.x;
  case 6:
    return p.y;
  case 7:
    return std::abs(p.x - p.y);
  case 8:
    return p.x + p.y;
  case 9:
    return p.x ^ p.y;
  case 10:
    return std::min(p.x, p.y);
  case 11:
    return std::max(p.x, p.y);
  default:
    throw std::runtime_error("Invalid cut feature");
  }
}

inline int transform(int id, int value) {
  if (!id)
    return value;
  if (id <= 16)
    return (value >> (id - 1)) & 1;
  if (id > 33)
    return value % (id - 32);
  throw std::runtime_error("Invalid cut transformation");
}

using Histogram = std::array<int, 16>;
struct Residuals {
  const Bytes *formula;
  Histogram counts{};
  Bytes values;
  Residuals(const std::vector<Point> &sample, int size, const Bytes *rule)
      : formula(rule), values(size) {
    for (int i = 0; i < size; ++i) {
      int v = sample[i].v;
      if (rule)
        v = (v - predict(*rule, sample[i])) & 15;
      values[i] = v;
      ++counts[v];
    }
  }
  int overhead() const { return formula ? 8 * int(formula->size()) : 8; }
};

struct Candidate {
  int feature = -1, transform = 0, split = 0, first = 0, second = 0;
  double cost = 1e50;
};
struct MinCost {
  double cost = 1e50;
  int rule = 0;
};

class Search {
  int n;
  std::vector<Residuals> fits;
  std::vector<double> xlog;
  std::vector<int> values, bin, count;
  std::vector<Histogram> hist;
  std::vector<MinCost> first, second;
  Candidate best;

  // For one transformed feature evaluate every nonempty boundary. The same
  // formula may win on both sides (for instance with different offsets).
  void scan(int f, int code, int width) {
    count.assign(width, 0);
    for (int i = 0; i < n; ++i) {
      bin[i] = transform(code, values[i]);
      ++count[bin[i]];
    }
    int minimum = std::clamp(n / 12, 4, 40);
    if (*std::max_element(count.begin(), count.end()) > n - minimum)
      return;
    for (int j = 1; j < width; ++j)
      count[j] += count[j - 1];
    first.assign(width, {});
    second.assign(width, {});
    for (int r = 0; r < int(fits.size()); ++r) {
      auto &fit = fits[r];
      hist.assign(width, {});
      for (int i = 0; i < n; ++i)
        ++hist[bin[i]][fit.values[i]];
      Histogram lo{}, hi = fit.counts;
      int penalty = fit.overhead();
      for (int k = 1; k < width && count[k - 1] <= n - minimum; ++k) {
        int left = count[k - 1];
        if (k > 1 && left == count[k - 2])
          continue;
        double a = xlog[left] + penalty, b = xlog[n - left] + penalty;
        for (int j = 0; j < 16; ++j) {
          int d = hist[k - 1][j];
          lo[j] += d;
          hi[j] -= d;
          a -= xlog[lo[j]];
          b -= xlog[hi[j]];
        }
        if (left < minimum)
          continue;
        if (a < first[k].cost)
          first[k] = {a, r};
        if (b < second[k].cost)
          second[k] = {b, r};
        auto bits = first[k].cost + second[k].cost;
        if (bits + 1e-8 < best.cost)
          best = {f, code, k, first[k].rule, second[k].rule, bits};
      }
    }
  }

  int extract(const std::vector<Point> &sample, int f) {
    int high = 0;
    for (int i = 0; i < n; ++i) {
      values[i] = feature(f, sample[i]);
      high = std::max(high, values[i]);
    }
    return std::min(65536, high + 1);
  }
  void reset(int size) {
    n = size;
    values.resize(n);
    bin.resize(n);
    xlog.resize(n + 1);
    for (int i = 1; i <= n; ++i)
      xlog[i] = i * std::log2(double(i));
    best = {};
  }
  // Average descriptions based on the empirical error frequencies. The
  // caller charges for the exact encoding and can reject our proposal.
  double gain() const {
    double cost = 4. * n;
    for (const auto &fit : fits) {
      double b = xlog[n] + fit.overhead();
      for (auto c : fit.counts)
        b -= xlog[c];
      cost = std::min(cost, b);
    }
    return cost - best.cost;
  }

public:
  Bytes propose(const std::vector<Point> &sample,
                const std::vector<Bytes> &rules) {
    if (sample.size() < 16)
      return {};
    reset(int(std::min<size_t>(4096, sample.size())));
    fits.emplace_back(sample, n, nullptr);
    for (auto &rule : rules) {
      if (fits.size() >= 12)
        break;
      Residuals next(sample, n, &rule);
      // Constant translations of a residual have the same entropy on
      // every subset. Only keep the cheapest representative.
      bool duplicate = false;
      for (auto &prev : fits) {
        int offset = next.values.front() - prev.values.front();
        int i = 1;
        while (i < n && ((offset + prev.values[i]) & 15) == next.values[i])
          ++i;
        if (i == n) {
          if (next.overhead() < prev.overhead())
            prev = std::move(next);
          duplicate = true;
          break;
        }
      }
      if (!duplicate)
        fits.push_back(std::move(next));
    }
    bool relabeled = false;
    for (int i = 0; i < n; ++i) {
      const auto &p = sample[i];
      if (p.a != p.x || p.b != p.y) {
        relabeled = true;
        break;
      }
    }
    for (int f = 0; f < (relabeled ? 12 : 5); ++f) {
      int width = extract(sample, f);
      if (width <= 1)
        continue;
      scan(f, 0, width);
      if (f >= 10)
        continue;
      for (int bit = 0; (1 << bit) < width; ++bit)
        scan(f, bit + 1, 2);
      for (int m : {3, 4, 5, 7, 8, 16})
        if (m < width)
          scan(f, 32 + m, m);
    }
    if (best.feature < 0 || gain() < 32)
      return {};
    // The shuffled prefix is usually too small to locate the exact cut in
    // a large table. Refit the boundary on the full sample, keeping only
    // the successful feature and its two predictors.
    if (sample.size() > size_t(n) && best.transform == 0) {
      auto chosen = best;
      auto a = fits[best.first].formula, b = fits[best.second].formula;
      fits.clear();
      reset(int(sample.size()));
      fits.emplace_back(sample, n, a);
      if (a != b)
        fits.emplace_back(sample, n, b);
      int width = extract(sample, chosen.feature);
      scan(chosen.feature, 0, width);
      if (best.feature < 0 || gain() < 32)
        return {};
    }
    return {uint8_t(best.feature), uint8_t(best.transform), uint8_t(best.split),
            uint8_t(best.split >> 8)};
  }
};

} // namespace cuts_detail

inline Bytes cut(const std::vector<Point> &sample,
                 const std::vector<Bytes> &rules) {
  return cuts_detail::Search().propose(sample, rules);
}
inline bool left(const Bytes &test, const Point &p) {
  if (test.size() != 4)
    throw std::runtime_error("Invalid cut length");
  int x = cuts_detail::feature(test[0], p);
  return cuts_detail::transform(test[1], x) < (test[2] + 256 * test[3]);
}
} // namespace fc
