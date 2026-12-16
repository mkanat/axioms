#pragma once
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <numeric>
#include <stdexcept>
#include <utility>

namespace gcd_cost {
using namespace std;
struct Charge {
  int r = 0, f = 0, c = 0;
  int work() const { return r + f + c; }
  auto operator<=>(const Charge &) const = default;
};

// A direct translation of check_compact.py. The numerical drawing
// implements the comparisons and checks the output. Only answers and
// previously chosen roles affect the actions.
class Compact {
  int point[8]{};
  int anchor = 1;
  int stock = 3;
  Charge cost;
  int ask(int p, int a, int b, int scale = 1) {
    if (p == a || p == b || a == b)
      throw logic_error("malformed comparison");
    ++cost.r;
    int gap = scale * abs(point[a] - point[p]) - abs(point[b] - point[p]);
    return (gap > 0) - (gap < 0);
  }
  int place(int a, int b, int keep = -1, int also = -1, bool half = false, int use = -1) {
    int dest = use;
    if (dest < 0) {
      dest = 3;
      while (dest == a || dest == b || dest == anchor || dest == keep || dest == also)
        ++dest;
    }
    if (dest < 3 || dest > stock || dest >= 8 || dest == a || dest == b || dest == anchor ||
        dest == keep || dest == also || a == b)
      throw logic_error("malformed placement");
    int x = half ? (point[a] + point[b]) / 2 : 2 * point[b] - point[a];
    if (half && 2 * x != point[a] + point[b])
      throw logic_error("fractional half unit");
    for (int i = 0; i < stock; i++)
      if (point[i] == x)
        throw logic_error("occupied target");
    cost.f += 2;
    if (dest == stock) {
      ++cost.c;
      ++stock;
    }
    point[dest] = x;
    return dest;
  }
  int fold(int s, int b, int middle) {
    int prev = s, y = place(anchor, s, b, -1, false, middle);
    for (;;) {
      int test = ask(anchor, y, b, 2);
      if (!test)
        return -1;
      if (test > 0)
        break;
      int next = place(anchor, y, s, b, false, prev == s ? -1 : prev);
      prev = y;
      y = next;
    }
    int sign = ask(y, prev, b);
    if (!sign)
      return -1;
    if (prev != s && !ask(y, s, b))
      return -1;
    b = place(b, y, s, -1, false, prev == s ? -1 : prev);
    for (;;) {
      if (!ask(anchor, s, y, 2))
        return sign > 0 ? place(b, s) : b;
      y = place(anchor, y, s, b, true);
      if (sign > 0) {
        if (!ask(y, s, b))
          return -1;
        b = place(b, y, s);
      }
      sign = ask(anchor, b, y, 2);
      if (!sign)
        return -1;
    }
  }
  pair<int, int> fixed(int u, int b) {
    int test = ask(anchor, u, b, 2);
    if (!test)
      return {anchor, u};
    int s = place(u, anchor, b), middle = -1;
    for (;;) {
      int d;
      if (test > 0) {
        middle = place(anchor, b, s, -1, true, middle);
        d = place(s, middle, b);
      } else {
        if (middle >= 0 && !ask(s, anchor, middle))
          return {anchor, s};
        d = fold(s, b, middle);
        if (d < 0)
          return {anchor, s};
        middle = -1;
      }
      b = s;
      s = d;
      test = ask(anchor, s, b, 2);
      if (!test)
        return {anchor, s};
    }
  }
  pair<int, int> run(int threshold) {
    int u = 0, x = 1, v = 2, streak = 0;
    for (;;) {
      int side = ask(x, u, v);
      if (!side)
        return {u, x};
      if (side > 0) {
        swap(u, v);
        streak = 0;
      }
      if (!threshold)
        return fixed(u, v);
      if (streak == threshold) {
        anchor = u;
        int rem = fold(x, v, -1);
        if (rem < 0)
          return {u, x};
        v = x;
        x = rem;
        streak = 0;
      } else {
        anchor = x;
        int y = place(u, x, v);
        u = x;
        x = y;
        ++streak;
      }
    }
  }

public:
  Charge measure(int a, int b, int threshold) {
    point[0] = -2 * a;
    point[2] = 2 * b;
    auto [i, j] = run(threshold);
    if (abs(point[i] - point[j]) != 2 * gcd(a, b) || cost.c > (threshold > 0 ? 5 : 4))
      throw logic_error("invalid report");
    return cost;
  }
};

// Each bit doubles the active helper and subtracts two. Set bits
// require their own two-reflection translation. The unit step uses
// one more subtraction at the end.
inline int digits(unsigned i, unsigned j) {
  return 3 * bit_width(i | j) + 2 * (popcount(i) + popcount(j));
}
inline int inverse(int p, int q) {
  int a = p, b = q, u = 1, v = 0;
  while (b) {
    int d = a / b;
    a -= d * b;
    swap(a, b);
    u -= d * v;
    swap(u, v);
  }
  if (a != 1)
    throw invalid_argument("expected reduced ratio");
  return u < 0 ? u + q : u;
}
inline pair<int, int> unit(int p, int q, int inv) {
  int k = inv, l = (k * p - 1) / q;
  if (!(l % 2)) {
    k += q;
    l += p;
  }
  if (!(l % 2) || int64_t(k) * p - int64_t(l) * q != 1)
    throw logic_error("invalid inverse");
  return {k, l};
}

// Evaluate the path in the compiled dyadic tree without materializing
// other branches. The two neighbors determine whether the current
// open bin has any other scored ratio. Costs depend on the cutoff.
inline Charge dyadic(int p, int q, int N) {
  if (p <= 0 || p >= q || q > N || N > 32768)
    throw invalid_argument("bad dyadic sample");
  int inv = inverse(p, q);
  int64_t b = inv + (N - inv) / q * q, d = q - inv + (N - q + inv) / q * q;
  int64_t a = (b * p - 1) / q, c = (d * p + 1) / q;
  int r = 1, moves = 4;
  int64_t num = 1, den = 2;
  while (den * p != num * q) {
    bool high = den * p > num * q;
    int64_t lo = num - !high;
    ++r;
    if (!has_single_bit(unsigned(q)) && b * lo >= a * den && d * (lo + 1) <= c * den &&
        lo * q >= den * (p - 1)) {
      moves += 2 + digits(q, p);
      break;
    }
    moves += high ? 5 : 1;
    num = 2 * lo + 1;
    den *= 2;
    if (r > 2 * int(bit_width(unsigned(N))) + 2)
      throw logic_error("dyadic depth");
  }
  if (p != 1 && q - p != 1) {
    auto [k, l] = unit(p, q, inv);
    moves += digits((k + 1) / 2, (l + 1) / 2) + 2;
  }
  return {r, 2 * moves, 2};
}

// Batch consecutive updates of the same bracket endpoint. The node
// charge 4*(p+q-1) is an arithmetic progression over each such run.
inline Charge mediant(int p, int q) {
  if (p <= 0 || p >= q || q > 16384)
    throw invalid_argument("bad mediant sample");
  int a = 0, b = 1, c = 1, d = 1, x = p, y = q - p, r = 0;
  int64_t f = 0;
  while (x != y) {
    bool high = x > y;
    int k = high ? (x - 1) / y : (y - 1) / x;
    int step = high ? c + d : a + b;
    f += 4LL * k * (a + b + c + d - 1) + 2LL * k * (k - 1) * step;
    if (high) {
      x -= k * y;
      a += k * c;
      b += k * d;
    } else {
      y -= k * x;
      c += k * a;
      d += k * b;
    }
    r += k;
  }
  if (p != a + c || q != b + d)
    throw logic_error("mediant tie");
  f += 4 * (p + q - 1);
  if (p > 1) {
    auto [k, l] = unit(p, q, b);
    f += 2 * (k + l + 2);
  }
  return {r + 1, int(f), 2};
}
} // namespace gcd_cost
