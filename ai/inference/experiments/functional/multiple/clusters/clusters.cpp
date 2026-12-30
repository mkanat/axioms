// Experiment on trusted SR01 lists. Region labels, rules and errors are stored.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using B = uint8_t;
using Bytes = vector<B>;
using Table = vector<Bytes>;
using Ids = vector<int>;
using Hist = array<int, 16>;
void check(bool b) {
  if (!b)
    throw runtime_error("failed consistency check");
}
template <class V> int sizeOf(const V &x) { return (int)x.size(); }
int mode(const Hist &h) { return max_element(h.begin(), h.end()) - h.begin(); }
void append(Bytes &a, const Bytes &b) { a.insert(a.end(), b.begin(), b.end()); }
void put(Bytes &a, int v, int n) {
  for (int i = 0; i < n; i++)
    a.push_back(v >> (8 * i));
}
struct Reader {
  const Bytes &a;
  size_t p = 0;
  int get(int n = 1) {
    int v = 0;
    for (int i = 0; i < n; i++)
      v |= int(a.at(p++)) << (8 * i);
    return v;
  }
  Bytes take(size_t n) {
    check(p + n <= a.size());
    auto it = a.begin() + p;
    p += n;
    return Bytes(it, it + n);
  }
};
Bytes pack(const Bytes &a) {
  Bytes b((a.size() + 1) / 2);
  for (int i = 0; i < sizeOf(a); i++)
    b[i / 2] |= a[i] << (4 * (i % 2));
  return b;
}
Bytes unpack(const Bytes &a, int m) {
  check(sizeOf(a) == (m + 1) / 2);
  Bytes b(m);
  for (int i = 0; i < m; i++)
    b[i] = (a[i / 2] >> (4 * (i % 2))) & 15;
  return b;
}
Bytes compressBytes(const Bytes &a) {
  Bytes b(ZSTD_compressBound(a.size()));
  size_t n = ZSTD_compress(b.data(), b.size(), a.data(), a.size(), 2);
  check(!ZSTD_isError(n));
  b.resize(n);
  return b;
}
Bytes expand(const Bytes &a, int n) {
  Bytes b(n);
  check(ZSTD_decompress(b.data(), n, a.data(), a.size()) == b.size());
  return b;
}
Table load(const string &path) {
  ifstream f(path, ios::binary);
  Bytes raw(istreambuf_iterator<char>(f), {});
  Reader r{raw};
  check(r.take(4) == Bytes({'S', 'R', '0', '1'}));
  int n = r.get(4);
  check(n >= 120 && n <= 6119 && r.get() == 16 && r.get() == 4);
  int m = n * (n - 1) / 2;
  auto x = unpack(r.take((m + 1) / 2), m);
  check(r.p == raw.size());
  Table a(n, Bytes(n));
  int p = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
      a[i][j] = a[j][i] = x[p++];
  return a;
}

