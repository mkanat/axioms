// The two decisions are made independently. Preserve existing support,
// then favor a supported move on the longer opening in a disagreement.
#pragma once
#include "../fixed/evidence.hpp"
#include "proposal.hpp"
#include "reverse.hpp"

namespace shorter {
inline bool fixed_y(const fixed::Record &outside) {
  auto &s = outside.support;
  return s[fixed::F] && s[fixed::Y] > s[fixed::X];
}

struct Longer {
  bool complete, two_sides, stationary, overall, spacing, varied;
  Longer(const Record &r, const fixed::Record &outside, const Reverse &counts)
      : complete(r.visible.has(frame)), two_sides(r.visible.has(fit)),
        stationary(fixed_y(outside)) {
    auto &m = counts.visible;
    overall = 2 * m[back] > m[ready] && !m[left_y];
    spacing = 2 * m[tied_back] > m[tied_gap] && m[tied_back] > m[tied_y];
    varied = r.visible[frame].varied() || r.visible[fit].varied();
  }
  bool take() const {
    return ((complete || two_sides) && !stationary) || overall || spacing;
  }
  Id flags(const Result &a) const {
    return Id(complete) | Id(two_sides) << 1 | Id(stationary) << 2 |
           Id(overall) << 3 | Id(spacing) << 4 | Id(varied) << 5 |
           Id(a.votes == 1) << 6;
  }
};

struct Shorter {
  bool near, before, shared, majority, strong;
  Shorter(const Literal &a, const Literal &b, const Proposal &x,
          const Prompt &q, const Reply &one, const Reply &candidate) {
    auto &p = x.d;
    near = a.width == b.width + 1;
    before = p.x + p.w + a.width <= q.cut;
    shared = std::equal(one.begin(), one.begin() + p.h, candidate.begin());
    majority = 2 * x.whole.pages > b.n;
    strong = x.whole.varied() && x.whole.pages > b.votes;
  }
  bool take() const { return strong && (near || (before && shared)); }
  Id flags(bool prior) const {
    return Id(near) | Id(before) << 1 | Id(shared) << 2 | Id(majority) << 3 |
           Id(prior) << 4 | Id(!prior) << 5 | Id(before && shared) << 6;
  }
};
} // namespace shorter
