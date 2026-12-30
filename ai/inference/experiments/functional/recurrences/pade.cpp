// Exact exclusion of short affine recurrences for a finite list.
// Polynomial remainders are over F_2. Compile with AVX-512 and VPCLMULQDQ.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <immintrin.h>
#include <iostream>
#include <random>
#include <vector>

using Word = uint64_t;
using Head = __uint128_t;
using Poly = std::vector<Word>;
using namespace std;

int degree(Word a) { return int(bit_width(a)) - 1; }
int degree(Head a) {
  return (a >> 64) ? 64 + degree(Word(a >> 64)) : degree(Word(a));
}
int degree(const Poly &a, int top) {
  int i = top / 64;
  while (i >= 0 && !a[i])
    --i;
  return i < 0 ? -1 : 64 * i + degree(a[i]);
}

void subtract_shift(Poly &a, const Poly &b, int shift, int n) {
  int q = shift / 64, s = shift % 64;
  for (int i = q; i <= n / 64; ++i) {
    a[i] ^= b[i - q] << s;
    if (s && i > q)
      a[i] ^= b[i - q - 1] >> (64 - s);
  }
}

Head leading(const Poly &a, int top) {
  int i = top / 64, s = 63 - top % 64;
  Head v = (Head(a[i]) << 64);
  if (i)
    v |= a[i - 1];
  v <<= s;
  if (s && i > 1)
    v |= a[i - 2] >> (64 - s);
  return v;
}

// Transform two polynomials by a matrix of four multipliers of degree <=63.
// Each 128-bit lane contains one 64-bit word of each input. Its high 64 output
// bits contribute to the next word.
void transform(Poly &a, Poly &b, int top, Word p, Word q, Word r, Word s) {
  __m512i left = _mm512_set_epi64(q, p, q, p, q, p, q, p);
  __m512i right = _mm512_set_epi64(s, r, s, r, s, r, s, r);
  __m512i prev_a = _mm512_setzero_si512(), prev_b = prev_a;
  const auto slide = _mm512_set_epi64(14, 13, 12, 11, 10, 9, 8, 7);
  for (int i = 0; i <= top / 64; i += 8) {
    auto x = _mm512_loadu_si512(&a[i]), y = _mm512_loadu_si512(&b[i]);
    auto even = _mm512_unpacklo_epi64(x, y), odd = _mm512_unpackhi_epi64(x, y);
    auto produce = [&](auto factors, auto &prev, Poly &out) {
      auto apply = [&](auto z) {
        return _mm512_clmulepi64_epi128(z, factors, 0x00) ^
               _mm512_clmulepi64_epi128(z, factors, 0x11);
      };
      auto e = apply(even), o = apply(odd);
      auto lo = _mm512_unpacklo_epi64(e, o), hi = _mm512_unpackhi_epi64(e, o);
      _mm512_storeu_si512(&out[i],
                          lo ^ _mm512_permutex2var_epi64(prev, slide, hi));
      prev = hi;
    };
    produce(left, prev_a, a);
    produce(right, prev_b, b);
  }
}

// Return degree of last remainder of degree at least floor(m/2), starting
// from x^m and the polynomial b. A zero polynomial has degree -1.
int crossing(Poly b, int m, bool batch = true) {
  int k = m / 2;
  Poly a(b.size());
  a[m / 64] = Word(1) << (m % 64);
  int da = m, db = degree(b, m);
  while (min(da, db) >= k) {
    int top = max(da, db);
    if (!batch || abs(da - db) > 63) {
      if (da >= db)
        subtract_shift(a, b, da - db, top);
      else
        subtract_shift(b, a, db - da, top);
    } else {
      Head x = leading(a, top), y = leading(b, top);
      Word p = 1, q = 0, r = 0, s = 1;
      int used = 0;
      // After shifts totalling 'used', the top 128-used bits remain exact.
      while (true) {
        int dx = degree(x), dy = degree(y);
        int shift = abs(dx - dy);
        if (min(dx, dy) < used || used + shift > 63 ||
            top - 127 + min(dx, dy) < k)
          break;
        if (dx >= dy) {
          x ^= y << shift;
          p ^= r << shift;
          q ^= s << shift;
        } else {
          y ^= x << shift;
          r ^= p << shift;
          s ^= q << shift;
        }
        used += shift;
      }
      transform(a, b, top, p, q, r, s);
    }
    da = degree(a, top);
    db = degree(b, top);
    assert(da + db < 2 * top);
  }
  return max(da, db);
}

int main(int argc, char **argv) {
  mt19937_64 rng(8153);
  for (int m = 2; m < 4000; m += 7) {
    Poly b((m / 512 + 1) * 8);
    for (int i = 0; i < m; ++i)
      if (rng() % 2)
        b[i / 64] |= Word(1) << (i % 64);
    assert(crossing(b, m) == crossing(b, m, false));
  }
  cout << "file,differences,previous_degree,minimum_order" << endl;
  for (int f = 1; f < argc; ++f) {
    ifstream input(argv[f], ios::binary);
    char header[10];
    input.read(header, 10);
    assert(input && string(header, 4) == "SR01" && header[8] == 16 &&
           header[9] == 4);
    int n = 0;
    for (int j = 7; j >= 4; --j)
      n = 256 * n + (unsigned char)header[j];
    assert(n >= 3 && n <= 6119);
    int m = n * (n - 1) / 2 - 1;
    Poly diff((m / 512 + 1) * 8);
    int old = 0, c = 0;
    for (int i = 0; i <= m; ++i) {
      if (i % 2 == 0)
        c = input.get();
      assert(c >= 0);
      int bit = (c >> (4 * (i % 2))) & 1;
      if (i > 0 && bit != old)
        diff[(i - 1) / 64] |= Word(1) << ((i - 1) % 64);
      old = bit;
    }
    int d = crossing(diff, m);
    cout << argv[f] << ',' << m << ',' << d << ',' << m - d << endl;
  }
}
