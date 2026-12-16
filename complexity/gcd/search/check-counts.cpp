#include "dyadic.hpp"
#include "measurements.hpp"
#include "two.hpp"
#include <iostream>
using namespace gcd_search;
using namespace gcd_cost;
void check(int n, bool binary) {
  auto root = binary ? Dyadic(n).build() : Mediant(n).build();
  for (auto t : targets(n)) {
    auto plan = root;
    Charge cost;
    int p = t.numerator, q = t.denominator;
    vector<int> marks{0, p, q};
    while (plan->kind != Node::Report) {
      if (plan->kind == Node::Place) {
        auto a = plan->move;
        auto r = a.spec.at(0).q;
        if (a.spec.size() != 2 || r.scale != 1 || r.b != a.role || a.spec[0].sign ||
            a.spec[1].sign || a.spec[1].q != Question{r.a, r.p, a.role, 2} || a.role < 3 ||
            a.role == r.p || a.role == r.a || r.a == r.p)
          throw logic_error("expected a reflection");
        int x = 2 * marks[r.p] - marks[r.a];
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
    if (abs(marks[plan->a] - marks[plan->b]) != 1)
      throw logic_error("bad report");
    if (cost != (binary ? dyadic(p, q, n) : mediant(p, q)))
      throw logic_error("bad price");
  }
}
int main() {
  for (int n = 2; n <= 128; n++) {
    check(n, true);
    if (n <= 32)
      check(n, false);
  }
  cout << "matched through 128/32\n";
}
