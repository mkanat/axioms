// Exhaustive test of the best possible inference from k simple Collection
// answers. See more_decisions.md. Compile with -std=c++20 -O3 -march=native
// -fopenmp.
#include "center_lines.hpp"
#include <algorithm>
#include <array>
#include <atomic>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <omp.h>
#include <stdexcept>
#include <type_traits>
#include <vector>
#if defined(__AVX512F__)
#include <immintrin.h>
#endif

#ifndef DECISIONS
#define DECISIONS 5
#endif
#ifndef LIMIT
#define LIMIT (DECISIONS < 7 ? 8 : 9)
#endif

namespace {
using namespace std;
constexpr int K = DECISIONS, N = K + 2, L = LIMIT;
constexpr int Tests = N * (N - 1) * (N - 2) / 6, Marks = N * (N + 1) / 2;
static_assert(5 <= K && K <= 8 && Tests < 128 && K < L);
static_assert(L <= N + 1 || (K == 7 && L == 11));
static_assert(sizeof(int) == 4 && sizeof(unsigned) == 4);
using Line = array<int, N>;

// Each participant contributes twice its mark. Equal indices mean
// an individual. An arm is the difference of two participants.
struct Pair {
  int i, j;
  int operator()(const Line &x) const { return x[i] + x[j]; }
};
struct Row {
  Pair p, q;
  int operator()(const Line &x) const { return p(x) - q(x); }
};
struct Arm {
  Row a;
  array<Row, 2 * Marks> menu;
  int count = 0;
};

// For the independent first arms, d is the absolute determinant and
// y[i] is dual to arm i up to the common factor d. A frame includes
// the normalized last column x and is also used after switches.
struct Matrix {
  int d = 1;
  array<Line, K> y;
};
struct Frame {
  Matrix mat;
  Line x;
};
struct Counts {
  long long centers = 0, bases = 0, singles = 0, corners = 0, residuals = 0;
  array<long long, K + 1> visits{};
  void operator+=(const Counts &other) {
    centers += other.centers;
    bases += other.bases;
    singles += other.singles;
    corners += other.corners;
    residuals += other.residuals;
    for (int i = 0; i <= K; ++i)
      visits[i] += other.visits[i];
  }
};

// One bit per unordered triple, in lexicographic order.
using Bits = conditional_t<(Tests <= 64), uint64_t, __uint128_t>;
int weight(Bits w) {
  int result = popcount(uint64_t(w));
  if constexpr (Tests > 64)
    result += popcount(uint64_t(__uint128_t(w) >> 64));
  return result;
}
constexpr auto ignored = [] {
  array<Bits, N - 1> bits{};
  int u = 0;
  for (int i = 0; i < N; ++i)
    for (int j = i + 1; j < N; ++j)
      for (int k = j + 1; k < N; ++k, ++u) {
        if (i + 1 == j)
          bits[i] |= Bits(1) << u;
        if (j + 1 == k)
          bits[j] |= Bits(1) << u;
      }
  return bits;
}();

// For ordinary triples losses is the middle judgment. "extra" only
// promises that at least one judgment in a triple is lost. If the order
// reverses at a pair, charge each containing triple exactly once here.
struct Evidence {
  Bits losses = 0, extra = 0;
  int reversal = -1;
  int count() const {
    if (reversal < 0)
      return weight(losses | extra);
    return (N - 2) + weight((losses | extra) & ~ignored[reversal]);
  }
  bool add(Evidence o) {
    if (o.reversal >= 0) {
      if (reversal >= 0 && reversal != o.reversal)
        return false;
      reversal = o.reversal;
    }
    losses |= o.losses;
    extra |= o.extra;
    return count() < L;
  }
};

struct Option {
  Row b;
  Evidence evidence;
};
struct List {
  int size = 0;
  array<Option, 2 * Marks> entries;
};
// Every numerator is a multiple of d. Remove its power of two, then
// divide exactly by the odd part via multiplication in uint32_t.
// The recovered signed result fits by the minor bounds.
struct Divider {
  unsigned shift, recip;
  explicit Divider(unsigned d) : shift(countr_zero(d)), recip(1) {
    unsigned odd = d >> shift;
    for (int i = 0; i < 5; ++i)
      recip *= 2u - odd * recip;
  }
};
const auto divisors = [] {
  array<array<unsigned, 2>, (1 << (2 * K)) + 1> t{};
  for (unsigned i = 1; i < t.size(); ++i) {
    Divider d(i);
    t[i] = {d.shift, d.recip};
  }
  return t;
}();
// The square matrix uses x[0] = 0, x[N-1] = 1. Store columns of its
// inverse multiplied by the absolute determinant. The update is exact.
void update(Line &result, const Line &x, int d, const Line &y, int b,
            int denom) {
#ifdef CHECK
  // Each switched row is a sum of at most four incidence rows.
  constexpr int bound = 1 << (2 * K);
  if (denom <= 0 || denom > bound || d <= 0 || d > bound)
    throw logic_error("determinant bound");
#endif
  auto [shift, recip] = divisors[denom];
  for (int h = 0; h < N; ++h) {
    int64_t a = int64_t(d) * x[h] - int64_t(b) * y[h];
    result[h] = int32_t(uint32_t(a >> shift) * recip);
#ifdef CHECK
    if (int64_t(result[h]) * denom != a || abs(int64_t(result[h])) > bound)
      throw logic_error("cofactor update");
#endif
  }
}

// The following tests apply if even one reversed pair would take the
// number of misses up to L. A new zero gap must then be the active
// factor itself. Store the only possible matching gap and midpoint.
struct Trial {
  Row b;
  int gap[2];
  Bits mid;
};
struct Menu {
  int count = 0;
  array<Trial, 2 * Marks> trial;
  void insert(Row a, Row b) {
    Trial t{b, {-1, -1}, 0};
    for (int s : {-1, 1}) {
      int prefix = 0, pos = 0, neg = 0, last = -1;
      Line v{};
      for (int i = 0; i < N; ++i) {
        Line e{};
        e[i] = 1;
        v[i] = a(e) + s * b(e);
        prefix += v[i];
        if (prefix)
          last = i;
        pos += prefix > 0;
        neg += prefix < 0;
      }
      if (!pos || !neg) {
        if (pos + neg != 1)
          return;
        t.gap[(s + 1) / 2] = last;
      } else {
        int u = 0;
        for (int i = 0; i < N; ++i)
          for (int j = i + 1; j < N; ++j)
            for (int k = j + 1; k < N; ++k, ++u)
              if (v[i] && v[i] == v[k] && v[j] == -2 * v[i]) {
                int h = 0;
                for (int d : v)
                  h += d != 0;
                if (h == 3)
                  t.mid |= Bits(1) << u;
              }
      }
    }
    trial[count++] = t;
  }
};
const auto marks = [] {
  array<Pair, Marks> out{};
  int l = 0;
  for (int i = 0; i < N; ++i)
    for (int j = i; j < N; ++j)
      out[l++] = {i, j};
  return out;
}();
array<array<Menu, Marks>, Marks> menus;
void init_menus() {
  for (int i = 0; i < Marks; ++i)
    for (int j = i + 1; j < Marks; ++j) {
      Row a{marks[i], marks[j]};
      for (int r = 0; r < Marks; ++r)
        if (r != i && r != j)
          for (auto p : {marks[i], marks[j]})
            menus[i][j].insert(a, {p, marks[r]});
    }
}

// All middle judgments on a line are signs of linear forms. Evaluate
// 16 at once on AVX-512, with an equivalent scalar path elsewhere.
constexpr int Blocks = (Tests + 15) / 16;
struct alignas(64) Values {
  array<int, 16 * Blocks> data;
  void eval(const Line &x) {
#if defined(__AVX512F__)
    struct alignas(64) Lanes {
      int a[16], b[16], c[16];
    };
    static constexpr auto positions = [] {
      array<Lanes, Blocks> p{};
      int u = 0;
      for (int i = 0; i < N; ++i)
        for (int j = i + 1; j < N; ++j)
          for (int k = j + 1; k < N; ++k, ++u) {
            auto &block = p[u / 16];
            block.a[u % 16] = i;
            block.b[u % 16] = j;
            block.c[u % 16] = k;
          }
      return p;
    }();
    auto v = _mm512_maskz_loadu_epi32((1U << N) - 1, x.data());
    for (int i = 0; i < Blocks; ++i) {
      auto &b = positions[i];
      auto pick = [&](auto a) {
        return _mm512_maskz_permutexvar_epi32(0xffff, _mm512_load_si512(a), v);
      };
      auto s = _mm512_add_epi32(pick(b.a), pick(b.c));
      auto h = pick(b.b);
      _mm512_store_si512(&data[16 * i],
                         _mm512_sub_epi32(s, _mm512_add_epi32(h, h)));
    }
#else
    int u = 0;
    for (int i = 0; i < N; ++i)
      for (int j = i + 1; j < N; ++j)
        for (int k = j + 1; k < N; ++k)
          data[u++] = x[i] + x[k] - 2 * x[j];
#endif
  }

