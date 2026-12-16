#pragma once
#include "search.hpp"
#include <map>
#include <tuple>

namespace gcd_search {
// A separate, constructive upper-bound search. Use the current triple as
// a local frame. Cuts use no data-dependent role choices. Subtraction is
// allowed only after a read proves which arm is short in *every* drawing.
using Arms = pair<int, int>;
using Cases = vector<Arms>;
enum class Objective { Work, Reads, Decisions, Creations };
inline int score(Objective objective, const Profile &cost) {
  switch (objective) {
  case Objective::Reads:
    return cost.r;
  case Objective::Decisions:
    return cost.f;
  case Objective::Creations:
    return cost.c;
  case Objective::Work:
    return cost.work();
  }
  throw logic_error("unknown objective");
}
struct Policy {
  enum Op { Fallback, Return, Split, Subtract, Radius, RadiusPair } op;
  int choice = 0;
  Profile cost;
  vector<const Policy *> children;
  explicit Policy(Op kind, int index = 0) : op(kind), choice(index) {}
  void add(const Policy *child, Stats step) {
    children.push_back(child);
    if (child->op == Fallback)
      return;
    auto branch = child->cost;
    branch.r += step.r;
    branch.f += step.f;
    branch.c += step.c;
    branch.rounds += step.rounds;
    branch.witness.r += step.r;
    branch.witness.f += step.f;
    branch.witness.c += step.c;
    branch.witness.rounds += step.rounds;
    cost.include(branch);
  }
};
// Only the three active roles are needed for the next instruction. All
// retired helpers are outside the shrinking interval, so use one for a
// Change before creating another. A radius probe ends this construction.
struct Frame {
  int a = 0, x = 1, b = 2, stock = 3;
  auto operator<=>(const Frame &) const = default;
  int spare() const {
    int i = 3;
    while (i == a || i == x || i == b)
      ++i;
    return i;
  }
  int creation() const { return spare() == stock; }
  Frame subtract(int side) const {
    int y = spare(), count = stock + creation();
    return side < 0 ? Frame{x, y, b, count} : Frame{a, y, x, count};
  }
};
struct Builder {
  const Objective objective;
  explicit Builder(Objective metric = Objective::Work) : objective(metric) {}
  auto rank(const Policy &p) const {
    return tuple{score(objective, p.cost), p.cost.work(), p.cost.rounds};
  }
  map<tuple<Cases, int, Frame>, Policy> memo;
  Policy fallback{Policy::Fallback}, lhs{Policy::Return, 0}, rhs{Policy::Return, 2};
  static int compare(Arms x, int cut) {
    int64_t a = x.first, b = x.second;
    auto diff = cut == 0 ? 2 * a - b : cut == 1 ? a - b : a - 2 * b;
    return (diff > 0) - (diff < 0);
  }
  const Policy *best(const Cases &live, int side = 0, Frame frame = {}) {
    if (live.empty())
      return &fallback;
    auto key = make_tuple(live, side, frame);
    auto it = memo.find(key);
    if (it != memo.end())
      return &it->second;
    optional<Policy> winner;
    auto consider = [&](Policy p) {
      if (!winner || rank(p) < rank(*winner))
        winner = std::move(p);
    };
    if (live.size() == 1) {
      auto [a, b] = live.front();
      // A single half-radius placement followed by one half-distance
      // question isolates each of 1/4, 3/4, 1/5, 4/5.
      if (min(a, b) == 1 && (max(a, b) == 3 || max(a, b) == 4)) {
        Policy p(Policy::Radius, (a > b) + 2 * (max(a, b) == 4));
        p.cost = Profile({1, 1, frame.creation(), 2});
        consider(p);
      }
    }
    if (live.size() == 2) {
      // Test a quarter first. On a strict miss on the short side, Change
      // the same helper to test a fifth. No reflection follows either probe.
      for (int right : {0, 1}) {
        auto quarter = right ? Arms{3, 1} : Arms{1, 3};
        auto fifth = right ? Arms{4, 1} : Arms{1, 4};
        if ((live[0] == quarter && live[1] == fifth) ||
            (live[1] == quarter && live[0] == fifth)) {
          Policy p(Policy::RadiusPair, right);
          p.cost = Profile({2, 2, frame.creation(), 4});
          consider(p);
        }
      }
    }
    if (side != 0) {
      Cases reduced;
      for (auto [a, b] : live) {
        if (side < 0 ? a >= b : b >= a)
          throw logic_error("side invariant");
        reduced.emplace_back(side < 0 ? a : a - b, side < 0 ? b - a : b);
      }
      Policy step(Policy::Subtract, side);
      step.add(best(reduced, 0, frame.subtract(side)), {0, 2, frame.creation(), 1});
      consider(step);
    }
    for (int mask = 1; mask < 8; ++mask) {
      int fan = 1, k = 0;
      for (int cut = 0; cut < 3; ++cut)
        if (mask & (1 << cut)) {
          fan *= 3;
          ++k;
        }
      vector<Cases> groups(fan);
      for (auto x : live) {
        int id = 0;
        for (int cut = 0; cut < 3; ++cut)
          if (mask & (1 << cut))
            id = id * 3 + 1 + compare(x, cut);
        groups[id].push_back(x);
      }
      Policy split(Policy::Split, mask);
      bool useful = true;
      for (int i = 0; i < fan && useful; ++i) {
        if (groups[i].empty()) {
          split.add(&fallback, {k, 0, 0, 1});
          continue;
        }
        int next = side, report_at = -1, j = i;
        for (int cut = 2; cut >= 0; --cut)
          if (mask & (1 << cut)) {
            int sign = j % 3 - 1;
            j /= 3;
            if (!sign)
              report_at = cut;
            if (cut == 1 || (cut == 0 && sign < 0) || (cut == 2 && sign > 0))
              next = sign;
          }
        if (report_at >= 0)
          split.add(report_at == 2 ? &rhs : &lhs, {k, 0, 0, 1});
        else if (groups[i].size() == live.size() && side == next)
          useful = false;
        else
          split.add(best(groups[i], next, frame), {k, 0, 0, 1});
      }
      if (useful)
        consider(split);
    }
    if (!winner)
      throw logic_error("no constructive continuation");
    return &memo.emplace(std::move(key), std::move(*winner)).first->second;
  }

