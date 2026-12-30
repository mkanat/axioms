// A bounded benchmark for fully covered records. Input to certificate checks
// is a tie-contracted DAG with groups numbered in topological order.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using V = std::vector<U>;
using Clock = std::chrono::steady_clock;
constexpr U none = UINT32_MAX;

struct Pair {
  U a, b;
};
struct Input {
  U n;
  std::vector<Pair> pairs;
  V group, offsets{0}, incoming;
  bool total = true;
  size_t key(Pair p) const {
    U a = std::max(p.a, p.b), b = std::min(p.a, p.b);
    return size_t(a) * (a - 1) / 2 + b;
  }

  // Last-subject links are legal judgments between pairs sharing an Entity.
  // Every input covers all pairs in order of their group numbers.
  Input(U n, std::string kind) : n(n) {
    size_t m = size_t(n) * (n - 1) / 2;
    pairs.reserve(m);
    group.reserve(m);
    offsets.reserve(m + 1);
    incoming.reserve(2 * m);
    V prev(n, none);
    for (U a = 0; a + 1 < n; ++a) {
      for (U k = 0; k < n - 1 - a; ++k) {
        U b = kind == "chain" && !(a % 2) ? n - 1 - k : a + k + 1;
        U g = offsets.size() - 1;
        pairs.push_back({a, b});
        if (kind == "ties" && k % 4 != 0) {
          // Tie to the previous distance of subject a. Add an arrow
          // from the last group involving b if one exists.
          --g;
          if (prev[b] != none)
            incoming.push_back(prev[b]);
          offsets.back() = incoming.size();
        } else {
          if (kind == "chain") {
            if (g)
              incoming.push_back(g - 1);
          } else {
            if (prev[a] != none && !(kind == "local" && k == 0))
              incoming.push_back(prev[a]);
            if (prev[b] != none && prev[b] != prev[a] &&
                !(kind == "gap" && a == n - 3 && b == n - 1))
              incoming.push_back(prev[b]);
          }
          offsets.push_back(incoming.size());
        }
        group.push_back(g);
        prev[a] = prev[b] = g;
      }
    }
    // A transition between each two consecutive groups forces a global order.
    for (U i = 1; i + 1 < offsets.size(); ++i)
      if (std::find(incoming.begin() + offsets[i],
                    incoming.begin() + offsets[i + 1],
                    i - 1) == incoming.begin() + offsets[i + 1]) {
        total = false;
        break;
      }
  }
};

struct Finder {
  const Input &in;
  V pending, stamps;
  U epoch = 0;
  uint64_t searches = 0;
  explicit Finder(const Input &in) : in(in) {}
  bool reaches(U from, U to) {
    if (from == none || from == to)
      return true;
    for (U j = in.offsets[to]; j < in.offsets[to + 1]; ++j)
      if (in.incoming[j] == from)
        return true;
    ++searches;
    if (stamps.empty())
      stamps.resize(in.offsets.size());
    pending.clear();
    pending.push_back(to);
    ++epoch;
    while (!pending.empty()) {
      U current = pending.back();
      pending.pop_back();
      for (U j = in.offsets[current]; j < in.offsets[current + 1]; ++j) {
        U p = in.incoming[j];
        if (p == from)
          return true;
        if (p > from && stamps[p] != epoch) {
          stamps[p] = epoch;
          pending.push_back(p);
        }
      }
    }
    return false;
  }

  bool certify(const V &rank, const std::string &method) {
    if (method == "sort") {
      V row;
      row.reserve(in.n);
      for (U a = 0; a < in.n; ++a) {
        row.clear();
        for (U b = 0; b < in.n; ++b)
          if (a != b)
            row.push_back(rank[in.key({a, b})]);
        std::sort(row.begin(), row.end());
        for (U j = 1; j < row.size(); ++j)
          if (!reaches(row[j - 1], row[j]))
            return false;
      }
      return true;
    }
    if (in.total && method == "unique")
      return true;
    V last(in.n, none);
    for (size_t i = 0; i < in.pairs.size(); ++i) {
      auto [a, b] = in.pairs[i];
      U g = in.group[i];
      if (!reaches(last[a], g) || !reaches(last[b], g))
        return false;
      last[a] = last[b] = g;
    }
    return true;
  }
};

