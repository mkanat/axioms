#pragma once
#include "geometry.hpp"
#include <mutex>
#include <omp.h>

namespace gcd_search {
// Necessary test through four units. Defer charging any far-away
// free helpers until the first imposed decision. See the proof in README.
inline bool can_cover(const vector<Input> &live, int w) {
  if (live.empty())
    return true;
  if (w <= 0)
    return false;
  // Optimistically allow the maximum number of isolated positions
  // after a first imposed decision and no previous informative read.
  if (w > 4 || (w == 4 && live.size() <= 4) || (w == 3 && live.size() == 1))
    return true;
  for (int cut = 0; cut < 3; ++cut) {
    vector<Input> left, right;
    for (auto x : live) {
      int64_t a = x.numerator, b = x.denominator - a;
      auto diff = cut == 0 ? 2 * a - b : cut == 1 ? a - b : a - 2 * b;
      if (diff < 0)
        left.push_back(x);
      if (diff > 0)
        right.push_back(x);
    }
    if (can_cover(left, w - 1) && can_cover(right, w - 1))
      return true;
  }
  return false;
}
inline int floor_work(int n) {
  auto live = targets(n);
  int w = 1;
  while (!can_cover(live, w))
    ++w;
  return w;
}
inline vector<Question> cuts() {
  return {{1, 0, 2, 2}, {1, 0, 2, 1}, {1, 2, 0, 2}};
}
inline vector<Question> reads(int stock) {
  auto result = cuts();
  for (auto q : questions(stock))
    if (max({q.p, q.a, q.b}) >= 3)
      result.push_back(q);
  return result;
}

struct Stats {
  int r = 0, f = 0, c = 0, rounds = 0;
  int work() const { return r + f + c; }
};

// Keep a real path attaining maximum work separate from the four maxima.
// Different inputs (or different placements) can attain each maximum.
struct Profile {
  Stats witness;
  int r = 0, f = 0, c = 0, rounds = 0;
  int work() const { return witness.work(); }
  Profile() = default;
  explicit Profile(Stats path)
      : witness(path), r(path.r), f(path.f), c(path.c), rounds(path.rounds) {}
  void include(const Profile &other) {
    if (other.work() > work())
      witness = other.witness;
    r = max(r, other.r);
    f = max(f, other.f);
    c = max(c, other.c);
    rounds = max(rounds, other.rounds);
  }
  bool same_maxima(const Profile &other) const {
    return work() == other.work() && r == other.r && f == other.f && c == other.c &&
           rounds == other.rounds;
  }
};

// Count the direct-report paths of a trimmed plan. Symbolic replay below
// independently checks which branches may hand off and which must report.
inline Profile profile(const Plan &p, Stats paid = {}) {
  if (p->kind == Node::Resume)
    return {};
  if (p->kind == Node::Report)
    return Profile(paid);
  ++paid.rounds;
  paid.r += p->batch.size();
  if (p->kind == Node::Place) {
    paid.f += p->move.spec.size();
    paid.c += p->move.role == 3 + paid.c;
  }
  Profile result;
  for (const auto &child : p->next)
    result.include(profile(child, paid));
  return result;
}

// Replay the returned tree independently of the search order. On each
// tested branch recompute reachability, legality and a universal report.
inline Profile verify(Geometry &g, const State &s, Plan p, Stats paid = {}) {
  if (!p)
    throw logic_error("missing subtree");
  if (s.live.empty()) {
    if (p->kind != Node::Resume)
      throw logic_error("untrimmed subtree");
    return {};
  }
  if (p->kind == Node::Resume)
    throw logic_error("handoff on a tested input");
  if (p->kind == Node::Report) {
    if (!g.result(s, pair{p->a, p->b}))
      throw logic_error("invalid report");
    return Profile(paid);
  }
  ++paid.rounds;
  if (p->kind == Node::Place) {
    auto child = g.extend(s, p->move);
    if (!child)
      throw logic_error("illegal placement");
    paid.f += p->move.spec.size();
    paid.c += p->move.role == s.stock();
    return verify(g, *child, p->next.at(0), paid);
  }
  paid.r += p->batch.size();
  size_t count = 1;
  for (size_t i = 0; i < p->batch.size(); ++i)
    count *= 3;
  if (count != p->next.size())
    throw logic_error("missing answer");
  Profile worst;
  for (int i = 0; i < int(count); ++i) {
    auto u = s;
    auto label = signs(i, p->batch.size());
    for (size_t j = 0; j < p->batch.size(); ++j) {
      int sign = label[j] == '<' ? -1 : label[j] == '>' ? 1 : 0;
      u = g.answer(u, p->batch[j], sign);
    }
    auto sub = verify(g, u, p->next[i], paid);
    worst.include(sub);
  }
  return worst;
}

// Partition replay across the first independent batch. Each branch
// owns its own symbolic context, even when the same plan node is shared.
inline Profile replay(Control &ctl, int n, const Plan &p, int jobs) {
  if (p->kind != Node::Read || jobs == 1) {
    Geometry g(ctl);
    return verify(g, g.start(n), p);
  }
  vector<Profile> scores(p->next.size());
  vector<exception_ptr> errors(scores.size());
#pragma omp parallel for schedule(dynamic) num_threads(min(jobs, int(scores.size())))
  for (int i = 0; i < int(scores.size()); i++) {
    try {
      Geometry g(ctl);
      auto s = g.start(n);
      auto label = signs(i, p->batch.size());
      for (size_t j = 0; j < p->batch.size(); j++)
        s = g.answer(s, p->batch[j], label[j] == '<' ? -1 : label[j] == '>' ? 1 : 0);
      scores[i] = verify(g, s, p->next[i], {int(p->batch.size()), 0, 0, 1});
    } catch (...) {
      errors[i] = current_exception();
    }
  }
  Profile worst;
  for (auto &e : errors)
    if (e)
      rethrow_exception(e);
  for (auto sub : scores) {
    worst.include(sub);
  }
  return worst;
}

class Search {
  Control &ctl;
  Geometry geo;
  // A strict interval or a tie on the original triple is known exactly.
  // With arbitrary helpers, defer to the symbolic oracle.
  bool gap(const State &s) {
    return s.stock() == 3 &&
           any_of(s.live.begin(), s.live.end(), [](auto x) { return x.denominator > 3; });
  }
  Plan stop(const State &s) {
    if (s.live.empty())
      return resume();
    if (s.stock() == 3 && (s.live.size() > 1 || gap(s)))
      return {};
    if (auto pair = geo.result(s))
      return report(pair->first, pair->second);
    return {};
  }

