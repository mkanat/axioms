// Exact lookup of paths between two distances in a complete ultrametric sheet.
// Each leaf has a rank in DFS order. The gaps store depths of adjacent LCAs.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using V = std::vector<U>;
using Clock = std::chrono::steady_clock;
constexpr U n = 1u << 20, queries = 32768, width = 32;
using Question = std::array<U, 4>;

// All three methods share the Entity to leaf permutation. Depths increase
// downward. A smaller distance level corresponds to a deeper common ancestor.
template <class Index>
U lookup(const Index &idx, const V &perm, Question q, bool shared) {
  U a = perm[q[0]], b = perm[q[1]], c = shared ? a : perm[q[2]], d = perm[q[3]];
  if (a > b)
    std::swap(a, b);
  if (c > d)
    std::swap(c, d);
  U x = idx.depth(a, b), y = idx.depth(c, d);
  if (!shared && idx.depth(std::min(a, c), std::max(b, d)) < std::min(x, y))
    return 7;
  return x > y ? 1 : x == y ? 2 : 4;
}

// Exact only for the two specific families, used as independent oracle.
struct Formula {
  bool balanced;
  U depth(U i, U j) const { return balanced ? 20 - std::bit_width(i ^ j) : i; }
  U direct(const V &perm, Question q, bool shared) const {
    auto cluster = [&](U x, U y) {
      if (!balanced)
        return std::pair{std::min(x, y), n - 1};
      U span = std::bit_ceil((x ^ y) + 1);
      U first = x & ~(span - 1);
      return std::pair{first, first + span - 1};
    };
    auto [a, b] = cluster(perm[q[0]], perm[q[1]]);
    auto [c, d] = cluster(perm[shared ? q[0] : q[2]], perm[q[3]]);
    if (a == c && b == d)
      return 2;
    if (c <= a && b <= d)
      return 1;
    if (a <= c && d <= b)
      return 4;
    return 7;
  }
  size_t bytes() const { return sizeof(U) * n + 1; }
};

struct Segment {
  V tree;
  explicit Segment(const V &gaps) : tree(n * 2, UINT32_MAX) {
    std::copy(gaps.begin(), gaps.end(), tree.begin() + n);
    for (U i = n - 1; i; --i)
      tree[i] = std::min(tree[i * 2], tree[i * 2 + 1]);
  }
  U depth(U i, U j) const {
    U result = UINT32_MAX;
    for (i += n, j += n; i < j; i /= 2, j /= 2) {
      if (i & 1)
        result = std::min(result, tree[i++]);
      if (j & 1)
        result = std::min(result, tree[--j]);
    }
    return result;
  }
  size_t bytes() const { return sizeof(U) * (n + tree.size()); }
};

struct Blocks {
  V gaps;
  std::vector<V> rows;
  explicit Blocks(const V &in) : gaps(in) {
    V minima;
    for (U i = 0; i < n; i += width)
      minima.push_back(
          *std::min_element(gaps.begin() + i, gaps.begin() + i + width));
    rows.push_back(std::move(minima));
    for (U k = 1; k < n / width; k *= 2) {
      const auto &prev = rows.back();
      V next(prev.size() - k);
      for (U i = 0; i < next.size(); ++i)
        next[i] = std::min(prev[i], prev[i + k]);
      rows.push_back(std::move(next));
    }
  }
  U depth(U i, U j) const {
    U l = (i + width - 1) / width, r = j / width;
    if (l >= r)
      return *std::min_element(gaps.begin() + i, gaps.begin() + j);
    U k = std::bit_width(r - l) - 1;
    U result = std::min(rows[k][l], rows[k][r - (1u << k)]);
    for (; i < l * width; ++i)
      result = std::min(result, gaps[i]);
    for (; j > r * width;)
      result = std::min(result, gaps[--j]);
    return result;
  }
  size_t bytes() const {
    size_t words = n + gaps.size();
    for (const auto &row : rows)
      words += row.size();
    return words * sizeof(U);
  }
};

int main() {
  std::mt19937 rng(710045);
  V perm(n), gaps(n, UINT32_MAX), expected(queries), result(queries);
  std::iota(perm.begin(), perm.end(), 0);
  std::shuffle(perm.begin(), perm.end(), rng);
  std::vector<Question> batch(queries);
  std::cout << "family,kind,block,method,bytes,ns,first,tie,second,open\n";
  for (bool balanced : {false, true}) {
    Formula formula{balanced};
    for (U i = 0; i < n - 1; ++i)
      gaps[i] = formula.depth(i, i + 1);
    Segment seg(gaps);
    Blocks blocks(gaps);
    for (bool shared : {false, true}) {
      for (int b = -1; b < 24; ++b) {
        std::array<U, 8> counts{};
        for (U i = 0; i < queries; ++i) {
          auto &q = batch[i];
          for (auto j = q.begin(); j != q.end(); ++j) {
            do {
              *j = rng() % n;
            } while (std::find(q.begin(), j, *j) != j);
          }
          expected[i] = formula.direct(perm, q, shared);
          ++counts[expected[i]];
        }
        auto time = [&](const char *name, const auto &idx) {
          auto start = Clock::now();
          for (U i = 0; i < queries; ++i)
            result[i] = lookup(idx, perm, batch[i], shared);
          auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                        Clock::now() - start)
                        .count();
          if (result != expected)
            throw std::runtime_error("wrong comparison");
          if (b >= 0)
            std::cout << (balanced ? "balanced" : "comb") << ','
                      << (shared ? "individual" : "disjoint") << ',' << b << ','
                      << name << ',' << idx.bytes() << ',' << ns << ','
                      << counts[1] << ',' << counts[2] << ',' << counts[4]
                      << ',' << counts[7] << '\n';
        };
        std::array<int, 3> order{0, 1, 2};
        std::shuffle(order.begin(), order.end(), rng);
        for (int method : order) {
          if (!method)
            time("segment", seg);
          if (method == 1)
            time("blocks", blocks);
          if (method == 2)
            time("formula", formula);
        }
      }
    }
  }
  rusage stats{};
  getrusage(RUSAGE_SELF, &stats);
  std::cerr << "peak KiB " << stats.ru_maxrss << '\n';
}