  // All values for a center are at most 2 * 2^K in magnitude. The
  // comparison line has entries bounded by 4^K, so products fit in int.
  Bits opposite(const Values &center) const {
    Bits result = 0;
#if defined(__AVX512F__)
    // The unused lanes of both value arrays evaluate to zero.
    for (int j = 0; j < Blocks; ++j) {
      auto a = _mm512_load_si512(&data[16 * j]);
      auto b = _mm512_load_si512(&center.data[16 * j]);
      auto p = _mm512_mullo_epi32(a, b);
      result |= Bits(_mm512_cmplt_epi32_mask(p, _mm512_setzero_si512()))
                << (16 * j);
    }
#else
    for (int j = 0; j < Tests; ++j)
      if (data[j] * center.data[j] < 0)
        result |= Bits(1) << j;
#endif
    return result;
  }
};

// A strict crossing or a touch at either endpoint. The caller removes
// touches explained by a proportional switched row and retains old ties.
Bits crossed(const Values &z, const Values &y, int d, int by, int bz) {
  Bits result = 0;
#if defined(__AVX512F__)
  auto scale = _mm512_set1_epi32(d), a = _mm512_set1_epi32(by),
       b = _mm512_set1_epi32(bz);
  for (int u = 0; u < Blocks; ++u) {
    auto g = _mm512_load_si512(&z.data[16 * u]);
    auto h = _mm512_load_si512(&y.data[16 * u]);
    auto p =
        _mm512_sub_epi32(_mm512_mullo_epi32(g, a), _mm512_mullo_epi32(h, b));
    auto q = _mm512_mullo_epi32(_mm512_abs_epi32(g), scale);
    result |= Bits(_mm512_cmpge_epi32_mask(_mm512_abs_epi32(p), q)) << (16 * u);
  }
  result &= (Bits(1) << Tests) - 1;
#else
  for (int i = 0; i < Tests; ++i)
    if (abs(z.data[i] * by - y.data[i] * bz) >= d * abs(z.data[i]))
      result |= Bits(1) << i;
#endif
  return result;
}
// Extreme slopes of the successive gaps suffice to test their signs.
struct Bound {
  int dz, dy, idx;
  bool valid(int d, int by, int bz, const Trial &t) const {
    int slope = dz * by - dy * bz;
    int max = d * dz;
    if (abs(slope) != max)
      return abs(slope) < max;
    return idx >= 0 && t.gap[slope < 0] == idx;
  }
};
struct Range {
  Bound lo, hi;
  Range(const Line &z, const Line &y) : lo{z[1], y[1], 0}, hi(lo) {
    for (int j = 1; j < N - 1; ++j) {
      Bound b{z[j + 1] - z[j], y[j + 1] - y[j], j};
      int p = b.dy * lo.dz - b.dz * lo.dy;
      int q = b.dy * hi.dz - b.dz * hi.dy;
      if (p < 0)
        lo = b;
      else if (!p)
        lo.idx = -1;
      if (q > 0)
        hi = b;
      else if (!q)
        hi.idx = -1;
    }
  }
};

void extend(Matrix &m, const Matrix &old, const Row &a, int depth, int p,
            int s) {
  auto &pivot = old.y[p];
  auto [shift, recip] = divisors[old.d];
  for (int j = 0; j < K; ++j) {
    if (j == depth)
      continue;
    auto &v = old.y[j == p ? depth : j];
    int w = s * a(v);
    m.y[j][0] = m.y[j][N - 1] = 0;
    for (int i = 1; i < N - 1; ++i) {
      int numerator = m.d * v[i] - w * pivot[i];
      m.y[j][i] = int32_t(uint32_t(numerator >> shift) * recip);
#ifdef CHECK
      if (m.y[j][i] * old.d != numerator)
        throw logic_error("invalid division");
#endif
    }
  }
}
struct Proof {
  Counts counts;
  Line z;
  Values midZ;
  Evidence base;
  array<Arm, Marks * 2> arms;
  int nr;
  array<const Arm *, K> rows;
  array<List, K> choices;
  array<Row, K> picked;
  array<int, K> order;
  array<Frame, (2 << K)> states;
  // Check a line obtained by switching some arms and leaving the rest
  // at the center. Any inversion must be the one exceptional pair.
  bool accepts(const Line &x, Evidence &e) const {
    int bad = 0;
    for (int i = 0; i < N - 1; ++i)
      bad |= (x[i] > x[i + 1]) << i;
    if (bad) {
      if (bad & (bad - 1))
        return false;
      int i = countr_zero(unsigned(bad));
      if ((e.reversal >= 0 && e.reversal != i) || (i && x[i - 1] > x[i + 1]) ||
          (i + 2 < N && x[i] > x[i + 2]))
        return false;
      e.reversal = i;
    }
    Values actual;
    actual.eval(x);
    e.losses |= actual.opposite(midZ);
    return e.count() < L;
  }
  // Try both boundary values of this parameter. In the child frames
  // only the columns for arms that still need switching will be read.
  bool switches(const Frame &f, int r, const Row &b, int depth, Evidence &e,
                Frame *next) const {
    auto &y = f.mat.y[r];
    int by = b(y), bx = b(f.x), d = f.mat.d;
    if (abs(by) >= d)
      return false;
    for (int s : {-1, 1}) {
      int dn = d + s * by;
      Line x;
      update(x, f.x, dn, y, s * bx, d);
      if (!accepts(x, e))
        return false;
      if (next) {
        next->mat.d = dn;
        next->x = x;
        for (int j = depth + 1; j < K; ++j) {
          int col = order[j];
          auto &v = f.mat.y[col];
          update(next->mat.y[col], v, dn, y, s * b(v), d);
        }
        ++next;
      }
    }
    return true;
  }

