// Ordered, disjoint, case-sensitive Collections within one article.
// All comparisons use actual token bytes. Hashes address buckets only.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <stdexcept>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace revisions {
using Id = uint32_t;
using Line = std::string_view;
using Rows = std::vector<Line>;

inline void require(bool ok, const char *message) {
  if (!ok)
    throw std::runtime_error(message);
}

inline Rows lines(Line page, size_t count) {
  Rows result;
  result.reserve(count);
  while (!page.empty()) {
    auto i = page.find('\n');
    require(i != Line::npos, "Incomplete paragraph");
    result.push_back(page.substr(0, i));
    page.remove_prefix(i + 1);
  }
  require(result.size() == count, "Inconsistent paragraph count");
  return result;
}

// Count every overlapping triple at each end. A repeated triple in
// either article cannot provide a unique displacement.
struct Triple {
  Id old, a, fresh = 0, b = 0;
  bool seen = false, ambiguous = false;
};
using Slots = std::unordered_map<Line, Triple>;
using Widths = std::vector<Id>;
inline Widths index(const Rows &rows, Slots &slots, bool fresh) {
  Widths widths(rows.size());
  for (Id r = 0; r < rows.size(); ++r) {
    const auto line = rows[r];
    size_t start = 0, previous = 0, next = 0;
    while (next < line.size()) {
      size_t stop = line.find(' ', next);
      if (stop == Line::npos)
        stop = line.size();
      Id k = widths[r]++;
      if (k >= 2) {
        Line key = line.substr(start, stop - start);
        if (!fresh) {
          auto [it, unique] = slots.try_emplace(key, Triple{r, k - 2});
          if (!unique)
            it->second.ambiguous = true;
        } else if (auto it = slots.find(key); it != slots.end()) {
          auto &t = it->second;
          if (t.seen)
            t.ambiguous = true;
          t.seen = true;
          t.fresh = r;
          t.b = k - 2;
        }
      }
      start = previous;
      previous = next;
      next = stop + 1;
    }
  }
  return widths;
}

struct Match {
  Id old, fresh, a, b;
  auto operator<=>(const Match &) const = default;
};
using Matches = std::vector<Match>;

// Disjoint triples ending earlier by at least three tokens in BOTH
// paragraphs may precede this triple. For each feasible chain length keep
// the least new starting position. Activate an earlier result only once it
// can no longer overlap in the old paragraph either.
inline Id chain(const Matches &at, size_t first, size_t stop) {
  Widths lengths(stop - first), least;
  Id best = 0;
  size_t available = first;
  for (size_t i = first; i < stop; ++i) {
    while (at[available].a + 3 <= at[i].a) {
      Id size = lengths[available - first], b = at[available].b;
      if (size > least.size()) {
        require(size == least.size() + 1, "Missing shorter chain");
        least.push_back(b);
      } else {
        least[size - 1] = std::min(least[size - 1], b);
      }
      ++available;
    }
    Id possible = at[i].b < 3 ? 0
                              : std::upper_bound(least.begin(), least.end(),
                                                 at[i].b - 3) -
                                    least.begin();
    lengths[i - first] = 1 + possible;
    best = std::max(best, 1 + possible);
  }
  return best;
}

struct Best {
  Id value = 0, rival = 0, other = 0;
  void offer(Id score, Id other_row) {
    if (score > value) {
      rival = value;
      value = score;
      other = other_row;
    } else {
      rival = std::max(rival, score);
    }
  }
};

struct Alignment {
  Widths old, fresh;
  std::vector<Best> forward, reverse;
  explicit Alignment(const Rows &x, const Rows &y)
      : forward(x.size()), reverse(y.size()) {
    Slots slots;
    old = index(x, slots, false);
    fresh = index(y, slots, true);
    Matches at;
    at.reserve(slots.size());
    for (const auto &[_, t] : slots)
      if (t.seen && !t.ambiguous)
        at.push_back({t.old, t.fresh, t.a, t.b});
    std::sort(at.begin(), at.end());
    for (size_t i = 0; i < at.size();) {
      Id p = at[i].old, q = at[i].fresh;
      size_t j = i + 1;
      while (j < at.size() && at[j].old == p && at[j].fresh == q)
        ++j;
      Id score = chain(at, i, j);
      forward[p].offer(score, q);
      reverse[q].offer(score, p);
      i = j;
    }
  }

  enum Outcome { none, few, sparse, margin, reciprocal, retained };
  Outcome check(Id i) const {
    auto [value, rival, q] = forward[i];
    if (!value)
      return none;
    if (value < 3)
      return few;
    // 3 times the number of disjoint triples must cover three fifths.
    if (5 * value < std::max(old[i], fresh[q]))
      return sparse;
    if (value < rival + 2)
      return margin;
    const auto &back = reverse[q];
    if (back.other != i || back.value < back.rival + 2)
      return reciprocal;
    return retained;
  }
};
} // namespace revisions
