// Recover shared XORs of products from a table of four-bit values.
// Restricted to the two study file shapes and the synthetic controls below.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>

using U = uint32_t;
using B = uint8_t;
using Bytes = std::vector<B>;
using Terms = std::vector<U>;
constexpr U n = 6119, m = n * (n - 1) / 2, full = 1u << 16;
enum Layout : B { Forward, Backward, Ends, LeftGap, GapRight };
constexpr const char *names[] = {"forward", "backward", "ends", "leftgap",
                                 "gapright"};
void check(bool ok) {
  if (!ok)
    throw std::runtime_error("failed verification");
}

U addr(Layout mode, U a, U b, U i) {
  U gap = b - a - 1, right = n - 1 - b;
  switch (mode) {
  case Forward:
    return i;
  case Backward:
    return m - 1 - i;
  case Ends:
    return (a << 13) | right;
  case LeftGap:
    return (a << 13) | gap;
  case GapRight:
    return (gap << 13) | right;
  }
  throw std::runtime_error("bad address mode");
}
bool valid(Layout mode, U x) {
  return mode <= Backward ? x < m : (x >> 13) + (x & 8191) < n - 1;
}
U extent(Layout mode) { return mode <= Backward ? 1 << 25 : 1 << 26; }
template <class F> void visit(Layout mode, F f) {
  U i = 0;
  for (U a = 0; a < n; ++a)
    for (U b = a + 1; b < n; ++b, ++i)
      f(i, addr(mode, a, b, i));
}

Bytes load(const char *path) {
  std::ifstream in(path, std::ios::binary);
  Bytes p((m + 1) / 2 + 10);
  check(bool(in.read(reinterpret_cast<char *>(p.data()), p.size())));
  check(in.peek() == EOF &&
        std::equal(p.begin(), p.begin() + 10,
                   Bytes{'S', 'R', '0', '1', B(n & 255), B(n >> 8), 0, 0, 16, 4}
                       .begin()));
  Bytes y(m);
  for (U i = 0; i < m; ++i)
    y[i] = (p[10 + i / 2] >> (4 * (i % 2))) & 15;
  return y;
}

// Subset sums over XOR. The same transform takes coefficients to values.
template <class T> void transform(std::vector<T> &a) {
  for (U d = 1; d < a.size(); d *= 2)
    for (U i = 0; i < a.size(); i += 2 * d)
      for (U j = 0; j < d; ++j)
        a[i + d + j] ^= a[i + j];
}

struct Bounds {
  U terms = 0, degree = 0, minbit = m, mindegree = 26, anycode = 0;
};
// The input contains one-hot vectors, one bit per rank. Count monomials
// required by every balanced way to label one bit of the 16 rank codes.
Bounds analyze(Layout mode, const Bytes &y) {
  std::vector<uint16_t> all(extent(mode));
  visit(mode, [&](U i, U key) { all[key] = 1u << y[i]; });
  transform(all);
  std::vector<int> hist(27 * full);
  constexpr U codes[] = {0xaaaa, 0xcccc, 0xf0f0, 0xff00};
  Bounds result;
  visit(mode, [&](U, U key) {
    U w = all[key], d = std::popcount(key);
    hist[d * full + w]++;
    if ((std::popcount(w & codes[0]) | std::popcount(w & codes[1]) |
         std::popcount(w & codes[2]) | std::popcount(w & codes[3])) &
        1) {
      result.terms++;
      result.degree = std::max(result.degree, d);
    }
  });
  // Under a permutation of the codes the number of weight-k subsets
  // whose labels XOR to a nonzero value stays fixed. Even allowing an
  // arbitrary choice of that many least frequent subsets gives this cost.
  std::array<std::vector<U>, 17> by_weight;
  std::array<U, 17> required{};
  for (U w = 0; w < full; ++w) {
    U k = std::popcount(w), freq = 0, label = 0;
    for (U d = 0; d <= 26; ++d)
      freq += hist[d * full + w];
    for (U x = 0; x < 16; ++x)
      if ((w >> x) & 1)
        label ^= x;
    by_weight[k].push_back(freq);
    required[k] += label != 0;
  }
  for (U k = 0; k <= 16; ++k) {
    auto &f = by_weight[k];
    std::sort(f.begin(), f.end());
    for (U j = 0; j < required[k]; ++j)
      result.anycode += f[j];
  }
  check(result.anycode <= result.terms);
  std::vector<U> count(full), degree(full);
  for (U d = 0; d <= 26; ++d) {
    int *f = hist.data() + d * full;
    // Walsh sums: for each label mask, even count minus odd count.
    for (U step = 1; step < full; step *= 2)
      for (U i = 0; i < full; i += step * 2)
        for (U j = i; j < i + step; ++j) {
          int x = f[j], z = f[j + step];
          f[j] = x + z;
          f[j + step] = x - z;
        }
    for (U mask = 0; mask < full; ++mask) {
      U hits = (f[0] - f[mask]) / 2;
      count[mask] += hits;
      if (hits)
        degree[mask] = d;
    }
  }
  for (U mask = 0; mask < full; ++mask)
    if (std::popcount(mask) == 8) {
      result.minbit = std::min(result.minbit, count[mask]);
      result.mindegree = std::min(result.mindegree, degree[mask]);
    }
  return result;
}

// Each 32-bit term holds its input mask and four-bit XOR contribution.
void subtract_terms(Bytes &values, const Terms &terms) {
  if (terms.empty())
    return;
  Bytes f(values.size());
  for (U t : terms)
    f[t >> 4] ^= t & 15;
  transform(f);
  for (U i = 0; i < f.size(); ++i)
    values[i] ^= f[i];
}

