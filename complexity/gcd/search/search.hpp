#pragma once
#include "geometry.hpp"
#include "screening.hpp"
#include "storage.hpp"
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
// The first seventh cannot be isolated with a single mobile helper.
// See Bound.lean and the proof in README. Mediant.lean gives the matching upper bound.
inline int floor_creations(int n) {
  return n >= 7 ? 2 : n >= 4 ? 1 : 0;
}
inline int floor_work(int n) {
  // The geometric reduction in ../papers/six.md uses the kernel-checked tables
  // in Bound.lean. --exhaustive bypasses this global lower bound.
  if (n >= 5)
    return 7;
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
  Checkpoint &checkpoint;
  string key;
  // Keep completed expensive branches even when their root is still open.
  template <class F> Plan branch(char kind, uint64_t number, Limits b, F body) {
    if (!checkpoint.active() || b.w < 2)
      return body();
    auto len = key.size();
    key += "/" + string(1, kind) + to_string(number);
    Plan result;
    if (!checkpoint.skip(key)) {
      auto start = Control::Clock::now();
      result = body();
      if (!result && Control::Clock::now() - start >= chrono::milliseconds(150))
        checkpoint.exclude(key, ctl);
    }
    key.resize(len);
    return result;
  }
  // A strict interval or a tie on the original triple is known exactly.
  // With arbitrary helpers, defer to the symbolic oracle.
  bool gap(const State &s) {
    return s.stock() == 3 &&
           any_of(s.live.begin(), s.live.end(), [](auto x) { return x.denominator > 3; });
  }
  Plan stop(const State &s) {
    if (s.live.empty())
      return resume();
    if (s.whole || (s.stock() == 3 && (s.live.size() > 1 || gap(s))))
      return {};
    if (auto pair = geo.result(s))
      return report(pair->first, pair->second);
    return {};
  }

  // One branch per observed answer, never one branch per drawing.
  Plan try_read(const State &s, Limits b, Question q, vector<Question> &asked) {
    if (find(asked.begin(), asked.end(), q) != asked.end())
      return {};
    if (s.single && any_of(s.single->spec.begin(), s.single->spec.end(),
                           [&](const Decision &d) { return d.q == q; }))
      return {};
    asked.push_back(q);
    vector<Plan> branches(3);
    array<int, 3> order = {0, 2, 1};
    // Explore the stricter, larger obligations first. This changes only
    // search order. Never skip any answer on a successful path.
    if (s.stock() == 3 || s.single) {
      int score[3] = {0, 0, 0};
      for (auto t : s.live) {
        if (t.denominator > 1000)
          break;
        int price = 1 + 16 * (t.denominator == 5 && (t.numerator == 2 || t.numerator == 3));
        if (!q.involves(3)) {
          auto k = row(q, t).c;
          score[1 + (k > 0) - (k < 0)] += price;
        } else {
          auto test = *s.single;
          for (int i : {0, 2}) {
            test.spec.push_back({q, i - 1});
            if (first_possible(test, t))
              score[i] += price;
            test.spec.pop_back();
          }
        }
      }
      if (score[2] > score[0])
        swap(order[0], order[1]);
    }
    for (int i : order) {
      auto child = geo.answer(s, q, i - 1, true);
      if (i != 1 && s.smooth && (b.w == 1 || b.r == 1) && !child.live.empty()) {
        asked.pop_back();
        return {};
      }
      branches[i] = branch('a', i, b.read(), [&] { return solve(child, b.read(), asked); });
      if (!branches[i]) {
        asked.pop_back();
        return {};
      }
    }
    asked.pop_back();
    return read_batch({q}, branches);
  }
  Plan try_move(const State &s, Limits b, const Placement &p) {
    if (s.whole && s.stock() == 3 && s.live.size() > 1 && b.r == 1 && b.w <= 4 &&
        (p.spec.size() != 2 || p.spec[0].sign || p.spec[1].sign))
      return {};
    if (s.whole && s.stock() == 3 && s.live.size() > 4 && b.w <= 5 && b.r <= 2 &&
        (p.spec.size() != 2 || p.spec[0].sign || p.spec[1].sign))
      return {};
    if (s.whole && p.spec.empty() && b.w <= 2)
      return {};
    if (s.stock() == 3 && b.c == 1 && p.spec.empty())
      return {};
    if (p.role == 3 && s.stock() <= 4 && !plausible(p, s.live))
      return {};
    if (s.stock() == 3 && s.whole && b.w <= 4 && p.spec.size() == 1 && s.live.size() > 3)
      return {};
    auto next = b.move(p, s.stock());
    if (s.whole && p.role == 3 && s.stock() <= 4) {
      if (!next.r)
        return {};
      if (next.w <= 3 &&
          ((!next.c && (s.live.size() >= 5 || (s.stock() == 3 && p.spec.size() == 1))) ||
           s.live.size() >= 8)) {
        Probe probe(p);
        for (auto t : s.live)
          if (t.denominator == 5 && (t.numerator == 2 || t.numerator == 3) && !probe.hits(t))
            return {};
      }
      if ((next.w == 1 || !next.f) && !read_only_possible(p, s.live, next.r))
        return {};
      if (next.w <= 2 && s.live.size() > 1 && !read_only_possible(p, s.live, next.r))
        return {};
    }
    if (auto child = geo.extend(s, p)) {
      child->single.reset();
      child->probe.reset();
      if (s.stock() == 3)
        child->single = p;
      if (child->smooth) {
        if (child->stock() == 4) {
          child->probe.emplace(p);
          for (auto x : s.live)
            if (!child->probe->regular(x))
              child->smooth = false;
        } else {
          child->smooth =
              count_if(p.spec.begin(), p.spec.end(), [](auto &d) { return !d.sign; }) <= 1;
        }
      }
      vector<Question> fresh;
      if (auto next = solve(*child, b.move(p, s.stock()), fresh))
        return place(p, next);
    }
    return {};
  }
  Plan solve(const State &s, Limits b, vector<Question> &asked) {
    ctl.poll();
    ++ctl.nodes;
    if (auto done = stop(s))
      return done;
    // With no helpers, every history reaching a non-cut input still
    // includes an interval. A placement without any further read cannot
    // narrow that interval. Free helpers alone admit the far-away run.
    if (s.whole && s.stock() == 3 && b.f < 2 &&
        any_of(
            s.live.begin(), s.live.end(),
            [](Input t) {
              return t.denominator == 5 && (t.numerator == 2 || t.numerator == 3);
            }))
      return {};
    if (s.whole && (!b.r || (s.stock() == 3 && b.w <= 4 && !can_cover(s.live, b.w))))
      return {};
    if (b.w == 0 || (gap(s) && (b.w < 3 || !b.c || !b.f || !b.r)))
      return {};
    // On 2:3 and 3:2 no single elementary tie can expose the
    // parameter. If this helper cannot expose it, a two-tie Change
    // followed by at least one read is still necessary.
    bool need_pair = false;
    if (s.smooth && s.probe && !b.c) {
      for (auto t : s.live)
        if (t.denominator == 5 && (t.numerator == 2 || t.numerator == 3) && !s.probe->hits(t))
          need_pair = true;
      if (need_pair && (b.w < 3 || b.f < 2 || !b.r))
        return {};
    }
    if (b.r && !(need_pair && b.w == 3)) {
      uint64_t common = ~0ULL;
      if (s.smooth && s.probe && (b.w == 1 || b.r == 1 || !b.f)) {
        for (auto t : s.live) {
          uint64_t h = s.probe->hits(t);
          if (!h && (!b.f || b.w == 1))
            return {};
          if (b.r == 1 || b.w == 1)
            common &= h;
        }
      }
      uint64_t i = 0;
      for (auto q : reads(s.stock())) {
        auto id = i++;
        if (s.smooth && s.probe && common != ~0ULL) {
          auto &list = four_reads();
          size_t pos = find(list.begin(), list.end(), q) - list.begin();
          if (pos < list.size() && !(common & (1ULL << pos)))
            continue;
        }
        if (auto p = branch('q', id, b, [&] { return try_read(s, b, q, asked); }))
          return p;
      }
    }
    if (!b.f || (s.whole && b.w <= 1))
      return {}; // further free helpers can be chosen arbitrarily far
    Plan found;
    int limit = b.w - (s.whole || (s.stock() == 3 && gap(s)));
    // The first helper was still free to take infinitely many distance
    // patterns. An immediate Change can be folded into its creation.
    bool merge = asked.empty() && s.single &&
                 count_if(s.single->spec.begin(), s.single->spec.end(),
                          [](auto d) { return !d.sign; }) <= 1;
    uint64_t index = 0;
    placements(s.stock(), limit, b.f, b.c, [&](auto &p) {
      ctl.poll();
      auto id = index++;
      if (merge && p.role == 3)
        return false;
      if (need_pair && b.w == 3 && (p.spec.size() != 2 || p.spec[0].sign || p.spec[1].sign))
        return false;
      found = branch('p', id, b, [&] { return try_move(s, b, p); });
      return bool(found);
    });
    return found;
  }

public:
  Search(Control &control, Checkpoint &cp) : ctl(control), geo(ctl), checkpoint(cp) {}
  void start(uint64_t id) { key = to_string(id); }
  Plan root(int n, Limits b, Question q) {
    vector<Question> history;
    return try_read(geo.start(n), b, q, history);
  }
  Plan root(int n, Limits b, const Placement &p) { return try_move(geo.start(n), b, p); }
};

