#pragma once
// Positions within two renderings supplied as a pair. No terminal symbol
// occupies a position in an incomplete right-hand row.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <map>
#include <span>
#include <stdexcept>
#include <tuple>
#include <vector>

using Id = int;
using Text = std::vector<Id>;
using Line = std::span<const Id>;
constexpr Id START = 0;
constexpr Id END = 1;
constexpr int WIDE = 6;

struct Rows {
  Text a, b;
};

struct At {
  int x = 0, y = 0;
  auto operator<=>(const At &) const = default;
};

struct Segment {
  At first;
  At last;
  int width() const { return last.x - first.x; }
  int height() const { return last.y - first.y; }
  bool both() const { return width() > 0 && height() > 0; }
  Line left(Line a) const { return a.subspan(first.x, width()); }
  Line right(Line b) const { return b.subspan(first.y, height()); }
};

using Cuts = std::vector<At>;
using Partition = std::vector<Cuts>;
using Corpus = std::vector<Rows>;
using Exchange = std::pair<Text, Text>;

inline Text copy_part(Line line) { return {line.begin(), line.end()}; }

inline bool starts(Line a, Line x) {
  return a.size() >= x.size() && std::equal(x.begin(), x.end(), a.begin());
}

struct Anchor {
  Segment z;
  int count = 0;
  auto order(At from) const {
    return std::tuple(z.width() + z.height(), count,
                      -std::abs((z.first.x - from.x) - (z.first.y - from.y)),
                      -z.first.x, -z.first.y);
  }
};

struct Relation {
  Text a, b;
  int n;
};

struct Exchanges {
  // Every partner is the sole most common nonidentity at the other
  // partner's position, looking in *both* directions.
  std::map<Id, std::vector<Relation>> origins;
  int size = 0;
  int additional = 0;

  Anchor changed(Line a, Line b, Segment s) const {
    Anchor best{};
    for (int i = s.first.x; i < s.last.x; ++i) {
      auto p = origins.find(a[i]);
      if (p == origins.end())
        continue;
      for (auto &r : p->second) {
        const int dx = int(r.a.size()), dy = int(r.b.size());
        if (i + dx > s.last.x || !starts(a.subspan(i), r.a))
          continue;
        for (int j = s.first.y; j + dy <= s.last.y; ++j) {
          if (!starts(b.subspan(j), r.b))
            continue;
          // Counting an entire unresolved interval again reveals no new cut.
          if (dx == s.width() && dy == s.height())
            continue;
          Anchor probe{{{i, j}, {i + dx, j + dy}}, r.n};
          if (probe.order(s.first) > best.order(s.first))
            best = probe;
        }
      }
    }
    return best;
  }
};

inline Anchor identical(Line a, Line b, Segment s) {
  Anchor best{};
  for (int i = s.first.x; i < s.last.x; ++i) {
    for (int j = s.first.y; j < s.last.y; ++j) {
      if (a[i] != b[j])
        continue;
      int k = 1;
      while (i + k < s.last.x && j + k < s.last.y && a[i + k] == b[j + k])
        ++k;
      Anchor probe{{{i, j}, {i + k, j + k}}, 0};
      if (probe.order(s.first) > best.order(s.first))
        best = probe;
    }
  }
  return best;
}

inline Anchor find_origin(Line a, Line b, Segment s, const Exchanges &pairs) {
  if (!s.both())
    return {};
  auto mass = identical(a, b, s);
  if (mass.z.both() || pairs.size == 0)
    return mass;
  return pairs.changed(a, b, s);
}

// Put cuts before and after each anchor, and inside an identical Collection.
// An interval missing on one side stays attached to the next occupied pair.
// Thus every emitted Collection advances both cursors, up to and including End.
inline void place(Cuts &cuts, At p) {
  At prev = cuts.back();
  if (p.x > prev.x && p.y > prev.y)
    cuts.push_back(p);
}

inline void divide(Line a, Line b, Segment s, const Exchanges &pairs,
                   Cuts &cuts) {
  Anchor base = find_origin(a, b, s, pairs);
  auto z = base.z;
  if (!z.both())
    return;
  divide(a, b, {s.first, z.first}, pairs, cuts);
  place(cuts, z.first);
  if (!base.count) {
    for (int k = 1; k < z.width(); ++k)
      place(cuts, {z.first.x + k, z.first.y + k});
  }
  place(cuts, z.last);
  divide(a, b, {z.last, s.last}, pairs, cuts);
}

inline Cuts align(const Rows &r, const Exchanges &pairs) {
  if (r.a.empty() || r.b.empty() || r.a.back() != END || r.b.back() != END)
    throw std::runtime_error("Expected a pair of complete rows");
  At stop{int(r.a.size()) - 1, int(r.b.size()) - 1};
  Cuts cuts{{0, 0}};
  divide(r.a, r.b, {{}, stop}, pairs, cuts);
  place(cuts, stop);
  place(cuts, {stop.x + 1, stop.y + 1});
  return cuts;
}

inline At observed(Line a, Line prefix, const Exchanges &pairs) {
  // Only the final anchor can be the beginning of the as-yet unmatched
  // ending. Earlier ones to its left cannot change that origin.
  Segment s{{}, {int(a.size()) - 1, int(prefix.size())}};
  while (s.both()) {
    auto z = find_origin(a, prefix, s, pairs).z;
    if (!z.both())
      break;
    s.first = z.last;
  }
  return s.first;
}

struct Support {
  int n = 0, last = -1;
  void see(int row) {
    if (row != last)
      ++n;
    last = row;
  }
};

struct High {
  int n = 0;
  bool unique = false;
  void add(int k) {
    if (k >= n) {
      unique = k > n;
      n = k;
    }
  }
  bool wins(int k) const { return unique && k == n; }
};

inline Partition divide_all(const Corpus &rows, const Exchanges &pairs) {
  Partition table;
  for (auto &r : rows)
    table.push_back(align(r, pairs));
  return table;
}

inline Exchanges learn(const Corpus &rows, const Partition &parts,
                       const Exchanges &previous) {
  std::map<Exchange, Support> counts;
  for (int row = 0; row < int(rows.size()); ++row) {
    auto &cuts = parts.at(row);
    auto &r = rows[row];
    for (int i = 1; i < int(cuts.size()); ++i) {
      Segment z{cuts[i - 1], cuts[i]};
      if (z.width() > WIDE || z.height() > WIDE)
        continue;
      auto a = z.left(r.a), b = z.right(r.b);
      if (a.back() == END || b.back() == END || std::ranges::equal(a, b))
        continue;
      // Pure insertion and deletion may have inherited a common ending.
      // Such a pair is already anchored by Mass.
      if (a.back() == b.back())
        continue;
      counts[{copy_part(a), copy_part(b)}].see(row);
    }
  }
  std::map<Text, High> left, right;
  for (auto &[xy, z] : counts) {
    left[xy.first].add(z.n);
    right[xy.second].add(z.n);
  }
  Exchanges fresh;
  for (auto &[xy, z] : counts) {
    if (z.n < 2 || !left.at(xy.first).wins(z.n) ||
        !right.at(xy.second).wins(z.n))
      continue;
    fresh.origins[xy.first.front()].push_back({xy.first, xy.second, z.n});
    ++fresh.size;
    auto p = previous.origins.find(xy.first.front());
    auto same = [&](const Relation &old) {
      return old.a == xy.first && old.b == xy.second;
    };
    fresh.additional +=
        p == previous.origins.end() || std::ranges::none_of(p->second, same);
  }
  return fresh;
}
