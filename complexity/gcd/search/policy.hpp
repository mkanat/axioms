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
struct Policy {
  enum Op { Fallback, Return, Split, Subtract, Radius } op;
  int choice = 0, work = 0, rounds = 0;
  vector<const Policy *> children;
  explicit Policy(Op kind, int index = 0) : op(kind), choice(index) {}
  void add(const Policy *child, int price, int depth) {
    children.push_back(child);
    work = max(work, price + child->work);
    rounds = max(rounds, depth + child->rounds);
  }
};
struct Builder {
  map<pair<Cases, int>, Policy> memo;
  Policy fallback{Policy::Fallback}, lhs{Policy::Return, 0}, rhs{Policy::Return, 2};
  static int compare(Arms x, int cut) {
    int64_t a = x.first, b = x.second;
    auto diff = cut == 0 ? 2 * a - b : cut == 1 ? a - b : a - 2 * b;
    return (diff > 0) - (diff < 0);
  }
  const Policy *best(const Cases &live, int side = 0) {
    if (live.empty())
      return &fallback;
    auto key = make_pair(live, side);
    auto it = memo.find(key);
    if (it != memo.end())
      return &it->second;
    optional<Policy> winner;
    auto consider = [&](Policy p) {
      if (!winner || tie(p.work, p.rounds) < tie(winner->work, winner->rounds))
        winner = std::move(p);
    };
    if (live.size() == 1) {
      auto [a, b] = live.front();
      // A single half-radius placement followed by one half-distance
      // question isolates each of 1/4, 3/4, 1/5, 4/5.
      if (min(a, b) == 1 && (max(a, b) == 3 || max(a, b) == 4)) {
        Policy p(Policy::Radius, (a > b) + 2 * (max(a, b) == 4));
        p.work = 3;
        p.rounds = 2;
        consider(p);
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
      step.add(best(reduced), 3, 1);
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
          split.add(&fallback, k, 1);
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
          split.add(report_at == 2 ? &rhs : &lhs, k, 1);
        else if (groups[i].size() == live.size() && side == next)
          useful = false;
        else
          split.add(best(groups[i], next), k, 1);
      }
      if (useful)
        consider(split);
    }
    if (!winner)
      throw logic_error("no constructive continuation");
    return &memo.emplace(std::move(key), std::move(*winner)).first->second;
  }

  Plan emit(const Policy &p, int a = 0, int x = 1, int b = 2, int next = 3) const {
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
        kids.push_back(emit(*p.children[j], a, x, b, next));
      }
      return read_batch(qs, kids);
    }
    case Policy::Subtract: {
      bool left = p.choice < 0;
      int end = left ? a : b;
      Placement step{next, {{{x, end, next, 1}, 0}, {{end, x, next, 2}, 0}}};
      auto child = left ? emit(*p.children[0], x, next, b, next + 1)
                        : emit(*p.children[0], a, next, x, next + 1);
      return place(step, child);
    }
    case Policy::Radius: {
      bool right = p.choice & 1, fifth = p.choice & 2;
      int end = right ? b : a;
      int subject = fifth ? x : end, short_end = fifth ? end : x, far = right ? a : b;
      Placement radius{next, {{{subject, next, far, 2}, 0}}};
      auto answer = report(min(x, end), max(x, end));
      return place(radius,
                   read_batch({{subject, short_end, next, 2}}, {resume(), answer, resume()}));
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
} // namespace gcd_search