// Each worker owns its own Z3 context. Only plain plan data cross threads.
inline Plan trial(int n, Limits b, int jobs, Control &ctl, const string &dir = {}) {
  ctl.poll();
  b = b.trim();
  if (!b.r || b.c < floor_creations(n) || (n >= 4 && !b.f) || (n >= 5 && b.f < 2))
    return {};
  Checkpoint checkpoint(dir, n, b);
  uint64_t ticket = 0;
  auto small = targets(6);
  small.push_back({1, 100});
  small.push_back({99, 100});
  mutex lock;
  Plan winner;
  exception_ptr failure;
  vector<unique_ptr<Search>> workers(jobs);
  auto run = [&](uint64_t id, auto &task) {
    if (ctl.stop)
      return;
    try {
      auto &worker = workers[omp_get_thread_num()];
      if (!worker)
        worker = make_unique<Search>(ctl, checkpoint);
      worker->start(id);
      if (auto plan = task(*worker)) {
        lock_guard guard(lock);
        if (!winner)
          winner = plan;
        ctl.stop = true;
      } else
        checkpoint.exclude(to_string(id), ctl);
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
      if (q.scale == 2 && q.a == 2)
        continue; // A/B reflection
      auto id = ticket++;
      if (checkpoint.skip(to_string(id)))
        continue;
#pragma omp task firstprivate(q, id)
      {
        auto task = [&](Search &engine) { return engine.root(n, b, q); };
        run(id, task);
      }
    }
    // A root placement must leave at least one read for the continuum.
    placements(3, b.w - 1, b.f, b.c, [&](const Placement &move) {
      if (ctl.stop || Control::Clock::now() >= ctl.deadline)
        return true;
      Placement p = move;
      auto id = ticket++;
      if (n >= 5 && b.w <= 6 && p.spec.size() >= 3)
        return false;
      if (!plausible(p, small) || mirror_earlier(p))
        return false;
      if (checkpoint.skip(to_string(id)))
        return false;
#pragma omp task firstprivate(p, id)
      {
        auto task = [&](Search &engine) { return engine.root(n, b, p); };
        run(id, task);
      }
      return false;
    });
  }
  checkpoint.finish();
  if (failure)
    rethrow_exception(failure);
  if (!winner)
    ctl.poll();
  return winner;
}
inline Plan trial(int n, int w, int jobs, Control &ctl) {
  return trial(n, Limits::work(w), jobs, ctl);
}
} // namespace gcd_search
