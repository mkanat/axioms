#include "bisect-compiler.hpp"
#include "dyadic.hpp"
#include "median-cost.hpp"
#include "two.hpp"
#include <gmpxx.h>
#include <iostream>
#include <map>
using namespace gcd_search;
using namespace gcd_cost;
namespace {
// Replay the suffix independently of the scaled scalar drawing. These
// compilers end their comparisons on the isolating tie.
struct Handoff {
  using Column = array<mpz_class, 5>;
  const Placement *last = nullptr;
  Column a{}, b{};
  mpz_class divisor = 0;
  unsigned steps = 0;

  static void place(Column &x, const Placement &step) {
    auto [pivot, from, to, scale] = step.spec.at(0).q;
    if (pivot == step.role) {
      mpz_class mid = x.at(from) + x.at(to);
      for (auto &v : x)
        v *= 2;
      x.at(pivot) = mid;
    } else {
      x.at(to) = 2 * x.at(pivot) - x.at(from);
    }
  }

  void add(const Placement &step) {
    if (!divisor) {
      last = &step;
      return;
    }
    place(a, step);
    place(b, step);
    if (step.spec.at(0).q.p == step.role)
      divisor *= 2;
    ++steps;
  }

  void tie(Question test, const vector<int64_t> &marks) {
    if (!last || divisor || marks.size() != 5)
      throw logic_error("unexpected two-helper history");
    auto [x, y, z, k] = test;
    int sign = k * (marks[x] - marks[y]) == marks[x] - marks[z] ? -1 : 1;
    auto coefficient = [&](int role) -> mpz_class {
      Column col{};
      col.at(role) = 1;
      place(col, *last);
      return k * (col[x] - col[y]) + sign * (col[x] - col[z]);
    };
    int freeRole = 7 - last->role;
    auto slope = coefficient(1), offset = coefficient(2), freePart = coefficient(freeRole);
    if (!freePart || abs(freePart) > 6 || abs(slope) > 6 || abs(freePart + slope) > 6 ||
        slope * marks[1] + offset * marks[2] + freePart * marks[freeRole] != 0)
      throw logic_error("bad tie equation");
    divisor = abs(freePart);
    a[1] = b[2] = freePart;
    a[freeRole] = -slope;
    b[freeRole] = -offset;
    add(*last);
  }

  void check(int p, int q, int x, int y) const {
    mpz_class u = a.at(x) - a.at(y), v = b.at(x) - b.at(y);
    if (!steps || abs(u * p + v * q) != divisor || abs(u) > (mpz_class(6) << steps))
      throw logic_error("bad unit equation");
  }
};
} // namespace
void check(int n, Plan root, bool median, bool binary, int extra = -1, int cap = 0) {
  auto inputs = targets(n);
  map<pair<int, int>, Charge> prices;
  if (median)
    median_costs(n, inputs.size(), [&](Charge c, int p, int q) { prices[{p, q}] = c; }, extra);
  for (auto t : inputs) {
    auto plan = root;
    Charge cost;
    int p = t.numerator, q = t.denominator;
    constexpr int unitLength = 256;
    vector<int64_t> marks{0, p * unitLength, q * unitLength};
    optional<Handoff> suffix;
    if (n == 32 && !cap && q > 6)
      suffix.emplace();
    while (plan->kind != Node::Report) {
      if (plan->kind == Node::Place) {
        auto a = plan->move;
        auto r = a.spec.at(0).q;
        if (a.spec.size() != 2 || r.scale != 1 || a.spec[0].sign || a.spec[1].sign ||
            a.role < 3 || r.a == r.b || r.p == r.a || r.p == r.b ||
            a.spec[1].q != Question{r.a, r.p, r.b, 2})
          throw logic_error("expected two midpoint ties");
        int64_t x;
        if (r.b == a.role)
          x = 2 * marks.at(r.p) - marks.at(r.a);
        else if (r.p == a.role) {
          auto sum = marks.at(r.a) + marks.at(r.b);
          if (sum % 2)
            throw logic_error("lost a half-unit");
          x = sum / 2;
        } else
          throw logic_error("misplaced target");
        if (find(marks.begin(), marks.end(), x) != marks.end())
          throw logic_error("collision");
        if (a.role == (int)marks.size()) {
          ++cost.c;
          marks.push_back(x);
        } else
          marks.at(a.role) = x;
        if (suffix)
          suffix->add(plan->move);
        cost.f += 2;
        plan = plan->next[0];
      } else if (plan->kind == Node::Read) {
        if (plan->batch.size() != 1)
          throw logic_error("expected one read");
        auto r = plan->batch.at(0);
        auto gap = r.scale * abs(marks[r.p] - marks[r.a]) - abs(marks[r.p] - marks[r.b]);
        if (suffix && !gap)
          suffix->tie(r, marks);
        ++cost.r;
        plan = plan->next[1 + (gap > 0) - (gap < 0)];
      } else
        throw logic_error("premature handoff");
    }
    if (abs(marks[plan->a] - marks[plan->b]) != unitLength)
      throw logic_error("bad report");
    if (suffix)
      suffix->check(p, q, plan->a, plan->b);
    if (cost != (cap      ? Bisect{}.measure(p, q - p, cap)
                 : median ? prices.at({p, q})
                 : binary ? dyadic(p, q, n)
                          : mediant(p, q)))
      throw logic_error("bad price");
  }
}
int main() {
  for (int n = 2; n <= 128; n++) {
    check(n, Dyadic(n).build(), false, true);
    check(n, Dyadic(n).median(), true, false);
    Dyadic compiler(n);
    for (int extra = 0; extra <= 3; ++extra)
      check(n, compiler.guided(compiler.minimumReads() + extra), true, false, extra);
    for (int cap : {4, 5})
      check(n, bisect_plan(n, cap), false, false, -1, cap);
    if (n <= 32)
      check(n, Mediant(n).build(), false, false);
  }
  cout
      << "matched both bisections, dyadic, guided and median through 128, mediant through 32\n";
}