  Plan emit(const Policy &p, Frame frame = {}) const {
    int a = frame.a, x = frame.x, b = frame.b, next = frame.spare();
    switch (p.op) {
    case Policy::Fallback:
      return resume();
    case Policy::Return:
      return p.choice == 0 ? report(min(a, x), max(a, x)) : report(min(x, b), max(x, b));
    case Policy::Split: {
      vector<Question> qs;
      if (p.choice & 1)
        qs.push_back({x, a, b, 2});
      if (p.choice & 2)
        qs.push_back({x, a, b, 1});
      // 2*XB ? XA reverses the sign of the right-third comparison.
      if (p.choice & 4)
        qs.push_back({x, b, a, 2});
      vector<Plan> kids;
      for (int i = 0; i < int(p.children.size()); ++i) {
        int j = (p.choice & 4) ? i - i % 3 + 2 - i % 3 : i;
        kids.push_back(emit(*p.children[j], frame));
      }
      return read_batch(qs, kids);
    }
    case Policy::Subtract: {
      bool left = p.choice < 0;
      int end = left ? a : b;
      Placement step{next, {{{x, end, next, 1}, 0}, {{end, x, next, 2}, 0}}};
      auto child = emit(*p.children[0], frame.subtract(p.choice));
      return place(step, child);
    }
    case Policy::RadiusPair:
    case Policy::Radius: {
      bool right = p.choice & 1, fifth = p.choice & 2;
      int end = right ? b : a;
      int subject = fifth ? x : end, short_end = fifth ? end : x, far = right ? a : b;
      Placement radius{next, {{{subject, next, far, 2}, 0}}};
      auto answer = report(min(x, end), max(x, end));
      Plan below = resume();
      if (p.op == Policy::RadiusPair)
        below = emit(Policy{Policy::Radius, p.choice + 2}, frame);
      return place(radius,
                   read_batch({{subject, short_end, next, 2}}, {below, answer, resume()}));
    }
    }
    throw logic_error("unknown policy");
  }
  const Policy *build(int n) {
    Cases live;
    for (auto x : targets(n))
      live.emplace_back(x.numerator, x.denominator - x.numerator);
    return best(live);
  }
};
// A separate candidate for the full search. On the shorter side reflect
// the endpoint across X. Y is at twice the short length. In addition to
// the usual cuts we can now test a sixth directly, and reuse Y for a fifth.
// Retain the original constructor separately so its sweeps stay comparable.
inline Plan sixths() {
  auto side = [](int a, int b) {
    constexpr int x = 1, y = 3;
    auto arm = report(min(a, x), max(a, x));
    auto other = report(b, y);
    auto fifth =
        place({y, {{{x, y, b, 2}, 0}}}, read_batch({{x, a, y, 2}}, {resume(), arm, resume()}));
    auto small = read_batch({{y, a, b, 2}}, {resume(), arm, fifth});
    auto large =
        read_batch({{y, x, b, 1}, {y, b, x, 2}}, {resume(), resume(), resume(), resume(),
                                                  resume(), arm, resume(), other, resume()});
    return place({y, {{{x, a, y, 1}, 0}, {{a, x, y, 2}, 0}}},
                 read_batch({{y, x, b, 2}}, {small, arm, large}));
  };
  return read_batch({{1, 0, 2, 1}}, {side(0, 2), report(0, 1), side(2, 0)});
}
} // namespace gcd_search
