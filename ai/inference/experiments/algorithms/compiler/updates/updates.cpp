// Versioned weak components for one subject comparing adjacent alternatives.
// Slot i records the comparison between alternatives i and i+1.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <numeric>
#include <random>
#include <string>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using V = std::vector<U>;
using Facts = std::vector<uint8_t>;
using Clock = std::chrono::steady_clock;
constexpr U n = 1 << 20, width = 1024;

struct Part {
  U lo;
  V group, start, arcs, rank;
  U hi() const { return lo + group.size(); }
  size_t bytes() const {
    return 4 * (1 + group.size() + start.size() + arcs.size() + rank.size());
  }
  bool operator==(const Part &) const = default;

  Part(const Facts &f, U first, U stop) : lo(first), group(stop - first) {
    for (U i = 1; i < group.size(); ++i)
      group[i] = group[i - 1] + (f[lo + i - 1] != 2);
    U g = group.back() + 1;
    start.resize(g + 1);
    V in(g);
    auto edges = [&](auto visit) {
      for (U i = 1; i < group.size(); ++i) {
        auto choice = f[lo + i - 1];
        if (choice == 1)
          visit(group[i - 1], group[i]);
        if (choice == 4)
          visit(group[i], group[i - 1]);
      }
    };
    edges([&](U a, U b) {
      ++start[a + 1];
      ++in[b];
    });
    std::partial_sum(start.begin(), start.end(), start.begin());
    V pos = start;
    arcs.resize(start.back());
    edges([&](U a, U b) { arcs[pos[a]++] = b; });
    V queue;
    queue.reserve(g);
    for (U i = 0; i < g; ++i)
      if (!in[i])
        queue.push_back(i);
    rank.resize(g);
    for (U i = 0; i < queue.size(); ++i) {
      U a = queue[i];
      rank[a] = i;
      for (U j = start[a]; j < start[a + 1]; ++j)
        if (--in[arcs[j]] == 0)
          queue.push_back(arcs[j]);
    }
    assert(queue.size() == g);
  }
};

using Version = std::vector<std::shared_ptr<const Part>>;
auto locate(const Version &v, U a) {
  return std::lower_bound(v.begin(), v.end(), a,
                          [](const auto &p, U id) { return p->hi() <= id; });
}
void append(Version &v, const Facts &f, U lo, U stop) {
  for (U i = lo; i < stop; ++i)
    if (i + 1 == stop || !f[i]) {
      v.push_back(std::make_shared<Part>(f, lo, i + 1));
      lo = i + 1;
    }
}
Version build(const Facts &f) {
  Version v;
  append(v, f, 0, f.size() + 1);
  return v;
}
Version patch(const Version &base, const Facts &f, U slot) {
  // Both old components are affected if this edit adds a bridge.
  auto a = locate(base, slot), b = locate(base, slot + 1);
  U hi = b == base.end() ? slot + 2 : (*b)->hi();
  Version v;
  v.reserve(base.size() + 1);
  v.insert(v.end(), base.begin(), a);
  append(v, f, (*a)->lo, hi);
  if (b != base.end())
    v.insert(v.end(), b + 1, base.end());
  return v;
}

U answer(const Version &v, U a, U b) {
  auto it = locate(v, a);
  if (it == v.end() || it != locate(v, b))
    return 7;
  auto &p = **it;
  U x = p.group[a - p.lo], y = p.group[b - p.lo], mask = 1;
  if (x == y)
    return 2;
  if (p.rank[x] > p.rank[y]) {
    std::swap(x, y);
    mask = 4;
  }
  V stack{x};
  while (!stack.empty()) {
    U i = stack.back();
    stack.pop_back();
    for (U j = p.start[i]; j < p.start[i + 1]; ++j) {
      U k = p.arcs[j];
      if (k == y)
        return mask;
      if (p.rank[k] < p.rank[y])
        stack.push_back(k);
    }
  }
  return 7;
}
long elapsed(Clock::time_point t) {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - t)
      .count();
}

int main(int argc, char **argv) {
  assert(argc == 3);
  bool giant = std::string(argv[1]) == "giant";
  int trials = std::stoi(argv[2]);
  std::mt19937 rng(19481 + giant);
  Facts old(n - 1, 1);
  for (U i = 0; i < n - 1; ++i) {
    if (i % 13 == 0)
      old[i] = 2;
    if ((i + 1) % width == 0 && (!giant || i == width - 1))
      old[i] = 0;
  }
  auto base = build(old);
  std::array<std::string, 5> edits{"flip", "delete", "append", "bridge",
                                   "split_tie"};
  for (int block = -1; block < trials; ++block) {
    std::shuffle(edits.begin(), edits.end(), rng);
    for (auto &kind : edits) {
      Facts f = old;
      U boundary =
          giant ? width - 1 : width * (1 + rng() % (n / width - 1)) - 1;
      U slot = width + rng() % (n - width - 3);
      if (kind == "append") {
        slot = n - 1;
        f.push_back(1);
      } else if (kind == "bridge") {
        slot = boundary;
        f[slot] = 1;
      } else {
        while (old[slot] != (kind == "split_tie" ? 2 : 1) || !old[slot + 1] ||
               !old[slot - 1])
          slot = width + rng() % (n - width - 3);
        f[slot] = kind == "delete" ? 0 : kind == "flip" ? 4 : 1;
      }
      // Compare normalized decision slots when no change record is supplied.
      // Scan the complete common prefix to ensure exactly one edit.
      auto t = Clock::now();
      auto [a, b] = std::mismatch(old.begin(), old.end(), f.begin());
      auto found = a - old.begin();
      assert(found == slot);
      assert(a == old.end() ? f.size() == old.size() + 1
                            : std::equal(a + 1, old.end(), b + 1, f.end()));
      auto scan = elapsed(t);
      bool fullfirst = rng() % 2;
      Version local, full;
      long full_ns = 0, patch_ns = 0;
      for (bool all : {fullfirst, !fullfirst}) {
        t = Clock::now();
        if (all) {
          full = build(f);
          full_ns = elapsed(t);
        } else {
          local = patch(base, f, found);
          patch_ns = elapsed(t);
        }
      }
      assert(local.size() == full.size());
      size_t changed = 0, total = 0;
      for (U i = 0; i < local.size(); ++i) {
        assert(*local[i] == *full[i]);
        total += full[i]->bytes();
        if (local[i].use_count() == 1)
          changed += local[i]->bytes();
      }
      U expected = f[slot] ? f[slot] : 7;
      assert(answer(local, slot, slot + 1) == expected);
      assert(answer(base, slot, slot + 1) != expected);
      assert(answer(full, slot, slot + 1) == expected);
      assert(answer(base, 3, 9) == 1 && answer(local, 3, 9) == 1);
      // Longer comparisons through the edit, including ties and direction
      // changes.
      U l = slot - 1, r = std::min<U>(slot + 2, f.size());
      U target = 1;
      if (!f[slot] || (f[slot] == 4 && (f[l] == 1 || f[slot + 1] == 1)))
        target = 7;
      if (f[slot] == 4 && f[l] == 2 && f[slot + 1] == 2)
        target = 4;
      assert(answer(local, l, r) == target);
      rusage stats{};
      getrusage(RUSAGE_SELF, &stats);
      if (block >= 0)
        std::cout << argv[1] << ',' << block << ',' << kind << ',' << slot
                  << ',' << fullfirst << ',' << scan << ',' << full_ns << ','
                  << patch_ns << ',' << total << ',' << changed << ','
                  << local.size() << ',' << stats.ru_maxrss << '\n';
    }
  }
}
