#pragma once
#include "limits.hpp"
#include <cmath>

namespace gcd_search {
// In proof units (A=0, X=p, B=n), an elementary gap with one
// helper is a*v+b*y+c. v is its squared norm and y its projection.
// Small integer arithmetic is used only on the fixed inputs below.
struct Linear {
  int64_t a, b, c;
  int64_t minor(Linear v) const { return a * v.b - b * v.a; }
  int64_t det(Linear v, Linear w) const {
    return minor(v) * w.c + v.minor(w) * c + w.minor(*this) * v.c;
  }
};
inline Linear row(Question q, Input t) {
  int64_t x[] = {0, t.numerator, t.denominator, 0};
  auto edge = [&](int i, int j) -> Linear {
    if (i == 3 || j == 3) {
      int64_t d = x[i == 3 ? j : i];
      return {1, -2 * d, d * d};
    }
    auto d = x[i] - x[j];
    return {0, 0, d * d};
  };
  auto u = edge(q.p, q.a), v = edge(q.p, q.b);
  int m = q.scale * q.scale;
  return {m * u.a - v.a, m * u.b - v.b, m * u.c - v.c};
}

// An adversarial run on a strict neighborhood can stop only at a
// genuine exceptional input. Give the solver every rank drop for free.
// Four distinct samples detect a nonzero polynomial of degree at most 3.
inline bool rank_two_covers_half() {
  const array<Input, 4> points = {{{1, 5}, {1, 4}, {1, 3}, {2, 5}}};
  vector<array<Linear, 4>> rows;
  for (auto q : questions(4)) {
    array<Linear, 4> col;
    for (int i = 0; i < 4; i++)
      col[i] = row(q, points[i]);
    rows.push_back(col);
  }
  for (auto &u : rows)
    for (auto &v : rows) {
      int mask = 0;
      for (int i = 0; i < 4; i++)
        if (u[i].minor(v[i]) == 0)
          mask |= 1 << i;
      if (mask == 15)
        continue;
      for (auto &w : rows) {
        int zeros = 0;
        for (int i = 0; i < 4; i++)
          if (u[i].det(v[i], w[i]) == 0)
            zeros |= 1 << i;
        if (zeros != 15)
          mask |= zeros;
      }
      if (mask == 15)
        return true;
    }
  return false;
}
} // namespace gcd_search

namespace gcd_search {
// Initial-helper feasibility at an exact small rational input. Eliminate
// v using the lower and upper affine bounds. Also require v >= y^2.
// An upper bound comes from an elementary sphere, with rational axial
// intercepts. Ignore the parabola for any non-square discriminant.
inline bool first_possible(const Placement &p, Input t, bool *exact = nullptr) {
  if (exact)
    *exact = false;
  if (t.denominator > 1000 || p.spec.size() > 32)
    return true;
  if (exact)
    *exact = true;
  struct End {
    int64_t n, d;
    bool strict;
  };
  End lo{0, 0, false}, hi{0, 0, false};
  auto bound = [&](int64_t b, int64_t c, bool strict) {
    if (b == 0)
      return strict ? c > 0 : c >= 0;
    auto &end = b > 0 ? lo : hi;
    int64_t delta = -c * end.d - b * end.n;
    if (!end.d || delta > 0)
      end = {b > 0 ? -c : c, abs(b), strict};
    else if (!delta)
      end.strict |= strict;
    if (!lo.d || !hi.d)
      return true;
    auto diff = hi.n * lo.d - lo.n * hi.d;
    return diff > 0 || (!diff && !lo.strict && !hi.strict);
  };
  struct Term {
    Linear x;
    bool strict;
  };
  Term lower[36], upper[36];
  int nl = 0, nu = 0;
  auto add = [&](Linear a, bool strict) {
    if (!a.a)
      return bound(a.b, a.c, strict);
    auto *others = a.a > 0 ? upper : lower;
    for (int i = 0; i < (a.a > 0 ? nu : nl); i++) {
      auto [v, open] = others[i];
      if (!bound(abs(a.a) * v.b + abs(v.a) * a.b, abs(a.a) * v.c + abs(v.a) * a.c,
                 open || strict))
        return false;
    }
    if (a.a > 0)
      lower[nl++] = {a, strict};
    else {
      upper[nu++] = {a, strict};
      int64_t disc = a.b * a.b - 4 * a.a * a.c;
      if (disc < 0)
        return false;
      int64_t root = int64_t(sqrt(double(disc)));
      if (root * root != disc && exact)
        *exact = false;
      if (root * root == disc &&
          (!bound(-2 * a.a, root - a.b, strict) || !bound(2 * a.a, root + a.b, strict)))
        return false;
    }
    return true;
  };
  for (int64_t x : {0, t.numerator, t.denominator})
    if (!add({1, -2 * x, x * x}, true))
      return false;
  for (auto [q, sign] : p.spec) {
    auto x = row(q, t);
    if (sign >= 0 && !add(x, sign != 0))
      return false;
    if (sign <= 0 && !add({-x.a, -x.b, -x.c}, sign != 0))
      return false;
  }
  return true;
}
inline bool mirror_earlier(const Placement &p) {
  auto flip = [](int v) { return v == 3 ? 3 : 2 - v; };
  using Key = array<int, 5>;
  vector<Key> normal, reverse;
  for (auto [q, d] : p.spec) {
    normal.push_back({q.p, q.a, q.b, q.scale, d});
    int a = flip(q.a), b = flip(q.b);
    if (q.scale == 1 && a > b) {
      swap(a, b);
      d = -d;
    }
    reverse.push_back({flip(q.p), a, b, q.scale, d});
  }
  sort(normal.begin(), normal.end());
  sort(reverse.begin(), reverse.end());
  return reverse < normal;
}
inline bool plausible(const Placement &p, const vector<Input> &live) {
  if (p.spec.size() < 2)
    return true;
  for (auto x : live)
    if (!first_possible(p, x))
      return false;
  return true;
}
} // namespace gcd_search