  // An edge equal at an axis endpoint requires the switched row itself,
  // unless this comparison is already among the losses.
  static constexpr auto triples = [] {
    array<array<Bits, N>, N> t{};
    int q = 0;
    for (int a = 0; a < N; ++a)
      for (int b = a + 1; b < N; ++b)
        for (int c = b + 1; c < N; ++c, ++q) {
          t[a][b] |= Bits(1) << q;
          t[a][c] |= Bits(1) << q;
          t[b][c] |= Bits(1) << q;
        }
    return t;
  }();
  static bool multiple(Row a, Row b, int s, int l, int r, int middle = -1) {
    int w = 0;
    for (int i = 0; i < N; ++i) {
      Line unit{};
      unit[i] = 1;
      int v = a(unit) + s * b(unit);
      if (i == l)
        w = v;
      if (v !=
          w * ((i == l) + (i == r) * (middle < 0 ? -1 : 1) - 2 * (i == middle)))
        return false;
    }
    return true;
  }
  bool single(const Line &x, Row axis, Row b, int s, Evidence &e) const {
    int rev = 0, eq = 0;
    for (int j = 0; j < N - 1; ++j) {
      rev |= (x[j] > x[j + 1]) << j;
      eq |= (x[j] == x[j + 1]) << j;
    }
    if (rev) {
      if (rev & (rev - 1))
        return false;
      int i = countr_zero(unsigned(rev));
      if ((e.reversal >= 0 && e.reversal != i) || (i && x[i - 1] > x[i + 1]) ||
          (i + 2 < N && x[i] > x[i + 2]))
        return false;
      e.reversal = i;
      if (e.count() >= L)
        return false;
    }
    if (eq || rev) {
      for (int i = 0; i < N; ++i)
        for (int j = i + 1; j < N; ++j)
          if (x[i] == x[j]) {
            if (multiple(axis, b, s, i, j))
              continue;
            Bits mask = triples[i][j];
            for (int k = 0; k < N; ++k)
              if (k != i && k != j && x[k] == x[i])
                mask &= ~triples[min(i, k)][max(i, k)];
            e.extra |= mask;
            if (e.count() >= L)
              return false;
          }
    }
    int u = 0;
    for (int i = 0; i < N; ++i)
      for (int j = i + 1; j < N; ++j)
        for (int k = j + 1; k < N; ++k, ++u) {
          int g = x[i] + x[k] - 2 * x[j];
          if ((g > 0 && midZ.data[u] < 0) || (g < 0 && midZ.data[u] > 0) ||
              (!g && x[i] != x[k] && midZ.data[u] &&
               !multiple(axis, b, s, i, k, j)))
            e.losses |= Bits(1) << u;
        }
    return e.count() < L;
  }
  bool possible(const Line &y, int d, Row a, Row b, Evidence &e) const {
    int by = b(y), bz = b(z);
    if (abs(by) >= d)
      return false;
    if (!bz)
      return true;
    for (int s : {-1, 1}) {
      Line x;
      for (int j = 0; j < N; ++j)
        x[j] = (d + s * by) * z[j] - (s * bz) * y[j];
      if (!single(x, a, b, s, e))
        return false;
    }
    return true;
  }

