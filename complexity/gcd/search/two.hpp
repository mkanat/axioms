#pragma once
#include "model.hpp"

namespace gcd_search {
// Compile the mediant procedure. The integer labels here describe
// branches, never an observed numerator or denominator. All positioning
// in the emitted tree consists of reflections of already named roles.
class Mediant {
  static constexpr int A = 0, X = 1, B = 2, W = 3, Y = 4;
  static Plan reflect(int role, int pivot, int from, Plan next) {
    return place({role, {{{pivot, from, role, 1}, 0}, {{from, pivot, role, 2}, 0}}}, next);
  }
  // Add 2t repeatedly, then subtract 2 repeatedly. Assemble backwards.
  static Plan shift(int add, int sub, Plan next) {
    for (int i = 0; i < sub; i++)
      next = reflect(W, B, Y, reflect(Y, A, W, next));
    for (int i = 0; i < add; i++)
      next = reflect(W, A, Y, reflect(Y, X, W, next));
    return next;
  }
  static Plan finish(int a, int b, int p, int q) {
    if (p == 1)
      return report(A, X);
    int k = b, l = a;
    if (!(l % 2)) {
      k += q;
      l += p;
    }
    if (!(l % 2) || k * p - l * q != 1)
      throw logic_error("invalid neighbor");
    auto tail = shift(k / 2, (l + 1) / 2, report(B, Y));
    if (k % 2)
      return reflect(W, A, X, reflect(Y, B, W, tail));
    return reflect(Y, B, A, tail);
  }
  int limit;
  Plan interval(int a, int b, int c, int d) {
    int p = a + c, q = b + d;
    if (q > limit)
      return resume();
    auto decision = read_batch(
        {{B, A, Y, 2}}, {interval(p, q, c, d), finish(a, b, p, q), interval(a, b, p, q)});
    return reflect(W, A, B, reflect(Y, X, W, shift(q - 1, p - 1, decision)));
  }

public:
  explicit Mediant(int n) : limit(n) {
    if (n < 2 || n > 32)
      throw invalid_argument("expanded mediant tree requires 2 <= N <= 32");
  }
  Plan build() { return interval(0, 1, 1, 1); }
};
} // namespace gcd_search
