#pragma once
#include "model.hpp"

namespace gcd_search {
// Two roots in a single read. In proof coordinates U,O,V are
// -d,0,2d. A helper Y obeying the two ties has squared norm 16d²
// and projection 7d/2. Read 2*YB ? YO to test OB in {3d,4d}.
inline Plan paired_test(int u, int o, int v, int b, int y, Plan answer) {
  Placement probe{y, {{{y, v, u, 2}, 0}, {{o, v, y, 2}, 0}}};
  return place(probe, read_batch({{y, b, o, 2}}, {resume(), answer, resume()}));
}

// All reflection vacancies follow from the strict cuts on this path.
// The new test point is off the line, so an axial helper can be reused.
inline Plan fewer_reads(int n) {
  if (n < 4 || n > 6)
    throw invalid_argument("no paired candidate at this cutoff");
  auto mirror = [](int y, int pivot, int from, Plan next) {
    return place({y, {{{pivot, from, y, 1}, 0}, {{from, pivot, y, 2}, 0}}}, next);
  };
  auto side = [&](int a, int b) {
    constexpr int x = 1;
    auto arm = report(min(a, x), max(a, x));
    auto other = report(b, 3);
    if (n == 4) {
      auto quarters = paired_test(3, a, 4, b, 5, arm);
      return mirror(3, a, x, mirror(4, x, a, quarters));
    }
    if (n == 5) {
      auto small = mirror(3, x, a, mirror(4, 3, x, paired_test(a, x, 4, b, 3, arm)));
      auto large = mirror(3, x, a, read_batch({{3, b, x, 2}}, {resume(), other, resume()}));
      return read_batch({{x, a, b, 2}}, {small, arm, large});
    }
    auto small = mirror(4, 3, a, paired_test(x, 3, 4, b, 5, arm));
    auto large = mirror(4, b, 3, mirror(5, 4, b, paired_test(5, 4, 3, x, 6, other)));
    return mirror(3, x, a, read_batch({{3, x, b, 2}}, {small, arm, large}));
  };
  return read_batch({{1, 0, 2, 1}}, {side(0, 2), report(0, 1), side(2, 0)});
}
} // namespace gcd_search
