#pragma once
#include "model.hpp"
#include <bit>

namespace gcd_search {
// A finite prescription compiler. All indices, fractions, prefix bits
// and choices of helper roles are part of the program description.
class Dyadic {
  static constexpr int A = 0, X = 1, B = 2;
  struct Drawing {
    int w = 3, y = 4;
    vector<Placement> steps;
    void reflect(int role, int pivot, int from) {
      steps.push_back({role, {{{pivot, from, role, 1}, 0}, {{from, pivot, role, 2}, 0}}});
    }
    void add() {
      reflect(w, A, y);
      reflect(y, X, w);
    }
    void sub() {
      reflect(w, B, y);
      reflect(y, A, w);
    }
    void twice(int source = B) {
      reflect(w, y, source);
      swap(w, y);
    }
    void reset() {
      reflect(w, A, B);
      reflect(y, B, w);
    }
    // Normalize a comparison at p/q to the open input interval. The
    // offset grows with the digits, then we bisect back towards B.
    void normalized(unsigned p, unsigned q, bool minusOne) {
      if (minusOne)
        reflect(y, B, w);
      else
        reset();
      int d = bit_width(q);
      for (int r = d - 1; r >= 0; --r) {
        twice();
        if ((q >> r) & 1)
          add();
        if ((p >> r) & 1)
          sub();
      }
      for (int r = 0; r < d; ++r) {
        steps.push_back({w, {{{w, B, y, 1}, 0}, {{B, w, y, 2}, 0}}});
        swap(w, y);
      }
    }
    Plan emit(Plan child) {
      for (auto it = steps.rbegin(); it != steps.rend(); ++it)
        child = place(*it, child);
      return child;
    }
    // Produce 3 + 2(i*t-j) from 3. For the unit report only, the
    // last step instead produces 2 + (2i-odd)*t - 2j.
    void bits(unsigned i, unsigned j, bool unit = false, bool odd = false) {
      for (int r = int(bit_width(i | j)) - 1; r >= 0; --r) {
        bool last = unit && r == 0;
        twice(last ? (odd ? X : A) : B);
        if ((i >> r) & 1)
          add();
        sub();
        if ((j >> r) & 1)
          sub();
        if (last)
          sub();
      }
    }
  };
  vector<Input> ratios;
  Plan finish(int w, int y, Input t, bool normalizeIdle = false) {
    int p = t.numerator, q = t.denominator;
    if (p == 1)
      return report(A, X);
    if (q - p == 1)
      return report(X, B);
    int k = 1;
    while ((k * p) % q != 1)
      ++k;
    int l = (k * p - 1) / q;
    if (!(l % 2)) {
      k += q;
      l += p;
    }
    if (!(l % 2) || k * p - l * q != 1)
      throw logic_error("incorrect inverse");
    Drawing h{w, y, {}};
    if (normalizeIdle)
      h.reflect(w, A, B);
    h.bits((k + 1) / 2, (l + 1) / 2, true, k % 2);
    return h.emit(report(B, h.y));
  }
  // The previous probe was p/q. direction=-1 enters its left half,
  // +1 its right. The root starts by testing the midpoint.
  Plan branch(size_t lo, size_t hi, int p, int q, int dir, int w, int y) {
    if (lo == hi)
      return resume();
    Drawing h{w, y, {}};
    if (!dir) {
      h.reflect(w, A, B);
      h.reflect(y, X, w);
      h.add();
    } else {
      // Lower endpoint of the new open interval, in units of 1/q.
      auto first = ratios[lo];
      if (hi == lo + 1 && !has_single_bit(unsigned(first.denominator)) &&
          int64_t(first.denominator) * (dir < 0 ? p - 1 : p) >=
              int64_t(q) * (first.numerator - 1)) {
        h.reset();
        h.bits(first.denominator, first.numerator);
        return h.emit(
            read_batch({{B, A, h.y, 2}}, {resume(), finish(h.w, h.y, first), resume()}));
      }
      p = 2 * p + dir;
      q *= 2;
      h.twice();
      if (dir > 0) {
        h.sub();
        h.sub();
      }
    }
    size_t split = lo;
    auto diff = [&](Input t) { return t.numerator * q - t.denominator * p; };
    while (split < hi && diff(ratios[split]) < 0)
      ++split;
    bool hit = split < hi && diff(ratios[split]) == 0;
    auto tie = hit ? finish(h.w, h.y, ratios[split]) : resume();
    auto high = branch(split + hit, hi, p, q, 1, h.w, h.y);
    auto low = branch(lo, split, p, q, -1, h.w, h.y);
    return h.emit(read_batch({{B, A, h.y, 2}}, {high, tie, low}));
  }