namespace gcd_search {
// A necessary test while all live inputs still admit neighboring inputs.
// Give the algorithm an immediate win at rank drops and at every read
// that could reveal a non-persistent tie. Use all 36 elementary comparisons.
inline const vector<Question> &four_reads() {
  static const auto qs = questions(4);
  return qs;
}
inline bool persistent(Question u, Question v, Question w, bool two) {
  for (int i = 1; i <= 4; i++) {
    Input t{i, 5};
    auto a = row(u, t), b = row(v, t), c = row(w, t);
    if (two ? a.det(b, c) != 0
            : (a.minor(c) != 0 || a.a * c.c != a.c * c.a || a.b * c.c != a.c * c.b))
      return false;
  }
  return true;
}
struct Probe {
  optional<Question> first, second;
  uint64_t fixed = 0;
  explicit Probe(const Placement &p) {
    for (auto d : p.spec)
      if (!d.sign) {
        if (!first)
          first = d.q;
        else if (row(*first, {1, 3}).minor(row(d.q, {1, 3})) ||
                 row(*first, {2, 3}).minor(row(d.q, {2, 3}))) {
          second = d.q;
          break;
        }
      }
    if (first) {
      unsigned i = 0;
      for (auto q : four_reads()) {
        if (persistent(*first, second.value_or(*first), q, second.has_value()))
          fixed |= 1ULL << i;
        i++;
      }
    }
  }
  bool regular(Input t) const {
    return !second || (t.denominator <= 1000 && row(*first, t).minor(row(*second, t)) != 0);
  }
  uint64_t hits(Input t) const {
    if (t.denominator > 1000)
      return ~0ULL;
    Linear u{}, v{};
    if (first)
      u = row(*first, t);
    if (second) {
      v = row(*second, t);
      if (!u.minor(v)) {
        uint64_t may = 0;
        unsigned k = 0;
        for (auto q : four_reads()) {
          if (q.involves(3) || row(q, t).c == 0)
            may |= 1ULL << k;
          ++k;
        }
        return may;
      }
    }
    uint64_t possible = 0;
    unsigned i = 0;
    for (auto q : four_reads()) {
      auto r = row(q, t);
      bool hit = second  ? !u.det(v, r)
                 : first ? (!u.minor(r) && u.a * r.c == u.c * r.a && u.b * r.c == u.c * r.b)
                         : (!q.involves(3) && !r.c);
      if (hit)
        possible |= 1ULL << i;
      i++;
    }
    return possible & ~fixed;
  }
};
inline bool read_only_possible(const Placement &p, const vector<Input> &live, int r) {
  Probe probe(p);
  uint64_t common = ~0ULL;
  if (probe.second && r == 2 && live.size() <= 16 &&
      all_of(live.begin(), live.end(), [](Input t) { return t.denominator <= 1000; })) {
    // A regular rank-two drawing fixes the sign of every read. Allow
    // immediate success on a rank drop or a nonpersistent equality.
    for (auto q : four_reads()) {
      uint64_t sides[] = {~0ULL, ~0ULL};
      for (auto t : live) {
        auto u = row(*probe.first, t), v = row(*probe.second, t);
        auto minor = u.minor(v), det = u.det(v, row(q, t));
        if (!minor)
          continue;
        if (!det) {
          if (persistent(*probe.first, *probe.second, q, true)) {
            sides[0] &= probe.hits(t);
          }
          continue;
        }
        sides[(minor > 0) == (det > 0)] &= probe.hits(t);
      }
      if (sides[0] && sides[1])
        return true;
    }
    return false;
  }
  for (auto t : live) {
    auto h = probe.hits(t);
    if (!h)
      return false;
    common &= h;
  }
  return r > 1 || common;
}
} // namespace gcd_search
