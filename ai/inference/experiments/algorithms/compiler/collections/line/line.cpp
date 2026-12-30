// Synthetic equally spaced lines. The certificate and the rank table are
// separate inputs with different implications for Collection questions.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using V = std::vector<U>;
using Clock = std::chrono::steady_clock;
constexpr U absent = UINT32_MAX;
constexpr U count = 65536;
using Triple = std::array<U, 3>;

void check(bool ok) {
  if (!ok)
    throw std::runtime_error("line check failed");
}

U gap(U a, U b) { return a > b ? a - b : b - a; }
U mask(U a, U b) { return a < b ? 1 : (a > b ? 4 : 2); }

// A singleton uses the first ID and absent. A pair uses both IDs.
using Tie = std::array<U, 7>;
static_assert(sizeof(Tie) == 28);

Tie closing(U a, U b, U c, U d) { return {a, d, b, d, a, c, 2}; }

std::vector<Tie> certificate(const V &order) {
  U n = order.size();
  std::vector<Tie> out;
  out.reserve(n - 1);
  for (U i = 0; i + 2 < n; ++i)
    out.push_back(
        {order[i], absent, order[i + 1], absent, order[i], order[i + 2], 2});
  out.push_back(closing(order[0], order[1], order[n - 2], order[n - 1]));
  return out;
}

// Recognize the specific n-1 simple ties from the paper, in any row order.
// Require a directed step from each left endpoint in the prescribed notation.
V recognize(U n, const std::vector<Tie> &rows) {
  if (n < 3 || rows.size() != n - 1)
    return {};
  V next(n, absent);
  std::vector<bool> incoming(n), starts(n);
  const Tie *last = nullptr;
  auto link = [&](U a, U b) {
    if (next[a] != absent)
      return next[a] == b;
    if (incoming[b])
      return false;
    incoming[b] = true;
    next[a] = b;
    return true;
  };
  for (auto &row : rows) {
    auto [a, x, b, y, z, c, m] = row;
    if (m != 2)
      return {};
    if (x != absent) {
      if (last)
        return {};
      last = &row;
      continue;
    }
    if (y != absent || z != a || a >= n || b >= n || c >= n || starts[a] ||
        !link(a, b) || !link(b, c))
      return {};
    starts[a] = true;
  }
  if (!last)
    return {};
  auto first = std::find(incoming.begin(), incoming.end(), false);
  if (first == incoming.end())
    return {};
  U a = first - incoming.begin(), p = a, prior = absent;
  V pos(n, absent);
  for (U i = 0; i < n; ++i) {
    if (p == absent || pos[p] != absent || starts[p] != (i + 2 < n))
      return {};
    pos[p] = i;
    if (i + 1 == n) {
      if (next[p] != absent || *last != closing(a, next[a], prior, p))
        return {};
    } else {
      prior = p;
      p = next[p];
    }
  }
  return pos;
}

uint64_t slot(U a, U b) {
  U hi = std::max(a, b);
  return uint64_t(hi) * (hi - 1) / 2 + std::min(a, b);
}

// The rank table has one entry per unordered pair. It is assumed complete,
// with equality at a common subject exactly when the answer is a tie.
V recognize_ranks(U n, const V &ranks) {
  if (n < 3 || ranks.size() != uint64_t(n) * (n - 1) / 2)
    return {};
  auto rank = [&](U a, U b) { return ranks[slot(a, b)]; };
  // A point farthest from any Entity on a line is an endpoint.
  U a = 1;
  for (U b = 2; b < n; ++b)
    if (rank(0, b) > rank(0, a))
      a = b;
  V order(n);
  std::iota(order.begin(), order.end(), 0);
  std::swap(order[0], order[a]);
  std::sort(order.begin() + 1, order.end(),
            [&](U p, U q) { return rank(a, p) < rank(a, q); });
  V pos(n);
  for (U i = 0; i < n; ++i) {
    U p = order[i];
    pos[p] = i;
    U prev = 0;
    for (U d = 1; d <= std::max(i, n - 1 - i); ++d) {
      U r = rank(p, order[d <= i ? i - d : i + d]);
      if (d > 1 && r <= prev)
        return {};
      if (d <= i && i + d < n && rank(p, order[i + d]) != r)
        return {};
      prev = r;
    }
  }
  return pos;
}