  Plan balanced(size_t lo, size_t hi, int w, int y, bool minusOne = false) {
    if (lo == hi)
      return resume();
    auto mid = lo + (hi - lo) / 2;
    auto t = ratios[mid];
    if (t.denominator == 2)
      return read_batch({{X, A, B, 1}},
                        {balanced(lo, mid, w, y), report(A, X), balanced(mid + 1, hi, w, y)});
    Drawing h{w, y, {}};
    h.normalized(t.numerator, t.denominator, minusOne);
    auto tie = finish(h.w, h.y, t, true);
    return h.emit(read_batch(
        {{B, A, h.y, 2}}, {balanced(mid + 1, hi, h.w, h.y), tie, balanced(lo, mid, h.w, h.y)}));
  }

  // Greedily use cheap halving while both groups fit the remaining
  // read budget. Otherwise switch this whole subtree to rank medians.
  // A dyadic center p/q is represented here by Y=2+(qt-p).
  Plan guide(size_t lo, size_t hi, int p, int q, int dir, int w, int y, int left) {
    if (lo == hi)
      return resume();
    if (left <= 0 || int(bit_width(hi - lo)) > left)
      throw logic_error("insufficient capacity");
    auto diff = [&](Input t) { return t.numerator * q - t.denominator * p; };
    size_t mid = lo;
    while (mid < hi && diff(ratios[mid]) < 0)
      ++mid;
    bool hit = mid < hi && diff(ratios[mid]) == 0;
    if ((!hit && hi == lo + 1) || int(bit_width(max(mid - lo, hi - mid - hit))) >= left)
      return balanced(lo, hi, w, y, q == 4);
    Drawing h{w, y, {}};
    if (!dir) {
      h.reflect(w, A, B);
      h.reflect(y, X, w);
    } else {
      h.twice();
      if (dir > 0)
        h.sub();
    }
    auto tie = resume();
    if (hit) {
      auto t = ratios[mid];
      Drawing u{h.w, h.y, {}};
      if (t.numerator != 1 && t.denominator - t.numerator != 1)
        u.twice(); // 2 -> 3 for the shared unit procedure
      tie = u.emit(finish(u.w, u.y, t));
    }
    auto low = guide(lo, mid, 2 * p - 1, 2 * q, -1, h.w, h.y, left - 1);
    auto high = guide(mid + hit, hi, 2 * p + 1, 2 * q, 1, h.w, h.y, left - 1);
    return h.emit(read_batch({{B, A, h.y, 1}}, {high, tie, low}));
  }

public:
  int minimumReads() const { return int(bit_width(ratios.size())); }
  Plan guided(int reads = INT_MAX) {
    if (reads == INT_MAX)
      reads = minimumReads();
    if (reads < minimumReads())
      return {};
    return guide(0, ratios.size(), 1, 2, 0, 3, 4, reads);
  }
  Plan median() { return balanced(0, ratios.size(), 3, 4); }
  explicit Dyadic(int n) {
    if (n < 2 || n > 128)
      throw invalid_argument("expanded dyadic tree requires 2 <= N <= 128");
    ratios = targets(n);
    sort(ratios.begin(), ratios.end(), [](auto a, auto b) {
      return a.numerator * b.denominator < b.numerator * a.denominator;
    });
  }
  Plan build() { return branch(0, ratios.size(), 1, 2, 0, 3, 4); }
};
} // namespace gcd_search