  bool ordered;
  array<const Menu *, 2 * Marks> fastMenus;
  // Small exact cache for the single-direction tests on this center.
  // A collision is a miss. We compare the entire key before reusing.
  static constexpr int CacheBits = 9, CacheSize = 1 << CacheBits;
  struct Entry {
    long long stamp = 0;
    int row, d, size;
    Line y;
    array<Option, 2> values;
  };
  array<Entry, CacheSize> cache;
  bool screen(const Arm &arm, const Line &y, int d, List &opts) {
    int row = int(&arm - arms.data());
    unsigned h = (unsigned(row) * 99u) ^ unsigned(d);
    for (int j = 1; j < N - 1; ++j)
      h += unsigned(y[j]) * unsigned(j * j * j * 2 + j + 3);
    auto &entry = cache[(h * 2654435769U) >> (32 - CacheBits)];
    if (entry.stamp == counts.centers && entry.d == d && entry.row == row &&
        entry.y == y) {
      opts.size = entry.size;
      for (int j = 0; j < entry.size; ++j)
        opts.entries[j] = entry.values[j];
      return opts.size != 0;
    }
    auto ok = evaluate(arm, y, d, opts);
    if (opts.size <= 2) {
      entry.stamp = counts.centers;
      entry.row = row;
      entry.d = d;
      entry.y = y;
      entry.size = opts.size;
      for (int j = 0; j < opts.size; ++j)
        entry.values[j] = opts.entries[j];
    }
    return ok;
  }
  bool evaluate(const Arm &arm, const Line &y, int d, List &opts) const {
    opts.size = 0;
    if (!ordered) {
      for (int j = 0; j < arm.count; ++j) {
        auto &b = arm.menu[j];
        auto e = base;
        if (possible(y, d, arm.a, b, e))
          opts.entries[opts.size++] = {b, e};
      }
      return opts.size > 0;
    }
    const auto &m = *fastMenus[&arm - arms.data()];
    Range bounds(z, y);
    Values midY;
    bool ready = false;
    for (int j = 0; j < m.count; ++j) {
      auto &t = m.trial[j];
      int by = t.b(y);
      if (abs(by) >= d)
        continue;
      int bz = t.b(z);
      Evidence e = base;
      if (bz) {
        if (!bounds.lo.valid(d, by, bz, t) || !bounds.hi.valid(d, by, bz, t))
          continue;
        if (!ready) {
          midY.eval(y);
          ready = true;
        }
        e.losses |= crossed(midZ, midY, d, by, bz) & ~t.mid;
        if (weight(e.losses) >= L)
          continue;
      }
      opts.entries[opts.size++] = {t.b, e};
    }
    return opts.size > 0;
  }
  // Starting at the center, release each row whose second arm is
  // nonzero on the span released so far.
  bool spanning() const {
    unsigned active = 0;
    for (int i = 0; i < K; ++i)
      if (picked[i](z))
        active |= 1U << i;
    unsigned todo = active;
    while (todo) {
      int j = countr_zero(todo);
      todo &= todo - 1;
      for (int i = 0; i < K; ++i)
        if (!(active & (1U << i)) && picked[i](states[1].mat.y[j])) {
          active |= 1U << i;
          todo |= 1U << i;
        }
    }
    return active + 1 == (1U << K);
  }

