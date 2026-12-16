#pragma once
#include "screening.hpp"
#include <gmpxx.h>
#include <z3++.h>
#include <z3_algebraic.h>

namespace gcd_search {
using z3::expr;
using Vec = vector<expr>;

inline expr sum_of(z3::context &c, const Vec &v) {
  if (v.empty())
    return c.real_val(0);
  z3::expr_vector es(c);
  for (const auto &x : v)
    es.push_back(x);
  return z3::sum(es);
}
inline expr dot(const Vec &a, const Vec &b) {
  Vec products;
  for (size_t i = 0; i < min(a.size(), b.size()); ++i)
    products.push_back(a[i] * b[i]);
  return sum_of(a[0].ctx(), products);
}
inline expr dist(const Vec &a, const Vec &b) {
  return (dot(a, a) - 2 * dot(a, b) + dot(b, b)).simplify();
}
inline expr signed_test(const expr &value, int sign) {
  return sign < 0 ? value < 0 : sign > 0 ? value > 0 : value == 0;
}
struct State {
  expr path;
  vector<Vec> points; // earlier vectors have implicit trailing zeroes
  int versions;
  vector<Input> live;
  bool whole = true;  // all inputs in a nonempty open interval are still possible (when live)
  bool smooth = true; // scored drawings extend locally through the strict observations
  optional<Placement> single = {}; // first helper and its subsequent answers
  optional<Probe> probe = {};      // equations of the current helper on a smooth history
  int stock() const { return int(points.size()); }
  expr gap(Question q) const {
    return (q.scale * q.scale * dist(points[q.p], points[q.a]) - dist(points[q.p], points[q.b]))
        .simplify();
  }
};

// A distance expression as an affine form in (y, v), v = squared norm
// including the component perpendicular to the history.
struct Form {
  Vec coeff; // constant, v, then the ambient coordinates of y
  Form subtract(const Form &b, int factor) const {
    Form f = *this;
    for (size_t i = 0; i < coeff.size(); i++)
      f.coeff[i] = (factor * coeff[i] - b.coeff[i]).simplify();
    return f;
  }
  expr eval(const Vec &y, expr v) const {
    Vec terms{coeff[0], coeff[1] * v};
    for (size_t i = 0; i < y.size(); i++)
      terms.push_back(coeff[i + 2] * y[i]);
    return sum_of(v.ctx(), terms);
  }
};

class Geometry {
  Control &ctl;
  z3::context ctx;
  expr t, zero, one;
  z3::tactic nlsat{ctx, "qfnra-nlsat"};
  Vec vars(string prefix, int n) {
    Vec v;
    for (int i = 0; i < n; i++)
      v.push_back(ctx.real_const((prefix + "_" + to_string(i)).c_str()));
    return v;
  }
  optional<expr> model(const expr &condition) {
    ctl.poll();
    ++ctl.queries;
    auto f = condition.simplify();
    if (f.is_false())
      return {};
    auto s = nlsat.mk_solver();
    if (ctl.deadline != Control::Clock::time_point::max()) {
      auto ms =
          chrono::duration_cast<chrono::milliseconds>(ctl.deadline - Control::Clock::now())
              .count();
      s.set("timeout", unsigned(clamp<long long>(ms, 1, 3600000)));
    }
    s.add(f);
    switch (s.check()) {
    case z3::sat:
      return s.get_model().eval(t, true);
    case z3::unsat:
      return {};
    default:
      throw Interrupted("Z3: " + s.reason_unknown());
    }
  }

