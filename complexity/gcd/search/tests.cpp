#include "paired.hpp"
#include "policy.hpp"
#include "run.hpp"
#include "single.hpp"
#include "two.hpp"
#include <random>
using namespace gcd_search;
#define REQUIRE(test)                                                                          \
  do {                                                                                         \
    if (!(test))                                                                               \
      throw runtime_error(#test);                                                              \
  } while (false)

static void geometry_cases() {
  Control ctl;
  Geometry g(ctl);
  auto s = g.start(5);
  REQUIRE(s.live.size() == 9);
  REQUIRE(!g.result(s));
  auto m = g.answer(s, {1, 0, 2, 1}, 0);
  REQUIRE(m.live.size() == 1 && g.result(m));
  auto tie = Placement{3, {{{0, 3, 2, 2}, 0}}};
  auto radial = g.extend(s, tie);
  REQUIRE(radial);
  auto quarter = g.answer(*radial, {0, 1, 3, 2}, 0);
  REQUIRE(quarter.live.size() == 1 && g.result(quarter));
  // At the midpoint, the half-radius helper cannot be on top of X.
  // An off-axis witness has squared BX-distance 5/4.
  auto off = g.extend(m, tie);
  REQUIRE(off);
  auto squared = dist(off->points[2], off->points[3]);
  REQUIRE(g.observe(*off, squared * 4 - 5) == 0);
  // Radius doesn't specify direction. Reporting BY on a convenient
  // placement would be wrong on another permitted drawing.
  REQUIRE(!g.result(*g.extend(m, tie), pair{2, 3}));

  Placement midpoint{3, {{{3, 0, 2, 1}, 0}, {{0, 3, 2, 2}, 0}}};
  REQUIRE(!g.extend(s, midpoint)); // collision at an unfiltered input
  auto outside = g.start(3);
  outside.live = {Input{1, 3}};
  REQUIRE(!g.extend(outside, midpoint)); // same counterexample outside budget
  auto left = g.answer(s, {1, 0, 2, 1}, -1);
  Placement reflection{3, {{{1, 0, 3, 1}, 0}, {{0, 1, 3, 2}, 0}}};
  auto reflected = g.extend(left, reflection);
  REQUIRE(reflected && !g.extend(*reflected, reflection));
  auto placed = g.extend(left, midpoint);
  REQUIRE(placed);
  REQUIRE(!g.extend(*placed, midpoint)); // Change to the existing position
  REQUIRE(g.extend(*placed, {3, {{{0, 2, 3, 2}, 0}, {{2, 0, 3, 1}, 0}}}));
  REQUIRE(!g.extend(s, {3, {{{0, 1, 3, 1}, 1}, {{0, 1, 3, 2}, -1}}}));
  // Positive height is possible, but the ties fix every distance
  // to the three collinear survivors. Another direction is not Change.
  Placement above{3, {{{0, 2, 3, 1}, 0}, {{2, 0, 3, 1}, 0}}};
  auto triangle = g.extend(s, above);
  REQUIRE(triangle && !g.extend(*triangle, above));
  // Include an isolated irrational point in a projection. It must be
  // skipped while checking the common report for the rational midpoint.
  auto projection = s;
  auto t = s.points.at(1).at(0);
  projection.path = s.path && (t * 2 == 1 || t * t * 2 == 1);
  projection.live = m.live;
  REQUIRE(g.result(projection, pair{0, 1}));
  projection.path = projection.path || t * 3 == 2;
  REQUIRE(!g.result(projection, pair{0, 1}));
}
static void coverage() {
  for (int n : {2, 3, 4, 5, 6, 7, 8, 10}) {
    cout << "checking cutoff " << n << endl;
    Builder b;
    auto policy = b.build(n);
    auto plan = b.emit(*policy);
    Control ctl;
    auto verified = replay(ctl, n, plan, 4);
    REQUIRE(verified.same_maxima(policy->cost));
    REQUIRE(floor_work(n) <= verified.work());
    if (n <= 4)
      REQUIRE(floor_work(n) == verified.work());
    REQUIRE(verified.same_maxima(profile(plan)));
    Profile concrete;
    for (int sum = 2; sum <= n; ++sum)
      for (int a = 1; a < sum; a++) {
        int c = sum - a;
        auto r = execute(plan, 3 * a, 3 * c);
        REQUIRE(!r.resumed && r.measure == 3 * gcd(a, c));
        concrete.include(Profile(r.cost));
      }
    REQUIRE(verified.same_maxima(concrete));
    if (n == 5)
      REQUIRE(verified.work() == 7 && verified.c == 1);
  }
  Control control;
  auto six = sixths();
  auto verified = replay(control, 6, six, 4);
  REQUIRE(verified.work() == 8 && verified.r == 4 && verified.f == 3 && verified.c == 1);
  for (auto t : targets(12)) {
    auto run = execute(six, 5 * t.numerator, 5 * (t.denominator - t.numerator));
    REQUIRE(run.measure == 5 && run.resumed == (t.denominator > 6));
  }
  // Worst work and maximum creations have different witnesses.
  Builder builder;
  auto plan15 = builder.emit(*builder.build(15));
  auto worst = execute(plan15, 1, 14);
  auto most = execute(plan15, 4, 11);
  REQUIRE(worst.cost.work() == 38 && worst.cost.c == 3);
  REQUIRE(most.cost.work() == 18 && most.cost.c == 4);
  auto totals = profile(plan15);
  REQUIRE(totals.work() == 38 && totals.r + totals.f + totals.c == 39);
  // At 5 a miss on the quarter can Change the helper to probe a fifth.
  // A further miss must still allow handoff with that helper in place.
  auto pair_plan = builder.emit(*builder.build(5));
  auto fifth = execute(pair_plan, 1, 4);
  REQUIRE(!fifth.resumed && fifth.cost.f == 2 && fifth.cost.c == 1);
  auto sixth = execute(pair_plan, 1, 5);
  REQUIRE(sixth.resumed && sixth.measure == 1);
  // Test unbudgeted inputs, including a pre-existing helper that must be reused.
  auto obstruction = place({3, {{{1, 0, 3, 1}, 0}, {{0, 1, 3, 2}, 0}}}, resume());
  auto reuse = execute(obstruction, 1, 2);
  REQUIRE(reuse.resumed && reuse.measure == 1 && reuse.cost.c == 1);
  Builder b;
  auto plan = b.emit(*b.build(4));
  for (auto [a, c] : Cases{{1, 5}, {5, 1}, {2, 3}, {9, 6}, {5, 9}, {7, 15}, {15, 7}}) {
    auto r = execute(plan, a, c);
    REQUIRE(r.resumed && r.measure == gcd(a, c));
  }
  auto all = targets(4);
  REQUIRE(!can_cover(all, 4));
  REQUIRE(can_cover(targets(3), 2));
}
static void parallel_search() {
  for (int jobs : {1, 4}) {
    Control c;
    REQUIRE(!trial(3, 1, jobs, c));
    auto winner = trial(3, 2, jobs, c);
    REQUIRE(winner);
    c.stop = false;
    REQUIRE(replay(c, 3, winner, jobs).work() == 2);
  }
  Control cancel;
  cancel.deadline = Control::Clock::now();
  try {
    trial(4, 2, 2, cancel);
  } catch (const Interrupted &) {
    return;
  }
  throw logic_error("interruption treated as infeasibility");
}
static void screening_cases() {
  REQUIRE(!rank_two_covers_half());
  REQUIRE(floor_work(5) == 7);
  auto qs = questions(4);
  erase_if(qs, [](auto q) { return !q.involves(3); });
  for (auto q : qs) {
    Probe probe({3, {{q, 0}}});
    REQUIRE(!probe.hits({2, 5}) && !probe.hits({3, 5}));
  }
  // Compare the integer elimination with direct existential geometry,
  // including strict constraints, inconsistent ties and coincidences.
  Control ctl;
  Geometry g(ctl);
  std::mt19937 rand(1234567);
  for (int i = 0; i < 1600; i++) {
    int n = 2 + rand() % 15;
    Input sample{1 + int(rand() % (n - 1)), n};
    Placement m{3, {}};
    for (int j = 0; j <= i % 5; j++)
      m.spec.push_back({qs[rand() % qs.size()], int(rand() % 3) - 1});
    bool exact;
    bool test = first_possible(m, sample, &exact);
    auto s = *g.extend(g.instance(sample), {3, {}});
    for (auto d : m.spec)
      s = g.answer(s, d.q, d.sign);
    REQUIRE(exact && test == !s.live.empty());
  }
}
static void paired_candidates() {
  for (int n : {4, 5, 6}) {
    Control ctl;
    auto p = fewer_reads(n);
    auto verified = replay(ctl, n, p, 3);
    REQUIRE(verified.work() == (n == 6 ? 15 : 11));
    REQUIRE(verified.r == (n == 4 ? 2 : 3));
    REQUIRE(verified.f == (n == 6 ? 8 : 6));
    REQUIRE(verified.c == (n == 4 ? 3 : n == 5 ? 2 : 4));
    REQUIRE(verified.same_maxima(profile(p)));
    for (auto t : targets(9)) {
      auto run = execute(p, 7 * t.numerator, 7 * (t.denominator - t.numerator));
      REQUIRE(run.measure == 7 && run.resumed == (t.denominator > n));
    }
  }
}

static void two_helpers() {
  Control ctl;
  for (int n : {2, 3, 5, 7, 10}) {
    auto plan = Mediant(n).build();
    auto p = replay(ctl, n, plan, 2);
    REQUIRE(p.c == 2 && p.r == n - 1 && p.f <= 4 * n * (n + 1));
    REQUIRE(p.same_maxima(profile(plan)));
  }
  auto tree = Mediant(7).build();
  for (auto x : targets(8)) {
    auto run = execute(tree, 3 * x.numerator, 3 * (x.denominator - x.numerator));
    REQUIRE(run.measure == 3 && run.resumed == (x.denominator > 7));
  }
}
static void single_helper() {
  Control ctl;
  SingleBound five(ctl, 5);
  REQUIRE(!five.possible(7, 3));
  REQUIRE(five.possible(7, 4));
  SingleBound six(ctl, 6);
  REQUIRE(!six.possible(7, 7));
  REQUIRE(!six.possible(8, 3));
  REQUIRE(six.possible(8, 4));
  // A win in the relaxation need not be a real algorithm.
  REQUIRE(SingleBound(ctl, 4).possible(5, 2));
}

static void budgets() {
  for (auto cap : vector<Limits>{{0, 0, 0, 0}, {2, 1, 0, 0}, {1, 2, 2, 2}}) {
    Control ctl;
    REQUIRE(!trial(3, cap, 2, ctl));
  }
  Control ctl;
  auto p = trial(3, {2, 2, 0, 0}, 2, ctl);
  REQUIRE(p);
  ctl.stop = false;
  auto ok = replay(ctl, 3, p, 2);
  REQUIRE(ok.r == 2 && ok.c == 0 && ok.f == 0);
  Builder b;
  auto plan = b.emit(*b.build(5));
  auto stats = profile(plan);
  Limits limits{7, 4, 2, 1};
  REQUIRE(limits.accepts(stats));
  for (auto bad : vector<Limits>{{6, 4, 2, 1}, {7, 3, 2, 1}, {7, 4, 1, 1}, {7, 4, 2, 0}})
    REQUIRE(!bad.accepts(stats));
  stringstream stream;
  write_plan(stream, plan);
  auto loaded = parse_plan(stream);
  REQUIRE(stats.same_maxima(replay(ctl, 5, loaded, 2)));
  for (auto bad : {"R 1 1 1 2 1", "P 3 1 0 3 2 4 0 G 0 1", "G 0 3", "R 1 1 0 2 1 E E"}) {
    istringstream truncated(bad);
    bool failed = false;
    try {
      parse_plan(truncated);
    } catch (const invalid_argument &) {
      failed = true;
    }
    REQUIRE(failed);
  }
}
int main() {
  paired_candidates();
  two_helpers();
  single_helper();
  budgets();
  screening_cases();
  cout << "budget and screening tests passed" << endl;
  geometry_cases();
  cout << "geometry passed" << endl;
  parallel_search();
  cout << "parallel search passed" << endl;
  coverage();
  cout << "replay and fallback passed" << endl;
}
