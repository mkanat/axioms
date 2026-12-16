#pragma once
#include "model.hpp"

namespace gcd_search {
// Remaining allowances on one path. w is independent of the three maxima.
struct Limits {
  int w, r, f, c;
  static Limits work(int w) { return {w, w, w, w}; }
  Limits trim() const {
    int total = int(min<int64_t>(w, int64_t(r) + f + c));
    return {total, min(total, r), min(total, f), min(total, c)};
  }
  Limits read() const { return Limits{w - 1, r - 1, f, c}.trim(); }
  Limits move(const Placement &p, int stock) const {
    return Limits{w - p.work(stock), r, f - int(p.spec.size()), c - (p.role == stock)}.trim();
  }
  template <class T> bool accepts(const T &x) const {
    return x.work() <= w && x.r <= r && x.f <= f && x.c <= c;
  }
};
} // namespace gcd_search
