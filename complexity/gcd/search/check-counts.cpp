#include "bisect-compiler.hpp"
#include "dyadic.hpp"
#include "median-cost.hpp"
#include "two.hpp"
#include <iostream>
#include <map>
using namespace gcd_search;
using namespace gcd_cost;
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
        cost.f += 2;
        plan = plan->next[0];
      } else if (plan->kind == Node::Read) {
        if (plan->batch.size() != 1)
          throw logic_error("expected one read");
        auto r = plan->batch.at(0);
        auto gap = r.scale * abs(marks[r.p] - marks[r.a]) - abs(marks[r.p] - marks[r.b]);
        ++cost.r;
        plan = plan->next[1 + (gap > 0) - (gap < 0)];
      } else
        throw logic_error("premature handoff");
    }
    if (abs(marks[plan->a] - marks[plan->b]) != unitLength)
      throw logic_error("bad report");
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
