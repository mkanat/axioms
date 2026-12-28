// Generate primitive ordered lines up to reflection. See more_decisions.md.
// With -fopenmp the callback must be safe to invoke concurrently.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <numeric>
#include <stdexcept>
#include <vector>
#if defined(__AVX512BW__)
#include <immintrin.h>
#endif
namespace line_generation {
template <int M, class Callback> struct Distinct {
  static_assert(6 <= M && M <= 10);
  static constexpr int G = (M + 1) * M * (M - 1) * (M - 2) / 24,
                       H = (G + 63) / 64;
  struct Eq {
    int i, j, k, l;
  };
  struct Bits {
    uint64_t x[H];
    void set(int j) { x[j / 64] |= 1ull << (j % 64); }
    template <class F> void visit(int first, F f) const {
      for (int i = first / 64; i < H; i++) {
        uint64_t u = x[i];
        if (i == first / 64)
          u &= (~0ull) << (first % 64);
        while (u) {
          int r = 64 * i + __builtin_ctzll(u);
          f(r);
          u &= u - 1;
        }
      }
    }
  };
  // Signs of every equation, the primitive coordinates, and the support
  // in the initial cone. In the unequal end-gap branch the last support
  // bit means a positive excess of the final gap over the first gap.
  struct Ray {
    Bits pos, neg;
    std::array<int, M> t;
    unsigned support;
    int eval(Eq e) const { return t[e.i] + t[e.l] - t[e.j] - t[e.k]; }
  };
  Eq eq[G];
#if defined(__AVX512BW__)
  struct alignas(64) Batch {
    int16_t i[32], j[32], k[32], l[32];
  };
  Batch batches[(G + 31) / 32]{};
#endif
  Callback &cb;
  int maxmid;
  Bits midpoint{};
  void emit(const std::array<int, M> &t) const {
    if (maxmid >= 0) {
      int total = 0;
      for (int j = 1; j < M - 1; j++) {
        int i = j - 1, k = j + 1;
        while (i >= 0 && k < M) {
          int q = t[i] + t[k] - 2 * t[j];
          if (!q && ++total > maxmid)
            return;
          i -= q >= 0;
          k += q <= 0;
        }
      }
    }
    cb(t);
  }
  void eval(Ray &r) const {
#if defined(__AVX512BW__)
    alignas(64) int16_t t[32]{};
    for (int i = 0; i < M; i++)
      t[i] = int16_t(r.t[i]);
    __m512i x = _mm512_load_si512(t);
    for (int a = 0; a < (G + 31) / 32; a++) {
      auto &e = batches[a];
      auto get = [&](auto p) {
        return _mm512_permutexvar_epi16(_mm512_load_si512(p), x);
      };
      auto u = _mm512_sub_epi16(get(e.j), get(e.i));
      auto v = _mm512_sub_epi16(get(e.l), get(e.k));
      r.pos.x[a / 2] |= uint64_t(_mm512_cmpgt_epi16_mask(v, u))
                        << (32 * (a % 2));
      r.neg.x[a / 2] |= uint64_t(_mm512_cmpgt_epi16_mask(u, v))
                        << (32 * (a % 2));
    }
#else
    for (int a = 0; a < G; a++) {
      int q = r.eval(eq[a]);
      if (q > 0)
        r.pos.set(a);
      else if (q < 0)
        r.neg.set(a);
    }
#endif
  }
  explicit Distinct(Callback &callback, int maxmidpoints)
      : cb(callback), maxmid(maxmidpoints) {
    int n = 0;
    for (int l = 2; l < M; l++)
      for (int i = 0; i < l; i++)
        for (int j = i + 1; j < l; j++)
          for (int k = j; k < l; k++) {
            eq[n] = {i, j, k, l};
            if (j == k)
              midpoint.set(n);
            n++;
          }
#if defined(__AVX512BW__)
    for (int a = 0; a < G; a++) {
      auto &e = batches[a / 32];
      e.i[a % 32] = int16_t(eq[a].i);
      e.j[a % 32] = int16_t(eq[a].j);
      e.k[a % 32] = int16_t(eq[a].k);
      e.l[a % 32] = int16_t(eq[a].l);
    }
#endif
  }
  // At most choose(9,4) rays, each given by d-1 independent zero coordinates.
  static constexpr int maxR = 128;
  struct Cone {
    int nr = 0;
    const Ray *ray[maxR];
    Bits cross;
  };
  bool enough(const Cone &x, int first, int need) const {
    for (int i = first / 64; i < H; i++) {
      uint64_t u = x.cross.x[i];
      if (i == first / 64)
        u &= (~0ull) << (first % 64);
      need -= __builtin_popcountll(u);
      if (need <= 0)
        return true;
    }
    return false;
  }
  // Any three rays of a pointed three-dimensional cone form a basis.
  // Try the last two cuts directly and check their greedy ordering.
  void terminal3(const Cone &x, int first) const {
    const Ray &A = *x.ray[0], &B = *x.ray[1], &C = *x.ray[2];
    struct V {
      int i, a, b, c;
    };
    V cand[G];
    int n = 0;
    x.cross.visit(first, [&](int i) {
      cand[n++] = {i, A.eval(eq[i]), B.eval(eq[i]), C.eval(eq[i])};
    });
    for (int j = 0; j < n - 1; j++) {
      auto u = cand[j];
      for (int h = j + 1; h < n; h++) {
        auto v = cand[h];
        int a = u.b * v.c - u.c * v.b;
        int b = u.c * v.a - u.a * v.c;
        int c = u.a * v.b - u.b * v.a;
        if (x.nr == 3) {
          if (!((a > 0 && b > 0 && c > 0) || (a < 0 && b < 0 && c < 0)))
            continue;
        } else if (!(a | b | c))
          continue;
        auto eval = [&](int i) { return a * A.t[i] + b * B.t[i] + c * C.t[i]; };
        int end = eval(M - 1);
        if (end < 0) {
          a = -a;
          b = -b;
          c = -c;
          end = -end;
        }
        if (eval(1) + eval(M - 2) > end)
          continue;
        std::array<int, M> t;
        t[0] = 0;
        bool ok = true;
        for (int i = 1; i < M; i++) {
          t[i] = eval(i);
          if (x.nr != 3 && t[i] <= t[i - 1]) {
            ok = false;
            break;
          }
        }
        if (!ok)
          continue;
        if (x.nr != 3) {
          bool strict = false;
          for (int i = 0; i < x.nr; i++)
            strict |= bool(x.ray[i]->support & (1u << (M - 1)));
          if (strict && t[1] + t[M - 2] == end)
            continue;
        }
        for (int i = 1; i < M; i++) {
          int d = t[i] + t[M - 1 - i];
          if (d != end) {
            ok = d < end;
            break;
          }
        }
        if (!ok)
          continue;
        for (int q = 0; q <= v.i / 64 && ok; q++) {
          uint64_t mask = x.cross.x[q];
          if (q == v.i / 64)
            mask &= (1ull << (v.i % 64)) - 1;
          while (mask) {
            int id = q * 64 + __builtin_ctzll(mask);
            mask &= mask - 1;
            auto e = eq[id];
            if (t[e.i] + t[e.l] != t[e.j] + t[e.k] || id == u.i)
              continue;
            if (id < u.i) {
              ok = false;
              break;
            }
            int d = A.eval(e), f = B.eval(e), g = C.eval(e);
            if (u.a * f != u.b * d || u.a * g != u.c * d ||
                u.b * g != u.c * f) {
              ok = false;
              break;
            }
          }
        }
        if (!ok)
          continue;
        int g = 0;
        for (int i = 1; i < M && g != 1; i++)
          g = std::gcd(g, t[i]);
        if (g > 1)
          for (int &v : t)
            v /= g;
        emit(t);
      }
    }
  }
  struct Job {
    std::vector<Ray> ray;
    Bits cross;
    int d, first;
  };
  void walk(const Cone &x, int d, int first, std::vector<Job> *pending) const {
    if (!enough(x, first, d - 1))
      return;
    if (pending && d <= std::max(3, M - 3)) {
      auto &job = pending->emplace_back();
      job.cross = x.cross;
      job.d = d;
      job.first = first;
      job.ray.reserve(x.nr);
      for (int k = 0; k < x.nr; k++)
        job.ray.push_back(*x.ray[k]);
      return;
    }
    if (d == 3) {
      terminal3(x, first);
      return;
    }
    int n = x.nr;
    x.cross.visit(first, [&](int r) {
      Cone y;
      int a[maxR], b[maxR], pa[maxR], pb[maxR], na = 0, nb = 0;
      for (int i = 0; i < n; i++) {
        int v = x.ray[i]->eval(eq[r]);
        if (v > 0) {
          pa[na] = v;
          a[na++] = i;
        } else if (v < 0) {
          pb[nb] = -v;
          b[nb++] = i;
        } else
          y.ray[y.nr++] = x.ray[i];
      }
      Ray add[maxR];
      int added = 0;
      for (int i = 0; i < na; i++)
        for (int j = 0; j < nb; j++) {
          auto &A = *x.ray[a[i]], &B = *x.ray[b[j]];
          // Two rays are adjacent exactly when their combined support
          // contains no third ray. A simplicial cone needs no such check.
          unsigned supp = A.support | B.support;
          bool ok = true;
          if (n != d)
            for (int k = 0; k < n; k++)
              if (k != a[i] && k != b[j] && !(x.ray[k]->support & ~supp)) {
                ok = false;
                break;
              }
          if (!ok)
            continue;
          if (y.nr == maxR)
            throw std::logic_error("rays");
          Ray &R = add[added++];
          y.ray[y.nr++] = &R;
          R.support = supp;
          int g = 0;
          for (int k = 0; k < M; k++) {
            R.t[k] = pb[j] * A.t[k] + pa[i] * B.t[k];
            if (g != 1)
              g = std::gcd(R.t[k], g);
          }
          if (g > 1)
            for (int &v : R.t)
              v /= g;
          R.pos = {};
          R.neg = {};
          eval(R);
        }
      if (y.nr < d - 1)
        throw std::logic_error("rank");
      int mids = 0;
      for (int j = 0; j < H; j++) {
        uint64_t p = 0, m = 0;
        for (int i = 0; i < y.nr; i++) {
          p |= y.ray[i]->pos.x[j];
          m |= y.ray[i]->neg.x[j];
        }
        y.cross.x[j] = p & m;
        if (maxmid >= 0 && maxmid < 4)
          mids += __builtin_popcountll(midpoint.x[j] & ~(p | m));
        // A newly implied earlier equation would have been selected first.
        auto newzero = x.cross.x[j] & ~(p | m);
        if (j < r / 64 && newzero)
          return;
        if (j == r / 64 && (newzero & ((1ull << (r % 64)) - 1)))
          return;
      }
      if (maxmid >= 0 && mids > maxmid)
        return;
      walk(y, d - 1, r + 1, pending);
    });
  }
  void run() const {
    std::array<Ray, M - 1> init{};
    Cone c;
    c.cross = {};
    for (int i = 1; i < M; i++) {
      auto &r = init[i - 1];
      for (int j = i; j < M; j++)
        r.t[j] = 1;
      r.support = 1u << i;
      eval(r);
      c.ray[c.nr++] = &r;
    }
    std::vector<Job> jobs;
    auto pending = &jobs;
    // Orient with the first gap at most the last. Process equal
    // gaps first, then add the ray for the positive gap excess.
    auto &r = init[0];
    r.t.back()++;
    r.pos = {};
    r.neg = {};
    eval(r);
    for (int d = M - 2; d < M; d++) {
      c.nr = d;
      for (int j = 0; j < H; j++) {
        uint64_t p = 0, m = 0;
        for (int i = 0; i < d; i++) {
          p |= c.ray[i]->pos.x[j];
          m |= c.ray[i]->neg.x[j];
        }
        c.cross.x[j] = p & m;
      }
      walk(c, d, 0, pending);
    }

#ifdef _OPENMP
#pragma omp parallel for schedule(dynamic, 1) if (jobs.size() > 1)
#endif
    for (int a = 0; a < int(jobs.size()); a++) {
      auto &job = jobs[a];
      Cone s;
      s.nr = int(job.ray.size());
      s.cross = job.cross;
      for (int i = 0; i < s.nr; i++)
        s.ray[i] = &job.ray[i];
      walk(s, job.d, job.first, nullptr);
    }
  }
};
} // namespace line_generation
template <int M, class Callback>
void sorted_distinct_lines(Callback &&callback, int maxmidpoints = -1) {
  line_generation::Distinct<M, Callback>{callback, maxmidpoints}.run();
}
// Emit lines with one repeated label position, then with all distinct
// positions. The optional limits count midpoint triples at three distinct
// positions, with multiplicity. A negative value disables each filter.
template <int N, class Callback>
void sorted_sparse_lines(Callback &&callback, int maxdistinct = N,
                         int maxduplicate = 2) {
  static_assert(N >= 7 && N <= 10);
  sorted_distinct_lines<N - 1>(
      [&](const std::array<int, N - 1> &t) {
        std::array<int, N - 1> extra{};
        int mids = 0;
        for (int j = 1; j < N - 2; j++)
          for (int a = 0; a < j; a++)
            for (int b = j + 1; b < N - 1; b++)
              if (t[a] + t[b] == 2 * t[j]) {
                ++mids;
                ++extra[a];
                ++extra[j];
                ++extra[b];
              }
        bool sym = true;
        for (int i = 0; i < N - 1; i++)
          if (t[i] + t[N - 2 - i] != t.back())
            sym = false;
        for (int k = 0; k < N - 1; k++) {
          if (sym && 2 * k > N - 2)
            continue;
          if (maxduplicate >= 0 && mids + extra[k] > maxduplicate)
            continue;
          std::array<int, N> z{};
          for (int i = 0; i < N; i++)
            z[i] = t[i - (i > k)];
          callback(z);
        }
      },
      maxduplicate);
  sorted_distinct_lines<N>(callback, maxdistinct);
}