  // Test the two necessary conditions on each selected line.
  // At this stage count each judgment separately. Discard the less
  // specific "extra" bits. Start with a genuine vertex on which all
  // alternatives have equal marks, then run through every vertex.
  int contacts(Evidence e) {
    array<Bits, 3> lost{0, e.losses, 0};
    if (e.reversal >= 0) {
      lost[1] &= ~ignored[e.reversal];
      int u = 0;
      for (int a = 0; a < N; ++a)
        for (int b = a + 1; b < N; ++b)
          for (int c = b + 1; c < N; ++c, ++u) {
            if (b == e.reversal && b + 1 == c)
              lost[0] |= Bits(1) << u;
            if (a == e.reversal && a + 1 == b)
              lost[2] |= Bits(1) << u;
          }
    }
    int n = weight(lost[0]) + weight(lost[1]) + weight(lost[2]);
    // First try all differences of alternatives.
    unsigned start = 0;
    for (int i = 0; i < K; ++i)
      if (picked[i].p.i == rows[i]->a.q.i && picked[i].p.j == rows[i]->a.q.j)
        start |= 1U << i;
    for (unsigned r = 0; r < (1U << K); ++r) {
      unsigned corners = start ^ r;
      Frame old = states[1];
      array<int, K> signs;
      for (int i = 0; i < K; ++i) {
        Frame f;
        int s = signs[i] = corners & (1U << i) ? 1 : -1;
        auto &y = old.mat.y[i];
        auto &b = picked[i];
        int d = f.mat.d = old.mat.d + s * b(y);
        update(f.x, old.x, d, y, s * b(old.x), old.mat.d);
        for (int j = 0; j < K; ++j) {
          const Line &v = old.mat.y[j];
          update(f.mat.y[j], v, d, y, s * b(v), old.mat.d);
        }
        old = f;
      }
      auto &x = old.x;
      auto &y = old.mat.y;
      auto other = [&](int j, const Line &t) {
        return rows[j]->a(t) - signs[j] * picked[j](t);
      };
      unsigned act = 0;
      for (int i = 0; i < K; ++i)
        if (other(i, x))
          act |= 1U << i;
      auto fails = [&](int a, int b, int c) {
        bool pair = x[a] == x[c];
        if (pair && x[a] == x[b])
          return true;
        auto gap = [&](const Line &v) { return v[a] - v[c]; };
        auto mid = [&](const Line &v) { return v[a] + v[c] - 2 * v[b]; };
        if (!pair && mid(x))
          return false;
        unsigned mask = 0;
        for (int j = 0; j < K; ++j)
          if (pair ? gap(y[j]) : mid(y[j]))
            mask |= 1U << j;
        if (mask & ~act)
          return true;
        auto right = [&](const Line &v) { return pair ? mid(v) : gap(v); };
        for (unsigned bits = mask; bits; bits &= bits - 1) {
          int i = countr_zero(bits);
          for (unsigned rest = act & ~mask; rest; rest &= rest - 1) {
            int j = countr_zero(rest);
            if (int64_t(right(y[j])) * other(i, x) !=
                int64_t(other(i, y[j])) * right(x))
              return true;
          }
        }
        return false;
      };

      int u = 0;
      for (int a = 0; a < N; ++a)
        for (int b = a + 1; b < N; ++b)
          for (int c = b + 1; c < N; ++c, ++u) {
            auto check = [&](int idx, int p, int q, int t) {
              if (!(lost[idx] & (Bits(1) << u)) && fails(p, q, t)) {
                lost[idx] |= Bits(1) << u;
                ++n;
              }
            };
            check(0, b, a, c);
            check(1, a, b, c);
            check(2, a, c, b);
            if (n >= L)
              return n;
          }
    }
    return n;
  }
  void finish(Evidence e) {
    ++counts.corners;
    if (!spanning())
      return;
    int num = contacts(e);
    if (num >= L)
      return;
    ++counts.residuals;
#pragma omp critical(survivors)
    {
      printf("Residual %d\n", num);
      for (int i = 0; i < K; ++i) {
        Row a = rows[i]->a, b = picked[i];
        for (int s : {-1, 1}) {
          if (s == 1)
            printf(" |");
          for (int h = 0; h < N; ++h) {
            Line v{};
            v[h] = 1;
            printf(" %d", a(v) + s * b(v));
          }
        }
        printf("\n");
      }
      fflush(stdout);
    }
  }
  // A binary heap stores all sign choices for the first depth indices
  // of order. Siblings are the two choices for the last switch.
  void join(int depth, Evidence e) {
    ++counts.visits[depth];
    if (depth == K) {
      finish(e);
      return;
    }
    int r = order[depth];
    auto &list = choices[r];
    for (int j = 0; j < list.size; ++j) {
      auto &opt = list.entries[j];
      auto evidence = e;
      if (!evidence.add(opt.evidence))
        continue;
      bool ok = true;
      int end = 2 << depth;
      for (int h = 1 << depth; h < end; ++h)
        if (!switches(states[h], r, opt.b, depth, evidence,
                      depth + 1 < K ? &states[2 * h] : nullptr)) {
          ok = false;
          break;
        }
      if (ok) {
        picked[r] = opt.b;
        join(depth + 1, evidence);
      }
    }
  }

