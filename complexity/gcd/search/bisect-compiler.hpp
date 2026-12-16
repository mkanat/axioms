#pragma once
#include "bisect.hpp"
#include "model.hpp"

namespace gcd_search {
// Merge executions by observed history. A conflict would reveal a
// choice depending on the numeric drawing rather than that history.
struct Transcript {
  struct Entry {
    enum Kind { Empty, Read, Reflect, Half, Answer } kind = Empty;
    array<int, 4> roles{};
    array<unique_ptr<Entry>, 3> next;
    Plan emit() const {
      auto [p, a, b, scale] = roles;
      auto sub = [&](int i) { return next[i] ? next[i]->emit() : resume(); };
      switch (kind) {
      case Empty:
        throw logic_error("empty history");
      case Read:
        return read_batch({{p, a, b, scale}}, {sub(0), sub(1), sub(2)});
      case Answer:
        return report(p, a);
      case Half:
        return place({p, {{{p, a, b, 1}, 0}, {{a, p, b, 2}, 0}}}, sub(0));
      case Reflect:
        return place({p, {{{b, a, p, 1}, 0}, {{a, b, p, 2}, 0}}}, sub(0));
      }
      throw logic_error("unknown entry");
    }
  };
  Entry *current;
  void step(Entry::Kind kind, array<int, 4> roles, int branch = 0) {
    if (current->kind == Entry::Empty) {
      current->kind = kind;
      current->roles = roles;
    }
    if (current->kind != kind || current->roles != roles)
      throw logic_error("ambiguous prescription");
    if (kind == Entry::Answer)
      return;
    auto &ptr = current->next.at(branch);
    if (!ptr)
      ptr = make_unique<Entry>();
    current = ptr.get();
  }
  void read(int p, int a, int b, int scale, int sign) {
    step(Entry::Read, {p, a, b, scale}, sign + 1);
  }
  void record(int role, int from, int pivot, bool half) {
    step(half ? Entry::Half : Entry::Reflect, {role, from, pivot, 0});
  }
  void finish(int a, int b) { step(Entry::Answer, {min(a, b), max(a, b), 0, 0}); }
};
inline Plan bisect_plan(int n, int cap) {
  if (n < 2 || n > 256)
    throw invalid_argument("expanded bisection requires 2 <= N <= 256");
  Transcript::Entry root;
  for (auto t : targets(n)) {
    gcd_cost::Bisect<Transcript> run({&root});
    run.measure(t.numerator, t.denominator - t.numerator, cap);
  }
  return root.emit();
}
} // namespace gcd_search
