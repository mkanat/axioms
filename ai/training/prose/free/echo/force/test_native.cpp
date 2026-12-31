// Manufactured displacements. No corpus or reference labels are read.
#include "counts.hpp"
#include "vary/choose.hpp"
#include <iostream>
namespace {
using namespace vary;

constexpr Reply g = {1, 2, 3, 4, 5, 6};
constexpr Part returned = {4, 5, 6};
constexpr Part a = {21, 22, 23};
constexpr Part b = {31, 32, 33};

Trial trial(Id h = 3) {
  Trial t{};
  t.h = h;
  t.g = g;
  t.ordinary.fill(h == 3 ? b : Part{31, 0, 0});
  return t;
}
Evidence exact(Id d) {
  Id bit = 1u << d;
  return {3, 1, bit, bit, bit, 1, 0, 1, 1, 0};
}

void collisions() {
  auto t = trial();
  t.ordinary[0] = {};
  std::array<Site, 4> choices{{{6, 1, g, {}},
                               {7, 1, {1, 2, 3, 9, 8, 7}, exact(7)},
                               {8, 0, {1, 2, 3, 9, 8, 7}, exact(8)},
                               {9, 1, g, exact(9)}}};
  force::decide(t, choices);
  require(t.distinct == 2 && t.sites == 4 && t.head &&
              t.proposal[Copy].distance == 6 && !t.proposal[Exact].distance,
          "Nearest site must stay fixed");
  require(t.proposal[First].distance == 7 && t.proposal[Last].distance == 9 &&
              t.proposal[Majority].distance == 7,
          "Wrong winning displacement");
  require((t.proposal[First].accepted & 3u) == 2, "First End protection");
  t = trial();
  force::decide(t, std::array{choices[1], choices[3]});
  require(!t.proposal[Majority].distance, "No majority at a tie");
  require(t.proposal[Elsewhere].distance == 7 && !t.proposal[Varied].distance,
          "Unseen interval can have a single alternative");
  t = trial();
  t.ordinary[0] = {};
  choices[0].t = exact(6);
  choices[0].t.intact = 1;
  choices[0].t.check(6);
  force::decide(t, choices);
  require(!(t.proposal[Exact].accepted & 1) &&
              (t.proposal[Free].accepted & 1) &&
              t.proposal[Shift].words == Part{3, 4, 5},
          "Re-open End or shift one position");
  auto near = exact(31);
  near.exact = 0;
  near.check(30);
  Site s{30, 1, g, near};
  require(s.matches(Near, 3) && !s.matches(Any, 3), "31 only a neighbor");
  s.t.three = 1;
  s.t.five = 0;
  require(s.matches(Visible, 3) && !s.matches(Visible, 5), "Prefix width");
}

using Gap = std::array<Id, 5>;
constexpr Gap given{10, 11, 12, 13, 14};
constexpr Gap left{95, 11, 12, 80, 81};
constexpr Gap right{10, 12, 13, 14, 11};

Placement row(Id pos, Id page, Gap gap, Part words) {
  Placement x{pos, 11, 0, page, g, words, {}};
  std::ranges::copy(gap, x.gap.begin());
  return x;
}

void align() {
  std::vector<Placement> rows;
  for (Id i = 0; i < 10; ++i)
    rows.push_back(row(100 + i, i < 9 ? 1 : 2, left, a));
  for (Id i = 0; i < 3; ++i)
    rows.push_back(row(200 + i, 3 + i, right, b));
  std::vector<const Placement *> sites;
  for (auto &x : rows)
    sites.push_back(&x);
  Fixed fixed(3, 11, sites);
  auto t = trial();
  t.proposal[Visible].distance = 11;
  t.proposal[Copy] = {11, returned, 255};
  auto x = vary::decide(t, fixed, given);
  for (Id method : {Same, OtherGap, AllShifts, Bag, Edges, Rotated}) {
    auto m = x.choice[method];
    require(m.active(Two) && m.pages.words == b,
            "Expected the competing ending");
  }
  require(x.choice[Same].sites.words == a && x.choice[Same].sites.votes == 10 &&
              x.choice[Same].pages.votes == 3 &&
              x.choice[Same].pages.second == 2,
          "Repeated article gets only one vote for each reply");
  require(x.choice[Aligned].pages.words == a &&
              x.choice[Aligned].pages.votes == 2 && x.choice[Aligned].best == 2,
          "Positional support");
  require(x.changed[Two] == 6 && x.active_alternative[Two] == 6,
          "Removing either internal anchor restores the other reply");
  auto y = vary::decide(t, fixed, right);
  require(y.choice[LiteralGap].pages.words == b &&
              y.choice[LiteralGap].placements == 3 &&
              y.choice[OtherGap].pages.words == a &&
              !y.choice[Aligned].active(Two),
          "Exact wording and different wording");
  auto q = trial();
  q.proposal[Visible].distance = 11;
  q.proposal[Copy] = t.proposal[Copy];
  q.ordinary[0] = {};
  auto protected_end = vary::decide(q, fixed, given);
  auto &m = protected_end.choice[Aligned];
  require(!m.active(Two) && m.active(Open) && m.active(Two, 1),
          "Protect only the immediate ordinary End of this writer");
}

void endings() {
  auto first = row(20, 0, left, {4, 5, 0});
  auto second = row(30, 1, right, returned);
  auto missed = row(40, 2, right, {4, 0, 0});
  auto t = trial(5);
  t.proposal[Copy] = {11, {6, 0, 0}, 255};
  t.proposal[Visible] = t.proposal[Exact] = t.proposal[Copy];
  Fixed fixed(5, 11, {&first, &second, &missed});
  auto x = vary::decide(t, fixed, given);
  auto &m = x.choice[Same];
  require(m.placements == 2 && m.active(Single) && !m.active(Unique) &&
              m.pages.p == 20 && !m.pages.words[0],
          "Winner by earliest training origin including End");
  require(x.parent_used == 3 && x.parent[1][0] == 6,
          "Record prior eligibility on both ballots");
  auto second_gap = row(50, 3, given, returned);
  t.proposal[Varied] = t.proposal[Intact] = t.proposal[Copy];
  Fixed both(5, 11, {&first, &second, &missed, &second_gap});
  auto y = vary::decide(t, both, given);
  require(y.choice[Same].active(Two) && y.choice[Same].pages.words[0] == 6,
          "Two different full repeated intervals");
  auto zero = row(50, 2, left, {});
  t.proposal[Exact] = {};
  t.proposal[Visible] = {};
  t.proposal[Varied] = t.proposal[Intact] = {};
  Fixed short_row(5, 11, {&zero, &first});
  auto z = vary::decide(t, short_row, given);
  require(z.choice[Same].placements == 1 && z.choice[Same].pages.p == 20,
          "Insufficient room for six can still witness an ending");
}

void basic() {
  constexpr Gap multiplicity{1, 1, 2, 3, 2};
  require(bag(multiplicity, Gap{1, 1, 1, 1, 3}) == 3,
          "Repeated Masses counted more than once");
  auto bad = exact(7);
  bad.five = 0;
  bool rejected = false;
  try {
    bad.check(7);
  } catch (const std::runtime_error &) {
    rejected = true;
  }
  require(rejected, "Impossible cache was accepted");
  std::array<Id, 3> words{1, 2, 3};
  Row r{0, 1, words, false, true, true};
  Counts counts;
  counts.add(r, {true, true, true, true, false, true, true});
  counts.add(r, {true, true, true, false, true, true, false});
  ++r.page;
  counts.add(r, {true, true, true, false, true, true, false});
  counts.close();
  require(counts.pages == 2 && counts.changed_pages == 2 && counts.down == 1 &&
              !counts.up && counts.first_gain == 1 && counts.first_loss == 1,
          "Article directions");
}
} // namespace
int main() try {
  collisions();
  align();
  endings();
  basic();
  std::cout << "ok\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