  // Even if a root object is presented with a reducible polynomial, never
  // discard a rational root. Its denominator divides the leading coefficient.
  optional<expr> rational_value(const expr &x) {
    if (x.is_numeral())
      return x;
    if (!x.is_algebraic())
      throw Interrupted("unexpected non-numeric Z3 model");
    auto poly = x.algebraic_poly();
    auto parse = [](const expr &v) {
      string s;
      if (!v.is_numeral(s))
        throw Interrupted("expected exact numeral");
      return mpq_class(s);
    };
    mpz_class height = abs(parse(poly[poly.size() - 1]).get_num());
    if (height == 0)
      throw Interrupted("zero leading coefficient");
    // Bracket to width < 1/(2H^2). A rational root with denominator
    // <= H must be a continued-fraction convergent of the lower endpoint.
    mpq_class lo, hi;
    for (unsigned prec = 8;; prec *= 2) {
      ctl.poll();
      lo = parse(x.algebraic_lower(prec));
      hi = parse(x.algebraic_upper(prec));
      if (lo > 0 && (hi - lo) * 2 * height * height < 1)
        break;
      if (prec > 1000000)
        throw Interrupted("root isolation limit");
    }
    mpz_class a = lo.get_num(), b = lo.get_den(), p0 = 0, p1 = 1, q0 = 1, q1 = 0;
    while (b != 0) {
      mpz_class k = a / b, p = k * p1 + p0, q = k * q1 + q0;
      if (q > height)
        break;
      auto value = ctx.real_val((p.get_str() + "/" + q.get_str()).c_str());
      if (Z3_algebraic_eq(ctx, x, value))
        return value;
      mpz_class r = a % b;
      a = b;
      b = r;
      p0 = p1;
      p1 = p;
      q0 = q1;
      q1 = q;
    }
    return {};
  }

  // Projection onto the original input is semialgebraic. If it contains
  // an interval the rational scan eventually hits it. If it is finite,
  // blocking each exact irrational model eventually exhausts it.
  struct Scan {
    mpz_class p = 1, n = 2;
  };
  optional<expr> next_rational(expr f, Scan &scan) {
    for (;;) {
      auto x = model(f);
      if (!x)
        return {};
      auto a = ctx.real_val((scan.p.get_str() + "/" + scan.n.get_str()).c_str());
      if (++scan.p == scan.n) {
        ++scan.n;
        scan.p = 1;
      }
      if (model(f && t == a))
        return a;
      if (auto r = rational_value(*x))
        return r;
      f = f && (t != *x);
    }
  }

