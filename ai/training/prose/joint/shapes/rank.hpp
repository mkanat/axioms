// Experiments from the same tied first column. All outcomes use the first
// supporting training site as the last tie-breaker, including count ties.
#pragma once
#include "matrix.hpp"
#include <numeric>
#include <string_view>

namespace shapes {
enum Method {
  first,
  frequency,
  last,
  adjacent,
  singles,
  triples,
  after_singles,
  loose,
  moved,
  single_votes,
  triple_votes,
  loose_votes,
  moved_votes,
  single_count,
  triple_count,
  touching,
  separated,
  methods
};
constexpr std::array labels{"first",         "frequency",    "last",
                            "adjacent",      "singles",      "triples",
                            "after_singles", "loose",        "moved",
                            "single_votes",  "triple_votes", "loose_votes",
                            "moved_votes",   "single_count", "triple_count",
                            "touching",      "separated"};
static_assert(labels.size() == methods);
using Decisions = std::array<Id, methods>; // indices within one frame
using Tallies = std::array<Wide, methods>;

inline void compare(Evidence &x, const Evidence &y) {
  for (Id j = 0; j < length; ++j)
    x.seen.single[j] = std::max(x.seen.single[j], y.seen.single[j]);
  for (Id j = 0; j < pairs; ++j) {
    x.seen.joint[j] = std::max(x.seen.joint[j], y.seen.joint[j]);
    x.moved.joint[j] = std::max(x.moved.joint[j], y.moved.joint[j]);
    x.all_triples[j] = std::max(x.all_triples[j], y.all_triples[j]);
  }
}

template <class Counts> inline Wide occupied(const Counts &c) {
  return std::ranges::count_if(c, [](auto x) { return x != 0; });
}

inline Tallies values(const Evidence &t, const Evidence &most, Id freq) {
  Tallies v{};
  v[frequency] = freq;
  v[last] = t.seen.single[0];
  v[adjacent] = (Wide(t.seen.joint[0]) << 32) + v[last];
  v[singles] = occupied(t.seen.single);
  v[triples] = occupied(t.seen.joint);
  v[after_singles] = v[singles] * (1 + pairs) + v[triples];
  v[loose] = occupied(t.all_triples);
  v[moved] = occupied(t.moved.joint);

  for (Id j = 0; j < length; ++j) {
    auto n = t.seen.single[j];
    v[single_count] += n;
    v[single_votes] += n && n == most.seen.single[j];
  }
  for (Id d = 2; d <= length; ++d)
    for (Id j = 1; j < d; ++j) {
      auto i = shape(d, j), n = t.seen.joint[i];
      auto top = n && n == most.seen.joint[i];
      v[triple_count] += n;
      v[triple_votes] += top;
      v[loose_votes] +=
          t.all_triples[i] && t.all_triples[i] == most.all_triples[i];
      v[moved_votes] +=
          t.moved.joint[i] && t.moved.joint[i] == most.moved.joint[i];
      v[touching] += top && j + 1 == d;
      v[separated] += top && j >= 2 && j + 2 <= d;
    }
  return v;
}

inline Decisions choose(const Reading &data, Frame f, Span offsets, Id ends) {
  Evidence highest{};
  for (Id i = f.begin; i < f.begin + f.n; ++i)
    compare(highest, data.evidence[i]);
  Decisions choices{};
  Tallies best{};
  for (Id j = 0; j < f.n; ++j) {
    Id y = data.requests.options[f.begin + j].mass;
    auto n = y ? offsets[y + 1] - offsets[y] : ends;
    auto vote = values(data.evidence[f.begin + j], highest, n);
    for (Id h = 0; h < methods; ++h)
      if (vote[h] > best[h]) {
        best[h] = vote[h];
        choices[h] = j;
      }
  }
  return choices;
}
} // namespace shapes