struct Packed {
  U bits;
  std::vector<uint8_t> data;
  Packed(U width, size_t size)
      : bits(width), data((width * size + 7) / 8 + 8) {}
  // Each slot is filled once.
  void put(size_t i, U value) {
    const size_t start = i * bits;
    uint64_t word;
    auto p = data.data() + start / 8;
    std::memcpy(&word, p, 8);
    word |= uint64_t(value) << (start % 8);
    std::memcpy(p, &word, 8);
  }
  U get(size_t i) const {
    const size_t start = i * bits;
    uint64_t word;
    std::memcpy(&word, data.data() + start / 8, 8);
    return (word >> (start % 8)) & ((1U << bits) - 1);
  }
};

void small_checks() {
  // Every weak order of the six distances, compared with all line permutations.
  U total = 0, accepted = 0;
  V ranks(6);
  for (U i = 0; i < 46656; ++i) {
    U used = 0, x = i;
    for (auto &r : ranks) {
      r = x % 6;
      used |= 1U << r;
      x /= 6;
    }
    if (used & (used + 1))
      continue;
    ++total;
    V pos = {0, 1, 2, 3};
    bool match = false;
    do {
      bool ok = true;
      for (U a = 0; a < 4; ++a)
        for (U b = 0; b < 4; ++b)
          for (U c = b + 1; c < 4; ++c)
            if (a != b && a != c &&
                mask(ranks[slot(a, b)], ranks[slot(a, c)]) !=
                    mask(gap(pos[a], pos[b]), gap(pos[a], pos[c])))
              ok = false;
      if (ok) {
        match = true;
        break;
      }
    } while (std::next_permutation(pos.begin(), pos.end()));
    check(match == !recognize_ranks(4, ranks).empty());
    accepted += match;
  }
  check(total == 4683);
  std::cerr << "weak orders " << total << ", accepted " << accepted << "\n";
  for (U n = 3; n <= 10; ++n) {
    V order(n);
    std::iota(order.begin(), order.end(), 0);
    auto rows = certificate(order);
    check(recognize(n, rows) == order);
    auto damaged = rows;
    damaged.back()[3] = 0;
    check(recognize(n, damaged).empty());
    damaged = rows;
    damaged[0][6] = 1;
    check(recognize(n, damaged).empty());
    damaged = rows;
    damaged[0] = damaged[1];
    check(recognize(n, damaged).empty());
    rows.pop_back();
    check(recognize(n, rows).empty());
  }
}

template <class F> auto time_ns(F fn) {
  auto t = Clock::now();
  fn();
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - t)
      .count();
}