  // Screen each remaining row independently before combining choices.
  void basis(const Matrix &m, unsigned todo) {
    ++counts.bases;
    for (int i = K - 1; i >= 0; --i)
      if ((todo & (1U << i)) && !screen(*rows[i], m.y[i], m.d, choices[i]))
        return;
    Frame &start = states[1];
    start.mat = m;
    int scale = m.d / z.back();
    if (scale * z.back() != m.d)
      throw logic_error("nonprimitive center");
    for (int i = 0; i < N; ++i)
      start.x[i] = z[i] * scale;
    ++counts.singles;
    iota(order.begin(), order.end(), 0);
    sort(order.begin(), order.end(),
         [&](int i, int j) { return choices[i].size < choices[j].size; });
    join(0, base);
  }

  // Pick an initial basis and call the remaining rows extras. In any
  // other basis insert the first missing initial row, removing the first
  // extra with a nonzero coefficient. Each basis has a unique parent.
  array<const Arm *, 2 * Marks> extras;
  int extraSize;

  // An extra can be inserted by replacing an unmoved original row j.
  // To obtain this basis as the parent, it must be the first extra
  // occurring in its fundamental circuit. Slots below first still hold
  // original rows. All later insertions use strictly smaller slots.
  void exchange(int first, const Matrix &m, uint64_t allowed, unsigned todo) {
    uint64_t useful = 0;
    array<uint64_t, K> hit{};
    unsigned affected = 0;
    for (auto set = allowed; set; set &= set - 1) {
      int i = countr_zero(set);
      uint64_t bit = uint64_t(1) << i;
      auto &a = extras[i]->a;
      unsigned mask = 0;
      for (int j = 0; j < K; ++j) {
        if (a(m.y[j])) {
          mask |= 1U << j;
          hit[j] |= bit;
        }
      }
      if (mask & ((1U << first) - 1)) {
        useful |= bit;
        affected |= mask;
      }
    }
    // Any direction that cannot change in the entire subtree is
    // screened once. A failed test rejects the whole subtree.
    if (ordered && useful) {
      for (unsigned w = todo & ~affected; w; w &= w - 1) {
        int i = countr_zero(w);
        if (!screen(*rows[i], m.y[i], m.d, choices[i]))
          return;
      }
      todo &= affected;
    }
    basis(m, todo);
    for (int j = 0; j < first; ++j) {
      auto save = rows[j];
      for (uint64_t set = useful & hit[j]; set; set &= set - 1) {
        int i = countr_zero(set);
        rows[j] = extras[i];
        auto &a = rows[j]->a;
        int d = a(m.y[j]), s = d > 0 ? 1 : -1;
        Matrix next;
        next.d = s * d;
        for (int h = 0; h < N; ++h)
          next.y[j][h] = s * m.y[j][h];
        extend(next, m, a, j, j, s);
        // Replacing j by extra i blocks precisely the larger extras
        // with nonzero coefficient at j, in addition to previous blocks.
        auto below = (uint64_t(1) << i) - 1;
        exchange(j, next, j ? (useful & (below | ~hit[j])) : 0, todo);
      }
      rows[j] = save;
    }
  }