  // One branch per observed answer, never one branch per drawing.
  Plan try_read(const State &s, int w, Question q, vector<Question> &asked) {
    if (find(asked.begin(), asked.end(), q) != asked.end())
      return {};
    asked.push_back(q);
    vector<Plan> branches(3);
    for (int i : {0, 2, 1}) {
      auto child = geo.answer(s, q, i - 1);
      if (!(branches[i] = solve(child, w - 1, asked))) {
        asked.pop_back();
        return {};
      }
    }
    asked.pop_back();
    return read_batch({q}, branches);
  }
  Plan try_move(const State &s, int w, const Placement &p) {
    if (auto child = geo.extend(s, p)) {
      vector<Question> fresh;
      if (auto next = solve(*child, w - p.work(s.stock()), fresh))
        return place(p, next);
    }
    return {};
  }
  Plan solve(const State &s, int w, vector<Question> &asked) {
    ctl.poll();
    ++ctl.nodes;
    if (auto done = stop(s))
      return done;
    // With no helpers, every history reaching a non-cut input still
    // includes an interval. A placement without any further read cannot
    // narrow that interval. Free helpers alone admit the far-away run.
    if (w == 0 || (w < 3 && gap(s)))
      return {};
    for (auto q : reads(s.stock()))
      if (auto p = try_read(s, w, q, asked))
        return p;
    Plan found;
    int limit = w - (s.whole || (s.stock() == 3 && gap(s)));
    placements(s.stock(), limit, [&](auto &p) {
      ctl.poll();
      found = try_move(s, w, p);
      return bool(found);
    });
    return found;
  }

public:
  explicit Search(Control &control) : ctl(control), geo(ctl) {}
  Plan root(int n, int w, Question q) {
    vector<Question> history;
    return try_read(geo.start(n), w, q, history);
  }
  Plan root(int n, int w, const Placement &p) { return try_move(geo.start(n), w, p); }
};

// Each worker owns its own Z3 context. Only plain plan data cross threads.
inline Plan trial(int n, int w, int jobs, Control &ctl) {
  mutex lock;
  Plan winner;
  exception_ptr failure;
  auto run = [&](auto &task) {
    if (ctl.stop)
      return;
    try {
      Search search(ctl);
      if (auto plan = task(search)) {
        lock_guard guard(lock);
        if (!winner)
          winner = plan;
        ctl.stop = true;
      }
    } catch (...) {
      lock_guard guard(lock);
      if (!ctl.stop)
        failure = current_exception();
      ctl.stop = true;
    }
  };
// Lazily feed work to a bounded queue. OpenMP's barrier waits for
// tasks and prevents use of a partially explored level as a proof.
#pragma omp parallel num_threads(jobs)
#pragma omp single
  {
    for (auto q : cuts()) {
#pragma omp task firstprivate(q)
      {
        auto task = [&](Search &engine) { return engine.root(n, w, q); };
        run(task);
      }
    }
    // A root placement must leave at least one read for the continuum.
    placements(3, w - 1, [&](const Placement &move) {
      if (ctl.stop)
        return true;
      Placement p = move;
#pragma omp task firstprivate(p)
      {
        auto task = [&](Search &engine) { return engine.root(n, w, p); };
        run(task);
      }
      return false;
    });
  }
  if (failure)
    rethrow_exception(failure);
  return winner;
}
} // namespace gcd_search