V emit(const Input &in) {
  V rank(in.pairs.size(), none);
  for (size_t i = 0; i < in.pairs.size(); ++i) {
    auto &slot = rank[in.key(in.pairs[i])];
    if (slot != none)
      throw std::runtime_error("duplicate pair");
    slot = in.group[i];
  }
  return rank;
}

// Check all three methods against transitive closure on small, independently
// thinned DAGs, including cases needing indirect paths across several subjects.
void differential() {
  std::mt19937 rng(991);
  size_t indirect = 0;
  for (std::string kind : {"chain", "local", "ties", "gap"}) {
    for (U k = 0; k < 500; ++k) {
      Input in(5 + rng() % 7, kind);
      auto refs = in.incoming;
      auto offsets = in.offsets;
      in.incoming.clear();
      in.offsets = {0};
      in.total = true;
      size_t m = offsets.size() - 1;
      std::vector<V> reach(m, V(m));
      for (U i = 0; i < m; ++i) {
        reach[i][i] = 1;
        for (U j = offsets[i]; j < offsets[i + 1]; ++j) {
          if (k % 5 && rng() % 9 == 0)
            continue;
          U p = refs[j];
          in.incoming.push_back(p);
          for (U t = 0; t <= p; ++t)
            reach[i][t] |= reach[p][t];
        }
        in.offsets.push_back(in.incoming.size());
        if (i && !reach[i][i - 1])
          in.total = false;
      }
      V rank = emit(in);
      bool ok = true;
      for (U a = 0; a < in.n; ++a)
        for (U b = 0; b < in.n; ++b)
          if (b != a)
            for (U c = b + 1; c < in.n; ++c)
              if (c != a) {
                U x = rank[in.key({a, b})], y = rank[in.key({a, c})];
                ok &= reach[x][y] || reach[y][x];
              }
      for (std::string method : {"sort", "scan", "unique"}) {
        Finder find(in);
        if (find.certify(rank, method) != ok)
          throw std::runtime_error("differential");
        if (ok)
          indirect += find.searches;
      }
    }
  }
  std::cerr << "Small complete inputs needing indirect proofs: " << indirect
            << " successful checks\n";
}

int main(int argc, char **argv) {
  if (argc == 1) {
    differential();
    return 0;
  }
  if (argc != 5)
    return 1;
  U n = std::stoul(argv[1]);
  if (n < 5 || n > 6119)
    return 1;
  std::string kind = argv[2];
  unsigned blocks = std::stoul(argv[3]);
  std::mt19937 rng(std::stoul(argv[4]));
  Input in(n, kind);
  std::vector<std::string> methods = {"sort", "scan"};
  if (kind == "chain")
    methods = {"unique"};
  auto ns = [](auto dt) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(dt).count();
  };
  for (unsigned i = 0; i <= blocks; ++i) {
    auto t0 = Clock::now();
    V ranks = emit(in);
    auto t1 = Clock::now();
    std::shuffle(methods.begin(), methods.end(), rng);
    for (U order = 0; order < methods.size(); ++order) {
      auto &method = methods[order];
      Finder f(in);
      auto start = Clock::now();
      bool complete = f.certify(ranks, method);
      auto end = Clock::now();
      if (complete != (kind != "gap"))
        throw std::runtime_error("wrong result");
      rusage usage{};
      getrusage(RUSAGE_SELF, &usage);
      if (i)
        std::cout << n << ',' << kind << ',' << ranks.size() << ','
                  << in.offsets.size() - 1 << ',' << in.incoming.size() << ','
                  << i << ',' << order << ',' << method << ',' << ns(t1 - t0)
                  << ',' << ns(end - start) << ',' << f.searches << ','
                  << complete << ',' << usage.ru_maxrss << '\n';
    }
  }
}