  // Select a greedy initial basis. The order only determines which
  // exchange tree is traversed.
  void root(Matrix m) {
    int depth = 0;
    extraSize = 0;
    for (int i = 0; i < nr; ++i) {
      auto &a = arms[i].a;
      int p = depth;
      while (p < K && !a(m.y[p]))
        ++p;
      if (p == K) {
        extras[extraSize++] = &arms[i];
        continue;
      }
      int d = a(m.y[p]), s = d > 0 ? 1 : -1;
      Matrix next;
      next.d = s * d;
      for (int h = 0; h < N; ++h)
        next.y[depth][h] = s * m.y[p][h];
      extend(next, m, a, depth, p, s);
      m = next;
      rows[depth++] = &arms[i];
    }
    if (depth != K)
      throw logic_error("center rank");
    if (extraSize >= 64)
      throw logic_error("too many arms");
    exchange(K, m, (1ULL << extraSize) - 1, (1U << K) - 1);
  }

  // Every equality of two marks is a possible first arm. Either can
  // be the judge. For the other alternative try every remaining mark.
  void center(const Line &line) {
    ++counts.centers;
    z = line;
    nr = 0;
    base = {};
    for (int i = 0; i < N - 1; ++i)
      if (z[i] == z[i + 1]) {
        if (base.reversal >= 0)
          throw logic_error("extra repeated label");
        base.reversal = i;
      }
    midZ.eval(z);
    for (int u = 0; u < Tests; ++u)
      if (!midZ.data[u])
        base.losses |= Bits(1) << u;
    if (base.count() >= L)
      return;

    ordered = base.reversal < 0;
    for (int i = 0; i < N - 1; ++i)
      if (K + weight(base.losses & ~ignored[i]) < L)
        ordered = false;
    for (int i = 0; i < Marks; ++i)
      for (int j = i + 1; j < Marks; ++j) {
        if (marks[i](z) != marks[j](z))
          continue;
        if (nr == int(arms.size()))
          throw logic_error("arm capacity");
        auto &arm = arms[nr++];
        arm.a = {marks[i], marks[j]};
        if (ordered) {
          fastMenus[nr - 1] = &menus[i][j];
          continue;
        }
        arm.count = 0;
        for (int r = 0; r < Marks; ++r)
          if (r != i && r != j) {
            arm.menu[arm.count++] = {marks[i], marks[r]};
            arm.menu[arm.count++] = {marks[j], marks[r]};
          }
      }
    Matrix initial{};
    for (int i = 0; i < K; ++i)
      initial.y[i][i + 1] = 1;
    root(initial);
  }
};
} // namespace