  // Section 10.19. Failure is existential, including all three
  // alternatives, so the arithmetic backend only sees QF_NRA.
  expr failed(const State &s, const Placement &p) {
    int d = s.versions + 1;
    auto base = [&](int a, int b) {
      Form r{Vec(d + 2, zero)};
      if (a != p.role && b != p.role) {
        r.coeff[0] = dist(s.points[a], s.points[b]);
      } else {
        auto &x = s.points[a == p.role ? b : a];
        r.coeff[0] = dot(x, x);
        r.coeff[1] = one;
        for (int i = 0; i < int(x.size()); ++i)
          r.coeff[i + 2] = -2 * x[i];
      }
      return r;
    };
    vector<Form> ties, strict, deltas;
    for (auto [q, sign] : p.spec) {
      auto a = base(q.p, q.a), b = base(q.p, q.b);
      auto f = a.subtract(b, q.scale * q.scale);
      if (sign < 0)
        for (auto &z : f.coeff)
          z = -z;
      (sign ? strict : ties).push_back(f);
    }
    for (int j = 0; j < s.stock(); j++)
      if (j != p.role) {
        auto f = base(j, p.role);
        strict.push_back(f);
        if (p.role < s.stock()) {
          f.coeff[0] = f.coeff[0] - dist(s.points[j], s.points[p.role]);
          deltas.push_back(f);
        }
      }
    // When all old points are on the original axis, two independent
    // ties fix the projection and squared norm. Clear the common
    // denominator by its square, preserving every sign. A possible
    // rank drop delegates to the general certificate below.
    if (d == 1 && ties.size() >= 2) {
      auto &a = ties[0].coeff;
      auto &b = ties[1].coeff;
      auto det = (a[1] * b[2] - b[1] * a[2]).simplify();
      if (!model(s.path && det == 0)) {
        auto v = (a[2] * b[0] - b[2] * a[0]).simplify();
        auto y = (b[1] * a[0] - a[1] * b[0]).simplify();
        auto scaled = [&](const Form &f) {
          auto &c = f.coeff;
          return ((c[0] * det + c[1] * v + c[2] * y) * det).simplify();
        };
        expr bad = v * det < y * y;
        for (auto &f : ties)
          bad = bad || scaled(f) != 0;
        for (auto &f : strict)
          bad = bad || scaled(f) <= 0;
        expr unchanged = ctx.bool_val(!deltas.empty());
        for (auto &f : deltas)
          unchanged = unchanged && scaled(f) == 0;
        return bad || unchanged;
      }
    }
    auto lambda = vars("lambda", ties.size()), mu = vars("mu", strict.size());
    expr weights = ctx.bool_val(true), used = ctx.bool_val(false);
    for (auto &b : mu) {
      weights = weights && b >= 0;
      used = used || b > 0;
    }
    auto combine = [&](int j, const Vec &l, const Vec &m) {
      Vec terms;
      for (size_t i = 0; i < l.size(); ++i)
        terms.push_back(l[i] * ties[i].coeff[j]);
      for (size_t i = 0; i < m.size(); ++i)
        terms.push_back(m[i] * strict[i].coeff[j]);
      return sum_of(ctx, terms);
    };
    // All combinations share coefficients. Read u from the linear part.
    expr c = combine(0, lambda, mu), v = combine(1, lambda, mu);
    Vec u;
    expr constant = v == 0;
    for (int j = 2; j < d + 2; j++) {
      auto a = combine(j, lambda, mu);
      constant = constant && a == 0;
      u.push_back(a / 2);
    }
    auto square = dot(u, u);
    auto e = -c - square;
    expr bad = ctx.bool_val(false);
    for (auto &f : ties)
      bad = bad || f.eval(u, square) != 0;
    for (auto &f : strict)
      bad = bad || f.eval(u, square) <= 0;
    expr fixed = ctx.bool_val(!deltas.empty());
    expr forced = fixed;
    for (size_t i = 0; i < deltas.size(); ++i) {
      fixed = fixed && deltas[i].eval(u, square) == 0;
      auto z = vars("coeff" + to_string(i), ties.size());
      for (int j = 0; j < d + 2; j++)
        forced = forced && combine(j, z, {}) == deltas[i].coeff[j];
    }
    expr inconsistent = constant && (c < 0 || (c == 0 && used));
    expr tangent = v == -1 && (e > 0 || (e == 0 && (bad || fixed)));
    return (weights && (inconsistent || tangent)) || forced;
  }

public:
  explicit Geometry(Control &control)
      : ctl(control), t(ctx.real_const("t")), zero(ctx.real_val(0)), one(ctx.real_val(1)) {}
  State start(int n) { return {t > 0 && t < 1, {{zero}, {t}, {one}}, 0, targets(n)}; }
  State instance(Input x) {
    return {t == ctx.real_val(x.numerator, x.denominator), {{zero}, {t}, {one}}, 0, {x}, false};
  }
  int observe(State &s, const expr &gap) {
    for (int sign : {0, -1, 1}) {
      auto test = s.path && signed_test(gap, sign);
      if (model(test)) {
        s.path = test.simplify();
        return sign;
      }
    }
    throw logic_error("no outcome");
  }
  bool correct_pair(const State &s, int i, int j, int total, int unit) {
    auto required = ctx.real_val(unit, total);
    return !model(s.path && dist(s.points.at(i), s.points.at(j)) != required * required);
  }
  State answer(const State &s, Question q, int sign, bool fast = false) {
    State r = s;
    bool original = max({q.p, q.a, q.b}) < 3;
    r.smooth = fast && s.smooth && sign != 0;
    r.whole = r.smooth || (s.whole && original && sign != 0);
    if (fast && r.single && !original)
      r.single->spec.push_back({q, sign});
    r.path = (s.path && signed_test(s.gap(q), sign)).simplify();
    erase_if(r.live, [&](Input x) {
      if (original) {
        int64_t d[] = {0, x.numerator, x.denominator};
        auto v = q.scale * abs(d[q.p] - d[q.a]) - abs(d[q.p] - d[q.b]);
        return (v > 0) - (v < 0) != sign;
      }
      if (fast && r.single) {
        bool exact;
        bool possible = first_possible(*r.single, x, &exact);
        if (!possible || exact)
          return !possible;
      }
      return !model(r.path && t == ctx.real_val(x.numerator, x.denominator));
    });
    return r;
  }
  optional<State> extend(const State &s, const Placement &p) {
    if (p.role < 3 || p.role > s.stock() || (p.role < s.stock() && p.spec.empty()))
      throw logic_error("invalid placement target");
    // The two ties force a unique midpoint or reflection, even in
    // higher dimensions. Substitute it before asking the nonlinear solver.
    if (p.spec.size() == 2 && !p.spec[0].sign && !p.spec[1].sign) {
      auto q = p.spec[0].q;
      bool reflection = q.b == p.role && q.a != p.role && q.p != p.role && q.scale == 1 &&
                        p.spec[1].q == Question{q.a, q.p, p.role, 2};
      bool midpoint = q.p == p.role && q.a != p.role && q.b != p.role && q.scale == 1 &&
                      p.spec[1].q == Question{q.a, p.role, q.b, 2};
      if (reflection || midpoint) {
        const auto &m = s.points[midpoint ? q.b : q.p];
        const auto &a = s.points[q.a];
        Vec y;
        for (int i = 0; i <= s.versions; ++i) {
          auto u = i < int(m.size()) ? m[i] : zero;
          auto v = i < int(a.size()) ? a[i] : zero;
          y.push_back((midpoint ? (u + v) / 2 : 2 * u - v).simplify());
        }
        auto collision = ctx.bool_val(false);
        // A Change must also alter at least one distance to a survivor.
        auto unchanged = ctx.bool_val(p.role < s.stock());
        for (int j = 0; j < s.stock(); ++j) {
          if (j == p.role)
            continue;
          auto sq = dist(y, s.points[j]);
          collision = collision || sq == 0;
          if (p.role < s.stock())
            unchanged = unchanged && sq == dist(s.points[p.role], s.points[j]);
        }
        Scan scan;
        if (next_rational(s.path && (collision || unchanged), scan))
          return {};
        auto r = s;
        if (p.role == s.stock())
          r.points.push_back(y);
        else
          r.points[p.role] = y;
        return r;
      }
    }
    // A lone equal-distance or ratio tie always has infinitely many
    // solutions (a sphere of positive radius or a bisector hyperplane).
    if (!p.spec.empty() && !(p.spec.size() == 1 && p.spec[0].sign == 0)) {
      Scan scan;
      if (next_rational(s.path && failed(s, p), scan))
        return {};
    }
    auto r = s;
    ++r.versions;
    auto y = vars("Y" + to_string(r.versions), r.versions + 1);
    // At most one new direction per placement, with padding by zeros.
    if (p.role == r.stock())
      r.points.push_back(y);
    else
      r.points[p.role] = y;
    expr changed = ctx.bool_val(p.role == s.stock());
    for (int j = 0; j < s.stock(); ++j)
      if (j != p.role) {
        auto sq = dist(y, s.points[j]);
        r.path = r.path && sq > 0;
        if (p.role < s.stock())
          changed = changed || sq != dist(s.points[p.role], s.points[j]);
      }
    r.path = r.path && changed;
    for (auto &a : p.spec)
      r.path = r.path && signed_test(r.gap(a.q), a.sign);
    r.path = r.path.simplify();
    return r;
  }

  optional<pair<int, int>> result(const State &s, optional<pair<int, int>> wanted = {}) {
    if (s.live.empty())
      throw logic_error("no budgeted case");
    vector<pair<int, int>> pairs;
    for (int i = 0; i < s.stock(); i++)
      for (int j = i + 1; j < s.stock(); j++)
        pairs.emplace_back(i, j);
    if (wanted)
      pairs = {*wanted};
    auto rest = s.path;
    Scan scan;
    while (!pairs.empty()) {
      auto x = next_rational(rest, scan);
      if (!x)
        return pairs.front();
      auto n = x->denominator();
      erase_if(pairs, [&](auto ij) {
        auto [i, j] = ij;
        auto wrong = dist(s.points[i], s.points[j]) * n * n != 1;
        return model(s.path && t == *x && wrong).has_value();
      });
      rest = rest && t != *x;
    }
    return {};
  }
};
} // namespace gcd_search
