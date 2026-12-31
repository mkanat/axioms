#pragma once
#include "passage.hpp"
#include <array>

enum Kind { topic, gap, edge, opposite, equal, point, flank, kinds };
struct Count {
  std::array<int, kinds> support{};
  int last = -1;
  unsigned seen = 0;

  void add(int occurrence, Kind k) {
    if (occurrence != last) {
      last = occurrence;
      seen = 0;
    }
    if (!(seen & (1u << k))) {
      support[k]++;
      seen |= 1u << k;
    }
  }
};

struct Evidence {
  const Text &c;
  std::vector<std::unordered_map<int, Count>> pairs;

  explicit Evidence(const Text &text) : c(text), pairs(c.word.size()) {}

  // Adjacent origins must co-occur on the two sides of the same word.
  void collect_flanks() {
    struct Cell {
      Words x, y;
    };
    std::map<Site, Cell> cells;
    auto take = [&](const Rows &rows, bool first) {
      for (auto &r : rows)
        for (int i = 0; i < size_of(r); i++) {
          int left = i ? r[i - 1] : 0;
          int right = i + 1 < size_of(r) ? r[i + 1] : 0;
          auto &f = cells[{left, right}];
          (first ? f.x : f.y).push_back(r[i]);
        }
    };
    take(c.a, true);
    take(c.b, false);
    for (auto &[key, f] : cells) {
      if (f.x.empty() || f.y.empty())
        continue;
      auto x = separate(f.x), y = separate(f.y);
      Words xy = x;
      xy.insert(xy.end(), y.begin(), y.end());
      if (separate(xy).size() > 16)
        continue;
      for (int a : x)
        for (int b : y)
          if (a != b)
            pairs[a][b].support[flank]++;
    }
  }

  // Exclude literal overlap entirely before comparing the remaining positions.
  void collect(const Pairs &p, bool include_topic) {
    for (auto &r : p) {
      auto &a = c.a[r.s], &b = c.b[r.t];
      auto left = separate(a), right = separate(b);
      Words x = a, y = b;
      for (int &w : x)
        if (std::ranges::binary_search(right, w))
          w = 0;
      for (int &w : y)
        if (std::ranges::binary_search(left, w))
          w = 0;
      if (include_topic)
        for (int u : x)
          if (u)
            for (int v : y)
              if (v)
                pairs[u][v].add(r.s, topic);

      int start_x = 0, start_y = 0;
      auto between = [&](int i, int j) {
        for (int u = start_x; u < i; u++)
          if (x[u])
            for (int v = start_y; v < j; v++)
              if (y[v]) {
                int l1 = u - start_x, l2 = v - start_y;
                int r1 = i - 1 - u, r2 = j - 1 - v;
                auto &z = pairs[x[u]][y[v]];
                z.add(r.s, gap);
                if (l1 == l2 || r1 == r2)
                  z.add(r.s, edge);
                if (l1 == r2 || r1 == l2)
                  z.add(r.s, opposite);
                if (l1 == l2 && r1 == r2) {
                  z.add(r.s, equal);
                  if (!l1 && !r1)
                    z.add(r.s, point);
                }
              }
        start_x = i + 1;
        start_y = j + 1;
      };
      for (auto [i, j] : r.anchors)
        between(i, j);
      between(size_of(x), size_of(y));
    }
  }

  // Keep a reciprocal best partner, among those with two distinct supports.
  Words strongest(Kind kind, const Words &initial = {}) const {
    Words other = initial.empty() ? Words(c.word.size()) : initial;
    Words used(c.word.size());
    for (int u : other)
      used[u] = 1;
    std::vector<Best> left(c.word.size()), right(c.word.size());
    for (int x = 1; x < size_of(pairs); x++)
      if (!other[x])
        for (auto &[y, z] : pairs[x]) {
          int s = z.support[kind];
          if (s < 2 || used[y])
            continue;
          int d = c.left[x] + c.right[y];
          left[x].offer(y, s, d);
          right[y].offer(x, s, d);
        }
    for (int x = 1; x < size_of(left); x++) {
      int y = left[x].id;
      if (y > 0 && right[y].id == x)
        other[x] = y;
    }
    return other;
  }

  void write(const std::string &path, const Words &links) const {
    std::ofstream f(path);
    for (int x = 1; x < size_of(pairs); x++)
      for (int y : separate_keys(x)) {
        auto &z = pairs[x].at(y);
        f << c.word[x] << '\t' << c.word[y] << '\t' << c.left[x] << '\t'
          << c.right[y] << '\t' << (links[x] == y ? 1 : 0);
        for (int n : z.support)
          f << '\t' << n;
        f << '\n';
      }
    if (!f)
      throw std::runtime_error("Could not store " + path);
  }

  Words separate_keys(int x) const {
    Words ys;
    for (auto &[y, z] : pairs[x])
      if (std::ranges::max(z.support) >= 2)
        ys.push_back(y);
    std::ranges::sort(ys);
    return ys;
  }
};

// Rotate proposed partners without changing the set of spellings or
// the size band of their observed position sets. Keep singletons.
Words rotate(const Text &c, const Words &other) {
  std::map<int, Words> blocks;
  for (int i = 1; i < size_of(other); i++)
    if (other[i])
      blocks[std::bit_width(unsigned(c.right[other[i]]))].push_back(i);
  Words result(other.size());
  for (auto &[k, xs] : blocks) {
    std::ranges::sort(xs, {}, [&](int x) { return c.word[other[x]]; });
    for (int i = 0; i < size_of(xs); i++)
      result[xs[i]] = other[xs[(i + size_of(xs) / 2) % size_of(xs)]];
  }
  return result;
}

void save_rows(const std::string &path, const Pairs &p) {
  std::ofstream f(path);
  for (auto &t : p) {
    f << t.s << '\t' << t.t;
    for (auto [x, y] : t.anchors)
      f << '\t' << x << ' ' << y;
    f << '\n';
  }
  if (!f)
    throw std::runtime_error("Could not store " + path);
}