void trial(U n, std::mt19937 &rng) {
  bool dense = n < 10000;
  V order(n), pos(n);
  std::iota(order.begin(), order.end(), 0);
  std::shuffle(order.begin(), order.end(), rng);
  for (U i = 0; i < n; ++i)
    pos[order[i]] = i;
  auto rows = certificate(order);
  std::shuffle(rows.begin(), rows.end(), rng);
  U width = std::bit_width(n - 1);
  Packed positions(width, n);
  for (U a = 0; a < n; ++a)
    positions.put(a, pos[a]);
  size_t slots = dense ? uint64_t(n) * (n - 1) / 2 : 0;
  Packed pairs(width, slots);
  V ranks(slots);
  if (dense) {
    for (U a = 0; a < n; ++a)
      for (U b = 0; b < a; ++b) {
        U d = gap(pos[a], pos[b]);
        // Different residues at the same separation receive different ranks,
        // preserving every incident tie while splitting some disjoint pairs.
        ranks[slot(a, b)] = d * (d - 1) / 2 + std::min(pos[a], pos[b]) % d;
        pairs.put(slot(a, b), d - 1);
      }
    auto &one = ranks[slot(order[n / 2], order[n / 2 + 1])];
    U keep = one;
    one = 1;
    check(recognize_ranks(n, ranks).empty());
    one = keep;
  }
  std::vector<Triple> questions(count);
  V answers(count), expected(count);
  for (int block = -1; block < 24; ++block) {
    // Time only conversion to direct positions after reading the input.
    V builders = dense ? V{0, 1} : V{0};
    std::shuffle(builders.begin(), builders.end(), rng);
    for (U k : builders) {
      V result;
      auto dt = time_ns(
          [&] { result = k ? recognize_ranks(n, ranks) : recognize(n, rows); });
      check(result.size() == n);
      bool reverse = result[order[0]] == n - 1;
      for (U i = 0; i < n; ++i)
        check(result[i] == (reverse ? n - 1 - pos[i] : pos[i]));
      if (block >= 0)
        std::cout << n << ',' << block << ','
                  << (k ? "rank_check" : "tie_check") << ','
                  << (k ? 4 * slots : 28 * rows.size()) << ",0,0," << dt
                  << '\n';
    }
    U ties = 0;
    std::uniform_int_distribution<U> pick(0, n - 1);
    for (U i = 0; i < count; ++i) {
      U x = pick(rng), y = pick(rng), z = pick(rng);
      if (i % 4 == 0) {
        x = std::clamp(x, 1U, n - 2);
        U step = 1 + pick(rng) % std::min(x, n - 1 - x);
        y = x - step;
        z = x + step;
      } else {
        while (x == y)
          y = pick(rng);
        while (z == x || z == y)
          z = pick(rng);
      }
      questions[i] = {order[x], order[y], order[z]};
      // Independent check from the signed difference of the two squares.
      int64_t xy = int64_t(x) - y, xz = int64_t(x) - z;
      auto delta = xy * xy - xz * xz;
      expected[i] = delta < 0 ? 1 : delta == 0 ? 2 : 4;
      ties += expected[i] == 2;
    }
    V methods = dense ? V{0, 1, 2} : V{0, 1};
    std::shuffle(methods.begin(), methods.end(), rng);
    for (U k : methods) {
      auto dt = time_ns([&] {
        if (k == 0)
          for (U i = 0; i < count; ++i) {
            auto [a, b, c] = questions[i];
            answers[i] = mask(gap(pos[a], pos[b]), gap(pos[a], pos[c]));
          }
        if (k == 1)
          for (U i = 0; i < count; ++i) {
            auto [a, b, c] = questions[i];
            U p = positions.get(a);
            answers[i] =
                mask(gap(p, positions.get(b)), gap(p, positions.get(c)));
          }
        if (k == 2)
          for (U i = 0; i < count; ++i) {
            auto [a, b, c] = questions[i];
            answers[i] = mask(pairs.get(slot(a, b)), pairs.get(slot(a, c)));
          }
      });
      check(answers == expected);
      const char *name = k == 0 ? "pos32" : k == 1 ? "packed" : "pairs";
      auto bytes =
          k == 0 ? 4 * pos.size() : (k == 1 ? positions : pairs).data.size();
      if (block >= 0)
        std::cout << n << ',' << block << ',' << name << ',' << bytes << ','
                  << count << ',' << ties << ',' << dt << '\n';
    }
  }
}

int main() {
  static_assert(std::endian::native == std::endian::little);
  small_checks();
  std::mt19937 rng(312452);
  std::cout << "entities,block,method,bytes,queries,ties,ns\n";
  trial(6119, rng);
  trial(1048576, rng);
  rusage usage{};
  getrusage(RUSAGE_SELF, &usage);
  std::cerr << "peak KiB " << usage.ru_maxrss << "\n";
}
