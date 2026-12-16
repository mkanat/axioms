#pragma once
#include "search.hpp"

namespace gcd_search {
// Replay a synthesized tree on supplied arms of any size. For an
// underdetermined instruction select one feasible continuation. Retaining
// the complete history makes all of the selected answers jointly possible.
struct Run {
  Stats cost;
  int measure;
  bool resumed;
};
inline Run execute(Plan tree, int a, int b) {
  if (a < 1 || b < 1 || a > INT_MAX - b)
    throw invalid_argument("invalid input lengths");
  int n = a + b;
  Control control;
  Geometry g(control);
  auto s = g.instance({a, n});
  Stats stats;
  while (tree->kind == Node::Read || tree->kind == Node::Place) {
    ++stats.rounds;
    if (tree->kind == Node::Place) {
      auto &p = tree->move;
      stats.c += p.role == s.stock();
      stats.f += p.spec.size();
      auto child = g.extend(s, p);
      if (!child)
        throw logic_error("illegal step during execution");
      s = std::move(*child);
      tree = tree->next.at(0);
    } else {
      int id = 0;
      for (auto q : tree->batch) {
        ++stats.r;
        id = id * 3 + 1 + g.observe(s, s.gap(q));
      }
      tree = tree->next.at(id);
    }
  }
  if (tree->kind == Node::Report) {
    // The independent numerical GCD is used only to check the report.
    int unit = gcd(a, b);
    if (!g.correct_pair(s, tree->a, tree->b, n, unit))
      throw logic_error("wrong report");
    return {stats, unit, false};
  }
  // §10.12 handoff. Only old helpers can block an interior reflection.
  // The integer positions below simulate the straight part of the drawing.
  struct Mark {
    int position, id;
  };
  Mark left{0, 0}, middle{a, 1}, right{n, 2};
  int old = s.stock(), fresh = old;
  vector<bool> retired(old);
  auto retire = [&](Mark x) {
    if (x.id < old)
      retired[x.id] = true;
  };
  auto point = [&](int i) { return Vec{s.path.ctx().real_val(i, n)}; };
  while (true) {
    ++stats.r;
    ++stats.rounds;
    int l = middle.position - left.position, r = right.position - middle.position;
    if (l == r)
      return {stats, l, true};
    auto end = l < r ? left : right;
    auto p = point(end.position), q = point(middle.position);
    int id = -1;
    for (int i = 3; i < old; ++i) {
      if (retired[i] || i == left.id || i == middle.id || i == right.id)
        continue;
      const auto &y = s.points.at(i);
      stats.r += 2;
      ++stats.rounds;
      // Q is the midpoint of P and Y iff both comparisons tie.
      auto first = g.observe(s, dist(q, p) - dist(q, y));
      auto second = g.observe(s, 4 * dist(p, q) - dist(p, y));
      if (first == 0 && second == 0) {
        id = i;
        break;
      }
    }
    if (id < 0) {
      id = fresh++;
      ++stats.c;
      stats.f += 2;
      ++stats.rounds;
    }
    retire(end);
    if (l < r)
      left = middle;
    else
      right = middle;
    middle = {middle.position + (l < r ? l : -r), id};
  }
}
} // namespace gcd_search
