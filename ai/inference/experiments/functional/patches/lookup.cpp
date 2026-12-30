// Exact direct access experiments for the ordinal fitter's semantic checkpoint.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <immintrin.h>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U = uint32_t;
using B = vector<uint8_t>;
constexpr U N = 6119, M = N * (N - 1) / 2;
static_assert(endian::native == endian::little);
struct Pair {
  U a, b;
  U index() const { return a * (2 * N - a - 1) / 2 + b - a - 1; }
};
U rank_at(const B &b, U p) { return (b[10 + p / 2] >> (4 * (p % 2))) & 15; }
template <class T> T get(const uint8_t *p) {
  T t;
  memcpy(&t, p, sizeof(t));
  return t;
}
void put(B &out, U v) {
  out.push_back(v);
  out.push_back(v >> 8);
}
struct Guess {
  int r, delta;
};
template <int K> struct Fit {
  vector<int8_t> x;
  array<int, N> bias, adjust;
  array<int, 16> cut;
  Fit(const char *path, int scale) : x(N * K) {
    ifstream f(path, ios::binary);
    f.exceptions(ios::badbit | ios::failbit);
    auto load = [&]() {
      float a;
      f.read((char *)&a, 4);
      return a;
    };
    for (auto &a : x)
      a = clamp(int(round(scale * load())), -127, 127);
    for (U i = 0; i < N; i++) {
      bias[i] = int(round(load() * scale * scale));
      adjust[i] = bias[i];
      for (int j = 0; j < K; j++)
        adjust[i] -= 128 * x[i * K + j];
    }
    for (int j = 0; j < 15; j++)
      cut[j] = int(round(load() * scale * scale));
    cut[15] = -100000000;
  }
  Guess guess(Pair p) const {
    __m512i sum = _mm512_setzero_si512();
    for (int j = 0; j + 64 <= K; j += 64) {
      auto a = _mm512_loadu_si512(x.data() + K * p.a + j);
      auto b = _mm512_loadu_si512(x.data() + K * p.b + j);
      sum = _mm512_dpbusd_epi32(sum,
                                _mm512_xor_si512(a, _mm512_set1_epi8(-128)), b);
    }
    if constexpr (K % 64 == 32) {
      auto a =
          _mm512_maskz_loadu_epi8(0xffffffffu, x.data() + K * p.a + K - 32);
      auto b =
          _mm512_maskz_loadu_epi8(0xffffffffu, x.data() + K * p.b + K - 32);
      sum = _mm512_dpbusd_epi32(sum,
                                _mm512_xor_si512(a, _mm512_set1_epi8(-128)), b);
    }
    int score = bias[p.a] + adjust[p.b] + _mm512_reduce_add_epi32(sum);
    int r = popcount(_mm512_cmpgt_epi32_mask(_mm512_loadu_si512(cut.data()),
                                             _mm512_set1_epi32(score)));
    int upper = r ? cut[r - 1] - score : 100000000, lower = score - cut[r];
    return {r, upper < lower ? -1 : 1};
  }
  size_t bytes() const { return 26 + x.size() + 4 * (N * 2 + 16); }
};
enum Mode { Packed, Offsets, Mask, Elias };
constexpr U Group = 1024;
struct Patches {
  vector<U> directory;
  B body;
  template <Mode m> void add(const vector<U> &misses, const vector<U> &other) {
    directory.push_back(body.size());
    if constexpr (m == Offsets) {
      for (U v : misses)
        put(body, v);
      return;
    }
    if constexpr (m == Mask) {
      auto start = body.size();
      body.resize(start + 128);
      for (U v : misses) {
        U i = v >> 4;
        body[start + i / 8] |= 1 << (i % 8);
      }
    } else {
      // Store the upper six bits as runs of ones terminated by a zero per
      // bucket.
      U n = misses.size();
      put(body, n);
      U start = body.size(), count = (64 + n + 7) / 8;
      body.resize(start + count + (n + 1) / 2);
      for (U j = 0; j < n; j++) {
        U i = misses[j] >> 4, pos = j + i / 16;
        body[start + pos / 8] |= 1 << (pos % 8);
        body[start + count + j / 2] |= (i & 15) << (4 * (j % 2));
      }
    }
    for (U v : other)
      put(body, v);
  }
  size_t bytes() const { return 4 * directory.size() + body.size(); }
  void finish() {
    directory.push_back(body.size());
    body.resize(body.size() + 8);
  }
  static int lookup(const uint8_t *ptr, const uint8_t *end, U i) {
    U l = 0, h = (end - ptr) / 2;
    while (l < h) {
      U mid = (l + h) / 2;
      U v = get<uint16_t>(ptr + 2 * mid);
      if ((v >> 4) == i)
        return v & 15;
      if ((v >> 4) < i)
        l = mid + 1;
      else
        h = mid;
    }
    return -1;
  }
  // Return number of ones preceding the t-th zero, with zero for t=0.
  static U prefix(const uint8_t *ptr, U t) {
    if (!t)
      return 0;
    U base = 0;
    for (;; ptr += 8) {
      auto zeros = ~get<uint64_t>(ptr);
      U z = popcount(zeros);
      if (t <= z)
        return base + countr_zero(_pdep_u64(uint64_t(1) << (t - 1), zeros)) +
               1 - t;
      base += 64 - z;
      t -= z;
    }
  }
  template <Mode m> int search(U p) const {
    U block = p / Group, i = p % Group;
    const auto *ptr = body.data() + directory[block];
    const auto *end = body.data() + directory[block + 1];
    if constexpr (m == Offsets)
      return lookup(ptr, end, i);
    if constexpr (m == Mask) {
      if (!(ptr[i / 8] & (1u << (i % 8))))
        return -1;
      ptr += 128;
    } else {
      U n = get<uint16_t>(ptr);
      ptr += 2;
      auto low = ptr + (n + 64 + 7) / 8;
      U l = prefix(ptr, i / 16), h = prefix(ptr, i / 16 + 1);
      for (;; l++) {
        if (l == h)
          return -1;
        if (((low[l / 2] >> (4 * (l % 2))) & 15) == (i & 15))
          break;
      }
      ptr = low + (n + 1) / 2;
    }
    int v = lookup(ptr, end, i);
    return v < 0 ? -2 : v;
  }
};
using Clock = chrono::steady_clock;
template <Mode m, int K>
void run(const B &raw, const Fit<K> &model, const Patches &index,
         const vector<Pair> &pairs, B &out) {
  for (U j = 0; j < pairs.size(); j++) {
    auto q = pairs[j];
    U p = q.index();
    if constexpr (m == Packed)
      out[j] = rank_at(raw, p);
    else {
      int patch = index.search<m>(p);
      if (patch >= 0)
        out[j] = patch;
      else {
        auto [r, d] = model.guess(q);
        out[j] = r + (patch == -2 ? d : 0);
      }
    }
  }
}
template <int K> void test(const B &raw, const char *path, int scale) {
  Fit<K> model(path, scale);
  Patches idx[4];
  vector<U> misses, other;
  U wrong = 0, far = 0;
  for (U a = 0; a < N; a++)
    for (U b = a + 1; b < N; b++) {
      Pair q{a, b};
      U p = q.index();
      auto [r, d] = model.guess(q);
      int rank = rank_at(raw, p);
      if (r != rank) {
        U v = (p % Group) * 16 + rank;
        misses.push_back(v);
        wrong++;
        if (r + d != rank) {
          other.push_back(v);
          far++;
        }
      }
      if (p % Group == Group - 1 || p + 1 == M) {
        idx[Offsets].add<Offsets>(misses, other);
        idx[Mask].add<Mask>(misses, other);
        idx[Elias].add<Elias>(misses, other);
        misses.clear();
        other.clear();
      }
    }
  for (int j = 1; j <= 3; j++)
    idx[j].finish();
  decltype(&run<Packed, K>) calls[] = {run<Packed, K>, run<Offsets, K>,
                                       run<Mask, K>, run<Elias, K>};
  const char *names[] = {"packed", "offsets", "mask", "elias"};
  for (int j = 0; j < 4; j++)
    cerr << K << ' ' << scale << ' ' << wrong << ' ' << far << ' ' << names[j]
         << ' ' << (j ? model.bytes() + idx[j].bytes() : raw.size()) << '\n';
  constexpr U Q = 1 << 16;
  vector<Pair> pairs;
  pairs.reserve(Q);
  B ref(Q), out(Q);
  auto verify = [&]() {
    calls[0](raw, model, idx[0], pairs, ref);
    for (int j = 1; j < 4; j++) {
      calls[j](raw, model, idx[j], pairs, out);
      if (!equal(out.begin(), out.begin() + pairs.size(), ref.begin()))
        throw runtime_error("wrong answer");
    }
    pairs.clear();
  };
  for (U i = 0; i < N; i++)
    for (U j = i + 1; j < N; j++) {
      pairs.push_back({i, j});
      if (pairs.size() == Q)
        verify();
    }
  verify();
  mt19937 rng(729);
  uniform_int_distribution<U> word(0, N - 1);
  vector<Pair> warm;
  warm.reserve(Q);
  array<int, 4> order{0, 1, 2, 3};
  array<B, 4> timed{B(Q), B(Q), B(Q), B(Q)};
  for (int t = 0; t <= 24; t++) {
    while (pairs.size() < Q) {
      U a = word(rng), b = word(rng);
      if (a != b)
        pairs.push_back({min(a, b), max(a, b)});
    }
    warm.clear();
    while (warm.size() < Q) {
      U a = word(rng), b = word(rng);
      if (a != b)
        warm.push_back({min(a, b), max(a, b)});
    }
    shuffle(order.begin(), order.end(), rng);
    for (int j : order) {
      calls[j](raw, model, idx[j], warm, out);
      auto start = Clock::now();
      calls[j](raw, model, idx[j], pairs, timed[j]);
      double ns =
          chrono::duration<double, nano>(Clock::now() - start).count() / Q;
      if (t)
        cout << K << ',' << scale << ',' << wrong << ',' << far << ','
             << names[j] << ','
             << (j ? model.bytes() + idx[j].bytes() : raw.size()) << ',' << t
             << ',' << ns << '\n';
    }
    for (int j = 1; j < 4; j++)
      if (timed[j] != timed[0])
        throw runtime_error("timed mismatch");
    pairs.clear();
  }
}
int main(int argc, char **argv) {
  if (argc != 6)
    return 1;
  ifstream file(argv[1], ios::binary);
  B data(10 + (M + 1) / 2);
  if (!file.read((char *)data.data(), data.size()))
    return 1;

  cout << "dimensions,scale,errors,far,method,bytes,trial,ns\n";
  for (int scale : {32, 64}) {
    test<192>(data, argv[2], scale);
    test<256>(data, argv[3], scale);
    test<288>(data, argv[4], scale);
    test<384>(data, argv[5], scale);
  }
}
