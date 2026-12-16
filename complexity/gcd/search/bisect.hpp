#pragma once
#include "measurements.hpp"
#include <algorithm>
namespace gcd_cost {
struct SkipTrace {
  void read(int, int, int, int, int) {}
  void record(int, int, int, bool) {}
  void finish(int, int) {}
};
template <class Trace = SkipTrace, class Integer = int> class Bisect {
  Trace trace;
  Integer point[8]{};
  int stock = 3;
  Charge cost;
  int ask(int p, int a, int b, int scale = 1) {
    if (p == a || p == b || a == b)
      throw logic_error("malformed comparison");
    ++cost.r;
    Integer v = scale * abs(point[p] - point[a]) - abs(point[p] - point[b]);
    int sign = (v > 0) - (v < 0);
    trace.read(p, a, b, scale, sign);
    return sign;
  }
  int place(int a, int b, int k = -1, int l = -1, bool half = false, int reuse = -1) {
    int dest = reuse;
    auto used = [&](int role) { return role == a || role == b || role == k || role == l; };
    if (dest < 0) {
      dest = 3;
      while (used(dest))
        ++dest;
    }
    if (dest < 3 || dest > stock || dest >= 8 || used(dest) || a == b)
      throw logic_error("invalid destination");
    Integer x;
    if (half)
      x = (point[a] + point[b]) / 2;
    else
      x = 2 * point[b] - point[a];
    if (half && x * 2 != point[a] + point[b])
      throw logic_error("precision");
    for (int i = 0; i < stock; i++)
      if (point[i] == x)
        throw logic_error("collision");
    trace.record(dest, a, b, half);
    cost.f += 2;
    if (dest == stock) {
      ++cost.c;
      ++stock;
    }
    point[dest] = x;
    return dest;
  }
  // Empty interval of length 2^power short arms, on a known multiple.
  pair<int, int> recover(int a, int b, int power) {
    for (int i = 0; i < power; ++i)
      b = place(a, b, -1, -1, true);
    return {a, b};
  }
  pair<int, int> run(int cap) {
    int u = 0, x = 1, b = 2;
    bool subtracted = false;
    for (;;) {
      int side = ask(x, u, b);
      if (!side)
        return {u, x};
      if (side > 0) {
        swap(u, b);
        subtracted = false;
      }
      if (!subtracted) {
        int y = place(u, x, b);
        u = x;
        x = y;
        subtracted = true;
        continue;
      }
      // On this history the short arm stayed shorter. The anchor
      // already exists, and b is farther than twice the short length.
      int z = x, y = place(u, x, b), depth = 1;
      for (;;) {
        int cmp = ask(u, y, b, 2);
        if (!cmp)
          return recover(u, z, depth - 1);
        if (cmp > 0)
          break;
        // x was made by the preceding subtraction. It and every
        // later trailing scale are disposable helper roles.
        int next = place(u, y, b, -1, false, z);
        z = y;
        y = next;
        ++depth;
      }
      int sign = ask(y, z, b);
      if (!sign)
        return recover(u, z, depth - 1);
      // The only point inside (u,y) is z. We just excluded it.
      bool reuse = cap == 4 && u >= 3 && b >= 3;
      int r = place(b, y, u, reuse ? -1 : z, false, reuse ? z : -1);
      if (reuse)
        z = place(u, y, r, -1, true);
      int lo = sign < 0 ? u : z, hi = sign < 0 ? z : y;
      for (int j = depth - 1; j > 0; --j) {
        int cmp = ask(r, lo, hi);
        if (!cmp)
          return recover(lo, r, j - 1);
        int m = place(lo, hi, r, -1, true);
        if (cmp < 0)
          hi = m;
        else
          lo = m;
      }
      u = lo;
      x = r;
      b = hi;
      subtracted = false;
    }
  }

public:
  explicit Bisect(Trace trace = {}) : trace(trace) {}
  Charge measure(Integer a, Integer b, int cap, Integer *answer = nullptr) {
    if ((cap != 4 && cap != 5) || a < 1 || b < 1)
      throw invalid_argument("invalid bisection workload");
    if constexpr (is_same_v<Integer, int>) {
      if (a > 16384 || b > 16384)
        throw invalid_argument("use a wider drawing");
    }
    point[0] = -a;
    point[2] = b;
    auto [i, j] = run(cap);
    trace.finish(i, j);
    if (abs(point[i] - point[j]) != gcd(a, b) || cost.c > cap)
      throw logic_error("wrong result");
    if (answer)
      *answer = abs(point[i] - point[j]);
    return cost;
  }
};
} // namespace gcd_cost
