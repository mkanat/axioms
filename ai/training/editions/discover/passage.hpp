#pragma once
#include <algorithm>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

// A word is an index into the observed spellings. Zero is never a word.
using Words = std::vector<int>;
using Rows = std::vector<Words>;
using Site = std::pair<int, int>;
using Span = std::vector<Site>;
using Links = std::vector<Words>;

int size_of(const auto &v) { return static_cast<int>(v.size()); }

Words separate(Words v) {
  std::ranges::sort(v);
  v.erase(std::unique(v.begin(), v.end()), v.end());
  return v;
}

struct Text {
  std::vector<std::string> word{""};
  std::unordered_map<std::string, int> lookup;
  Words left, right, weight, narrow;
  Rows a, b;

  Rows read(const std::string &path) {
    std::ifstream f(path);
    if (!f)
      throw std::runtime_error("Missing " + path);
    std::string line, token;
    Rows t;
    while (std::getline(f, line)) {
      std::istringstream s(line);
      auto &r = t.emplace_back();
      while (s >> token) {
        auto [v, inserted] = lookup.emplace(token, size_of(word));
        if (inserted)
          word.push_back(token);
        r.push_back(v->second);
      }
    }
    if (t.empty() || !f.eof())
      throw std::runtime_error("Bad input " + path);
    return t;
  }

  Text(const std::string &x, const std::string &y) {
    a = read(x);
    b = read(y);
    auto count = [&](const Rows &rows) {
      Words f(word.size());
      for (auto &r : rows)
        for (int w : separate(r))
          f[w]++;
      return f;
    };
    left = count(a);
    right = count(b);
    finish();
  }

  void finish() {
    left.resize(word.size());
    right.resize(word.size());
    weight.resize(word.size());
    narrow.resize(word.size());
    unsigned n = std::max(a.size(), b.size());
    for (int i = 1; i < size_of(word); i++) {
      unsigned f = std::max({1, left[i], right[i]});
      weight[i] = 1 + std::bit_width(n) - std::bit_width(f);
      narrow[i] = 32 * f <= n;
    }
  }
};

// Keep only an unambiguous best alignment. No row-order tie break.
struct Best {
  int id = -1;
  int num = 0, den = 1;
  void offer(int i, int n, int d) {
    if (n <= 0 || d <= 0)
      return;
    int64_t diff = int64_t(n) * den - int64_t(num) * d;
    if (diff > 0)
      *this = {i, n, d};
    else if (!diff)
      id = -1;
  }
};

int total(const Words &line, const Words &weight) {
  int s = 0;
  for (int w : line)
    s += weight[w];
  return s;
}

// For training, recover the actual positions used. A gap may change length.
// Tied paths retain the last diagonal, then skip the last word on side A.
Span align(const Words &x, const Words &y, const Words &weight,
           const Words &other) {
  int n = size_of(x), m = size_of(y);
  Words table((n + 1) * (m + 1));
  const int stride = m + 1;
  auto cell = [&](int i, int j) -> int & { return table[i * stride + j]; };
  auto gain = [&](int a, int b) {
    return a == b || other[a] == b ? std::min(weight[a], weight[b]) : 0;
  };
  for (int i = 1; i <= n; i++)
    for (int j = 1; j <= m; j++) {
      int v = std::max(cell(i - 1, j), cell(i, j - 1));
      cell(i, j) = std::max(v, cell(i - 1, j - 1) + gain(x[i - 1], y[j - 1]));
    }
  int check = cell(n, m);
  Span anchors;
  while (n && m) {
    int d = gain(x[n - 1], y[m - 1]);
    if (d && cell(n - 1, m - 1) + d == cell(n, m)) {
      anchors.emplace_back(--n, --m);
      check -= d;
    } else if (cell(n - 1, m) == cell(n, m))
      n--;
    else
      m--;
  }
  if (check != 0)
    throw std::runtime_error("Inconsistent reconstructed total");
  std::ranges::reverse(anchors);
  return anchors;
}

struct Match {
  int s, t;
  Span anchors;
};

using Pairs = std::vector<Match>;

Pairs retrieve(const Text &c, const Words &other) {
  // Visit only rows that could align at two distinct narrow origins.
  Rows posting(c.word.size());
  Words lengths;
  for (int i = 0; i < size_of(c.b); i++) {
    for (int w : separate(c.b[i]))
      if (c.narrow[w])
        posting[w].push_back(i);
    lengths.push_back(total(c.b[i], c.weight));
  }
  std::vector<Best> f(c.a.size()), g(c.b.size());
  Words counts(c.b.size());
  for (int i = 0; i < size_of(c.a); i++) {
    auto &a = c.a[i];
    int left = total(a, c.weight);
    Words eligible;
    for (int x : separate(a))
      if (c.narrow[x])
        for (int w : {x, other[x]})
          for (int j : posting[w]) {
            if (!counts[j]++)
              eligible.push_back(j);
          }
    for (int j : eligible) {
      if (std::exchange(counts[j], 0) < 2)
        continue;
      auto &b = c.b[j];
      auto positions = align(a, b, c.weight, other);
      int x0 = 0, y0 = 0, sum = 0;
      bool extra_a = false, extra_b = false;
      for (auto [u, v] : positions) {
        int x = a[u], y = b[v];
        if (c.narrow[x] && c.narrow[y]) {
          extra_a |= x0 && x0 != x;
          extra_b |= y0 && y0 != y;
          x0 = x;
          y0 = y;
        }
        sum += std::min(c.weight[x], c.weight[y]);
      }
      if (extra_a && extra_b) {
        int den = left + lengths[j];
        f[i].offer(j, sum, den);
        g[j].offer(i, sum, den);
      }
    }
  }
  Pairs result;
  for (int i = 0; i < size_of(f); i++) {
    int j = f[i].id;
    if (j >= 0 && g[j].id == i)
      result.push_back({i, j, align(c.a[i], c.b[j], c.weight, other)});
  }
  return result;
}