// Learn a noncontiguous partition using 128 shared reference columns.
Bytes groups(const Table &a, int k, bool equality) {
  constexpr int d = 128;
  using Row = array<int16_t, d>;
  int n = a.size();
  Bytes g(n);
  if (k == 1)
    return g;
  mt19937 rng(192);
  vector<Row> x(n), centers(k);
  for (int i = 0; i < n; i++)
    for (int j = 0; j < d; j++)
      x[i][j] = a[i][j * n / d];
  Ids best(n, 1 << 20);
  auto assign = [&](int h) {
    for (int i = 0; i < n; i++) {
      int delta = 0;
      if (equality) {
        for (int j = 0; j < d; j++)
          delta += x[i][j] != centers[h][j];
      } else {
        for (int j = 0; j < d; j++) {
          int r = x[i][j] - centers[h][j];
          delta += r * r;
        }
      }
      if (delta < best[i]) {
        best[i] = delta;
        g[i] = h;
      }
    }
  };
  for (int h = 0; h < k; h++) {
    long long t = 0;
    for (int v : best)
      t += equality ? 1LL * v * v : v;
    if (!t)
      break;
    long long z = ((uint64_t(rng()) << 32) | rng()) % t;
    int p = 0;
    while (true) {
      z -= equality ? 1LL * best[p] * best[p] : best[p];
      if (z < 0)
        break;
      ++p;
    }
    centers[h] = x[p];
    assign(h);
  }
  for (int iter = 0; iter < 5; iter++) {
    vector<array<Hist, d>> hist(k);
    Ids count(k);
    for (int i = 0; i < n; i++) {
      count[g[i]]++;
      for (int j = 0; j < d; j++)
        hist[g[i]][j][x[i][j]]++;
    }
    auto old = g;
    fill(best.begin(), best.end(), 1 << 20);
    for (int h = 0; h < k; h++) {
      if (!count[h])
        continue;
      for (int j = 0; j < d; j++) {
        auto &vals = hist[h][j];
        int sum = 0;
        for (int v = 0; v < 16; v++)
          sum += v * vals[v];
        centers[h][j] = equality ? mode(vals) : (sum + count[h] / 2) / count[h];
      }
      assign(h);
    }
    if (old == g)
      break;
  }
  return g;
}
vector<Ids> members(const Bytes &g, int k) {
  vector<Ids> m(k);
  for (int i = 0; i < sizeOf(g); i++)
    m[g[i]].push_back(i);
  return m;
}
struct Region {
  const Ids &rows;
  const Ids &cols;
  bool diag() const { return &rows == &cols; }
  int count() const {
    return diag() ? sizeOf(rows) * (sizeOf(rows) - 1) / 2
                  : sizeOf(rows) * sizeOf(cols);
  }
  template <class F> void each(F f) const {
    for (int i = 0; i < sizeOf(rows); i++)
      for (int j = diag() ? i + 1 : 0; j < sizeOf(cols); j++)
        f(i, j);
  }
};
enum Kind { constant, addition, exclusive, linear, kindCount };
const string names[] = {"constant", "sum", "xor", "line", "mixed"};
int cost(Kind t, const Region &r) {
  if (t == constant)
    return 1;
  if (t == linear)
    return 3;
  return (sizeOf(r.rows) + sizeOf(r.cols) + 1) / 2;
}
struct Rule {
  Kind type;
  Bytes x, y;
  int predict(const Region &r, int i, int j) const {
    if (type == constant)
      return x[0];
    if (type == addition)
      return (x[i] + y[j]) & 15;
    if (type == exclusive)
      return x[i] ^ y[j];
    int a = r.rows[i], b = r.cols[j];
    if (a > b)
      swap(a, b);
    return (a * x[0] + b * x[1] + x[2]) & 15;
  }
  Bytes serialize() const {
    Bytes tmp = x;
    append(tmp, y);
    return type == addition || type == exclusive ? pack(tmp) : tmp;
  }
};
Rule parse(Kind t, const Region &r, Reader &reader) {
  auto s = reader.take(cost(t, r));
  if (t == addition || t == exclusive) {
    auto z = unpack(s, r.rows.size() + r.cols.size());
    auto middle = z.begin() + r.rows.size();
    return {t, {z.begin(), middle}, {middle, z.end()}};
  }
  return {t, s, {}};
}
Rule additive(const Table &a, Region r, Kind t) {
  auto sub = [&](int x, int y) {
    return t == exclusive ? (x ^ y) : ((x - y) & 15);
  };
  int p = r.rows.size(), q = r.cols.size();
  Bytes x(p), y(q);
  for (int j = 0; j < q; j++)
    y[j] = a[r.rows[0]][r.cols[j]];
  auto update = [&](Bytes &u, const Bytes &v, const Ids &I, const Ids &J) {
    int samples = min(11, sizeOf(v));
    for (int i = 0; i < sizeOf(u); i++) {
      Hist h = {};
      for (int j = 0; j < samples; j++) {
        int z = (2 * j + 1) * sizeOf(v) / (2 * samples);
        if (I[i] != J[z])
          h[sub(a[I[i]][J[z]], v[z])]++;
      }
      u[i] = mode(h);
    }
  };
  update(x, y, r.rows, r.cols);
  update(y, x, r.cols, r.rows);
  update(x, y, r.rows, r.cols);
  return {t, x, y};
}
// Select from all 4096 affine formulas modulo 16 by sampling up to 64 pairs.
Rule affine(const Table &a, Region r) {
  array<array<int, 3>, 64> samples{};
  int m = min(r.count(), 64);
  mt19937 rng(r.count() + 985);
  for (int s = 0; s < m; s++) {
    int x, y;
    do {
      x = r.rows[rng() % r.rows.size()];
      y = r.cols[rng() % r.cols.size()];
    } while (x == y);
    if (x > y)
      swap(x, y);
    samples[s] = {x, y, a[x][y]};
  }
  int best = -1;
  Rule out{linear, {}, {}};
  for (int i = 0; i < 16; i++)
    for (int j = 0; j < 16; j++) {
      Hist h = {};
      for (int s = 0; s < m; s++) {
        auto [x, y, z] = samples[s];
        h[(z - x * i - y * j) & 15]++;
      }
      int b = mode(h);
      if (h[b] > best) {
        best = h[b];
        out.x = {B(i), B(j), B(b)};
      }
    }
  return out;
}
Bytes encodeError(const Bytes &residual) {
  if (all_of(residual.begin(), residual.end(), [](int v) { return v == 0; }))
    return {0};
  auto bits = pack(residual);
  auto compressed = compressBytes(residual);
  auto other = compressBytes(bits);
  bool useBits = other.size() < compressed.size();
  if (useBits)
    compressed.swap(other);
  Bytes out;
  if (compressed.size() + 4 < bits.size()) {
    out.push_back(useBits ? 3 : 2);
    put(out, compressed.size(), 4);
    append(out, compressed);
  } else {
    out.push_back(1);
    append(out, bits);
  }
  return out;
}
Bytes readError(Reader &reader, int n) {
  int kind = reader.get();
  if (kind == 0)
    return Bytes(n);
  if (kind == 1)
    return unpack(reader.take((n + 1) / 2), n);
  auto compressed = reader.take(reader.get(4));
  if (kind == 2)
    return expand(compressed, n);
  check(kind == 3);
  return unpack(expand(compressed, (n + 1) / 2), n);
}
struct Record {
  Bytes code;
  int switches = 0, labels = 0, parameters = 0, exceptions = 0;
  array<int, kindCount> uses{};
};
void verify(const Table &a, const Bytes &code) {
  Reader in{code};
  check(in.take(4) == Bytes({'M', 'C', '0', '1'}));
  int n = in.get(2), k = in.get(), which = in.get();
  check(n == sizeOf(a));
  Bytes groups(n);
  if (k > 1) {
    int width = countr_zero(unsigned(k));
    int bits = 0;
    for (int i = 0; i < n; i++) {
      groups[i] = (in.a[in.p + bits / 8] >> (bits % 8)) & (k - 1);
      if (bits % 8 + width > 8)
        groups[i] |=
            (int(in.a[in.p + bits / 8 + 1]) << (8 - bits % 8)) & (k - 1);
      bits += width;
    }
    in.p += (bits + 7) / 8;
  }
  auto list = members(groups, k);
  int seen = 0;
  for (int x = 0; x < k; x++)
    for (int y = x; y < k; y++) {
      Region r{list[x], list[y]};
      if (!r.count())
        continue;
      Kind t = Kind(which == kindCount ? in.get() : which);
      auto f = parse(t, r, in);
      auto err = readError(in, r.count());
      int h = 0;
      r.each([&](int i, int j) {
        int v = ((f.predict(r, i, j) + err[h++]) & 15);
        check(v == a[r.rows[i]][r.cols[j]]);
        ++seen;
      });
    }
  check(in.p == code.size() && seen == n * (n - 1) / 2);
}
void test(const string &path, const Table &a, int k, bool equality) {
  auto g = groups(a, k, equality);
  int n = sizeOf(a);
  auto m = members(g, k);
  array<Record, kindCount + 1> rec;
  Bytes labels;
  if (k > 1) {
    int width = countr_zero(unsigned(k));
    int bits = 0;
    labels.resize((width * n + 7) / 8);
    for (B v : g) {
      labels[bits / 8] |= v << (bits % 8);
      if (bits % 8 + width > 8)
        labels[bits / 8 + 1] |= v >> (8 - bits % 8);
      bits += width;
    }
  }
  for (int t = 0; t <= kindCount; t++) {
    auto &z = rec[t];
    z.code = {'M', 'C', '0', '1'};
    put(z.code, n, 2);
    z.code.push_back(k);
    z.code.push_back(t);
    if (k > 1) {
      append(z.code, labels);
    }
    z.labels = labels.size();
  }
  for (int h = 0; h < k; h++)
    for (int l = h; l < k; l++) {
      Region r{m[h], m[l]};
      if (!r.count())
        continue;
      Hist freq = {};
      r.each([&](int i, int j) { freq[a[r.rows[i]][r.cols[j]]]++; });
      array<Rule, kindCount> rules = {Rule{constant, {B(mode(freq))}, {}},
                                      additive(a, r, addition),
                                      additive(a, r, exclusive), affine(a, r)};
      array<Bytes, kindCount> encoded;
      array<int, kindCount> wrong{};
      int best = 0;
      for (int t = 0; t < kindCount; t++) {
        auto &f = rules[t];
        auto &bytes = encoded[t];
        Bytes err;
        err.reserve(r.count());
        r.each([&](int i, int j) {
          int e = (a[r.rows[i]][r.cols[j]] - f.predict(r, i, j)) & 15;
          err.push_back(e);
          wrong[t] += e != 0;
        });
        bytes = f.serialize();
        append(bytes, encodeError(err));
        if (bytes.size() < encoded[best].size())
          best = t;
      }
      for (int t = 0; t <= kindCount; t++) {
        auto &z = rec[t];
        int select = t == kindCount ? best : t;
        if (t == kindCount) {
          z.code.push_back(best);
          z.switches++;
        }
        z.parameters += cost(Kind(select), r);
        z.uses[select]++;
        z.exceptions += wrong[select];
        append(z.code, encoded[select]);
      }
    }
  for (int t = 0; t <= kindCount; t++) {
    auto &z = rec[t];
    verify(a, z.code);
    cout << path << ',' << k << ','
         << (k == 1     ? "all"
             : equality ? "matches"
                        : "distance")
         << ',' << names[t] << ',' << n << ',' << z.labels << ',' << z.switches
         << ',' << z.parameters << ',' << z.exceptions;
    for (auto v : z.uses)
      cout << ',' << v;
    cout << ',' << z.code.size() << endl;
  }
}
int main(int argc, char **argv) {
  cout << "input,k,grouping,method,n,label_bytes,rule_bytes,parameter_bytes,"
          "errors,constant,sum,xor,line,total_bytes"
       << endl;
  for (int i = 1; i < argc; i++) {
    auto a = load(argv[i]);
    test(argv[i], a, 1, true);
    for (int k : {2, 4, 16, 64}) {
      test(argv[i], a, k, true);
      test(argv[i], a, k, false);
    }
  }
}
