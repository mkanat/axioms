// A special case that can consume a stream of ordered judgments.
// No graph is built if the input itself provides the chain certificate.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
constexpr U absent = UINT32_MAX;
struct Decision {
  U subject, first, second, mask;
};
using Rows = std::vector<Decision>;

size_t slot(U x, U y) {
  U i = std::max(x, y);
  return size_t(i) * (i - 1) / 2 + std::min(x, y);
}

std::vector<U> compile(U n, const Rows &rows) {
  size_t m = size_t(n) * (n - 1) / 2;
  if (rows.size() + 1 != m)
    throw std::runtime_error("wrong length");
  std::vector<U> rank(m, absent);
  U level = 0;
  size_t previous = m;
  for (auto [p, a, b, v] : rows) {
    if (p >= n || a >= n || b >= n || p == a || p == b || a == b ||
        (v != 1 && v != 2))
      throw std::runtime_error("bad ordered row");
    auto first = slot(p, a), second = slot(p, b);
    if (previous == m)
      rank[first] = 0;
    else if (first != previous)
      throw std::runtime_error("not a chain");
    if (rank[second] != absent)
      throw std::runtime_error("duplicate pair");
    if (v == 1)
      ++level;
    rank[second] = level;
    previous = second;
  }
  return rank;
}

int main() {
  constexpr U n = 6119;
  Rows rows;
  rows.reserve(size_t(n) * (n - 1) / 2 - 1);
  U x = n, y = n;
  for (U a = 0; a < n - 1; ++a)
    for (U k = 0; k < n - 1 - a; ++k) {
      U b = a % 2 ? a + k + 1 : n - 1 - k;
      if (x < n) {
        U p = (a == x || a == y) ? a : b;
        rows.push_back(
            {p, x == p ? y : x, a == p ? b : a, rows.size() % 17 ? 1u : 2u});
      }
      x = a;
      y = b;
    }
  std::cout << "entities,rows,block,compile_ns,peak_kib\n";
  for (U i = 0; i <= 16; ++i) {
    auto t = std::chrono::steady_clock::now();
    auto rank = compile(n, rows);
    auto elapsed = std::chrono::steady_clock::now() - t;
    for (auto [p, a, b, v] : rows) {
      auto first = rank[slot(p, a)], second = rank[slot(p, b)];
      if (first == absent || second == absent || first + (v == 1) != second)
        throw std::runtime_error("replay failed");
    }
    rusage stats{};
    getrusage(RUSAGE_SELF, &stats);
    if (i)
      std::cout << n << ',' << rows.size() << ',' << i << ','
                << std::chrono::duration_cast<std::chrono::nanoseconds>(elapsed)
                       .count()
                << ',' << stats.ru_maxrss << '\n';
  }
}