void masks(Layout mode, int degree, U low, U prefix, Terms &list) {
  if (!degree) {
    if (valid(mode, prefix))
      list.push_back(prefix);
    return;
  }
  for (U bit = low; bit < extent(mode); bit *= 2)
    masks(mode, degree - 1, bit * 2, prefix | bit, list);
}
Terms recover(Layout mode, const Bytes &y, int maxdegree) {
  Bytes z(extent(mode));
  visit(mode, [&](U i, U key) { z[key] = y[i]; });
  std::mt19937 rng(1981);
  Terms terms;
  for (int d = maxdegree; d >= 0; --d) {
    Terms tests, found;
    masks(mode, d, 1, 0, tests);
    for (U t : tests) {
      // Vote over parallel cubes, including the cube at the origin.
      std::array<U, 16> freq{};
      U tried = 0;
      for (U j = 0; j < 4096 && tried < 257; ++j) {
        U origin = j ? rng() & (extent(mode) - 1) & ~t : 0;
        if (!valid(mode, origin | t))
          continue;
        ++tried;
        U v = z[origin];
        for (U x = t; x; x = (x - 1) & t)
          v ^= z[origin | x];
        ++freq[v];
      }
      U best = std::max_element(freq.begin(), freq.end()) - freq.begin();
      if (best && (d == 0 || freq[best] * 2 > tried))
        found.push_back((t << 4) | best);
    }
    if (d)
      subtract_terms(z, found);
    terms.insert(terms.end(), found.begin(), found.end());
  }
  return terms;
}

void put(Bytes &v, U x) {
  for (int j = 0; j < 4; j++)
    v.push_back(x >> (8 * j));
}
U get(const Bytes &v, U i) {
  U x = 0;
  for (int j = 0; j < 4; ++j)
    x |= U(v.at(i + j)) << (8 * j);
  return x;
}
Bytes evaluate(Layout mode, const Terms &terms) {
  if (terms.empty())
    return Bytes(m);
  if (terms.size() == 1 && (terms[0] >> 4) == 0)
    return Bytes(m, terms[0] & 15);
  Bytes y(m);
  visit(mode, [&](U i, U key) {
    U v = 0;
    for (U term : terms)
      if (((term >> 4) & ~key) == 0)
        v ^= term;
    y[i] = v & 15;
  });
  return y;
}

size_t trial(Layout mode, const Terms &terms, const Bytes &y, U &miss) {
  Bytes data = {'B', 'X', '0', '1', B(mode)};
  put(data, n);
  put(data, terms.size());
  for (U t : terms)
    put(data, t);
  Bytes z = evaluate(mode, terms);
  Bytes residual((m + 1) / 2);
  miss = 0;
  for (U i = 0; i < m; ++i) {
    U delta = z[i] ^ y[i];
    if (delta)
      ++miss;
    residual[i / 2] |= delta << (4 * (i % 2));
  }
  size_t start = data.size();
  if (miss) {
    data.resize(start + ZSTD_compressBound(residual.size()));
    size_t len = ZSTD_compress(data.data() + start, data.size() - start,
                               residual.data(), residual.size(), 5);
    check(!ZSTD_isError(len));
    data.resize(start + len);
  }
  // Decode a fresh representation, and verify every entry.
  check(get(data, 5) == n);
  Terms decoded;
  for (U i = 0; i < get(data, 9); ++i)
    decoded.push_back(get(data, 13 + 4 * i));
  Bytes out = evaluate(Layout(data.at(4)), decoded);
  size_t pos = 13 + 4 * decoded.size();
  if (pos < data.size()) {
    Bytes r((m + 1) / 2);
    check(ZSTD_decompress(r.data(), r.size(), data.data() + pos,
                          data.size() - pos) == r.size());
    for (U i = 0; i < m; ++i)
      out[i] ^= (r[i / 2] >> (4 * (i % 2))) & 15;
  }
  check(out == y);
  return data.size();
}

Terms reference;
void study(const std::string &name, const Bytes &y) {
  U miss;
  auto base = trial(Forward, {}, y, miss);
  for (Layout mode : {Forward, Backward, Ends, LeftGap, GapRight}) {
    Bounds b = analyze(mode, y);
    for (int d : {1, 2, 3}) {
      Terms t = recover(mode, y, d);
      auto bytes = trial(mode, t, y, miss);
      if (mode == LeftGap && d == 3) {
        if (name == "cubic") {
          check(!miss);
          reference = t;
        }
        if (name == "noisy")
          check(t == reference);
      }
      std::cout << name << "," << names[mode] << "," << b.terms << ","
                << b.degree << "," << b.anycode << "," << b.minbit << ","
                << b.mindegree << "," << d << "," << t.size() << "," << miss
                << "," << base << "," << bytes << std::endl;
    }
  }
}

int main(int argc, char **argv) {
  if (argc != 3)
    return 2;
  std::cout << "input,layout,exact_terms,exact_degree,any_code_bound,min_bit_"
               "terms,min_bit_"
               "degree,search_degree,terms,errors,base_bytes,bytes\n";
  study("graph", load(argv[1]));
  Bytes y = load(argv[2]);
  study("vectors", y);
  std::mt19937 rng(8128);
  for (U k = m; k > 1; --k)
    std::swap(y[k - 1], y[rng() % k]);
  study("shuffled", y);
  visit(LeftGap, [&](U i, U key) {
    U x = key >> 13, g = key & 8191;
    y[i] = 5 ^ (x & 15) ^ ((g >> 4) & 15) ^ ((x >> 6) & g & 15) ^
           ((g >> 8) & (x >> 2) & (g >> 2) & 15);
  });
  study("cubic", y);
  visit(LeftGap, [&](U i, U key) {
    if (!key || rng() % 1000 == 0)
      y[i] ^= 1 + rng() % 15;
  });
  study("noisy", y);
}
