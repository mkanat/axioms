// Ordinary occupied positions, drawn from separate articles.
#pragma once
#include "rows.hpp"
#include <span>

namespace edits {
struct Usage {
  std::vector<Sample> sample;
  std::vector<Range> ranges;
  explicit Usage(Path folder)
      : sample(read<Sample>(folder / "samples")),
        ranges(read<Range>(folder / "ranges")) {
    check(!ranges.empty() && ranges.back().start == sample.size(),
          "Bad usage offsets");
  }
  std::span<const Sample> visits(Id x) const {
    auto a = ranges.at(x).start, z = ranges.at(x + 1).start;
    return std::span(sample).subspan(a, z - a);
  }
};

// Keep ordinary joint positions as well as individual occupied columns.
// The counts are set intersections. Multiplicity within a row never votes.
template <class T> struct Positions {
  std::vector<T> keys;
  void reset() { keys.clear(); }
  void add(T key) { keys.push_back(key); }
  void finish() {
    std::ranges::sort(keys);
    keys.erase(std::unique(keys.begin(), keys.end()), keys.end());
  }
  Id common(const Positions &other) const {
    Id i = 0, j = 0, n = 0;
    while (i < keys.size() && j < other.keys.size()) {
      auto a = keys[i], b = other.keys[j];
      if (a == b)
        ++n;
      i += a <= b;
      j += b <= a;
    }
    return n;
  }
};

inline Wide pairkey(Id left, Id right) { return (Wide(left) << 32) | right; }
struct Occupied {
  Positions<Wide> signed_cells, inner, outer;
  Positions<Id> plain;
  void reset() {
    signed_cells.reset();
    inner.reset();
    outer.reset();
    plain.reset();
  }
  void add(Sides s) {
    for (Id i = 0; i < 4; ++i)
      if (s[i]) {
        signed_cells.add(pairkey(i, s[i]));
        plain.add(s[i]);
      }
    inner.add(pairkey(s[1], s[2]));
    if (s[0] && s[3])
      outer.add(pairkey(s[0], s[3]));
  }
  void finish() {
    signed_cells.finish();
    inner.finish();
    outer.finish();
    plain.finish();
  }
};

struct Result {
  Id common_pages, signed_count, any, inner, outer, mirrored, swapped,
      left_cells, right_cells;
};
static_assert(sizeof(Result) == 9 * 4);

struct Compare {
  Occupied left, right;
  Positions<Wide> flip, back;
  Result count(const Usage &u, Id x, Id y) {
    left.reset();
    right.reset();
    flip.reset();
    back.reset();
    auto a = u.visits(x), b = u.visits(y);
    Id shared = 0, i = 0, j = 0;
    // Remove every common article from both samples before counting.
    while (i < a.size() || j < b.size()) {
      if (j == b.size() || (i < a.size() && a[i].page < b[j].page)) {
        left.add(a[i++].sides);
      } else if (i == a.size() || b[j].page < a[i].page) {
        const auto &s = b[j++].sides;
        right.add(s);
        for (Id k = 0; k < 4; ++k)
          if (s[k])
            flip.add(pairkey(3 - k, s[k]));
        back.add(pairkey(s[2], s[1]));
      } else {
        ++i;
        ++j;
        ++shared;
      }
    }
    left.finish();
    right.finish();
    flip.finish();
    back.finish();
    return {shared,
            left.signed_cells.common(right.signed_cells),
            left.plain.common(right.plain),
            left.inner.common(right.inner),
            left.outer.common(right.outer),
            left.signed_cells.common(flip),
            left.inner.common(back),
            Id(left.signed_cells.keys.size()),
            Id(right.signed_cells.keys.size())};
  }
};
} // namespace edits