struct Batch {
  array<Line, 64> values;
  int count = 0;
};
int main() {
  double start = omp_get_wtime();
  init_menus();
  vector<Proof> workers(omp_get_max_threads());
  vector<Batch> batches(workers.size());
#ifdef PROGRESS
  atomic<size_t> completed = 0;
#endif
  auto process = [&](const Batch &batch) {
    auto &w = workers[omp_get_thread_num()];
    for (int i = 0; i < batch.count; ++i)
      w.center(batch.values[i]);
#ifdef PROGRESS
    auto n =
        completed.fetch_add(batch.count, memory_order_relaxed) + batch.count;
    if (n % (1 << 22) == 0)
      fprintf(stderr, "%zu centers processed in %.2fs\n", n,
              omp_get_wtime() - start);
#endif
  };
  // Balancing at the level of small batches prevents a single large
  // branch of the line generator from holding up the whole search.
  sorted_sparse_lines<N>(
      [&](const Line &x) {
        auto &b = batches[omp_get_thread_num()];
        b.values[b.count++] = x;
        if (b.count == int(b.values.size())) {
          Batch full = b;
          b.count = 0;
#pragma omp task firstprivate(full) shared(process)
          process(full);
        }
      },
      L - 1, L - 1 - K);
  // The parallel regions in the generator have completed all tasks.
  for (auto &batch : batches)
    process(batch);
  Counts c;
  for (auto &w : workers)
    c += w.counts;
  cerr << K << " decisions, limit " << L << ", " << c.centers << " centers, "
       << c.bases << " bases examined, " << c.singles << " singles, "
       << c.corners << " corners, " << c.residuals << " residuals. Prefixes";
  for (auto v : c.visits)
    cerr << " " << v;
  cerr << ". Time " << omp_get_wtime() - start << "s\n";
  return c.residuals != 0;
}
