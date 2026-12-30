#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using U = uint8_t;
using Bytes = vector<U>;
using Gate = array<U, 17 * 17>;

struct Matrix {
  int n;
  Bytes d;
  Matrix(int n) : n(n), d(n * n) {}
  U &at(int a, int b) { return d[a * n + b]; }
};

Matrix load(const string &path) {
  ifstream file(path, ios::binary);
  Bytes v(istreambuf_iterator<char>(file), {});
  assert(v.size() == 9359021 &&
         memcmp(v.data(), "SR01\xe7\x17\0\0\x10\x04", 10) == 0);
  Matrix m(6119);
  int p = 0;
  for (int a = 0; a < m.n; a++)
    for (int b = a + 1; b < m.n; b++, p++)
      m.at(a, b) = m.at(b, a) = 1 + ((v[10 + p / 2] >> (4 * (p % 2))) & 15);
  return m;
}

// Four hub rows with arbitrary nonlinear interactions between non-hubs.
// Only the resulting matrix goes to the learner.
Matrix control() {
  mt19937 rng(78471);
  Matrix m(2048);
  vector<int> order(m.n);
  iota(order.begin(), order.end(), 0);
  shuffle(order.begin(), order.end(), rng);
  auto set = [&](int a, int b, U r) {
    m.at(order[a], order[b]) = m.at(order[b], order[a]) = r;
  };
  for (int a = 0; a < 4; a++)
    for (int b = a + 1; b < m.n; b++)
      set(a, b, b < 4 ? 16 : 1 + rng() % 7);
  for (int a = 4; a < m.n; a++)
    for (int b = a + 1; b < m.n; b++) {
      int best = 16;
      for (int h = 0; h < 4; h++)
        best = min(best,
                   8 + (m.at(order[h], order[a]) ^ m.at(order[h], order[b])));
      set(a, b, best);
    }
  return m;
}

using Bucket = array<vector<int>, 17>;

// Necessary for a minimum: this pair achieves the maximum recorded
// value among all pairs having the same two arguments to this gate.
bool possible(Matrix &m, const Bucket &groups, int a, int b, int h,
              bool minimum) {
  const int target = m.at(a, b);
  const auto &xs = groups[m.at(h, a)], &ys = groups[m.at(h, b)];
  int budget = 512;
  for (int i : xs)
    for (int j : ys) {
      if (i == j)
        continue;
      if (--budget == 0)
        return true;
      if (minimum ? m.at(i, j) > target : m.at(i, j) < target)
        return false;
    }
  return true;
}

void certificate(Matrix &m, const string &name, bool minimum) {
  vector<Bucket> groups(m.n);
  for (int h = 0; h < m.n; h++)
    for (int a = 0; a < m.n; a++)
      groups[h][m.at(h, a)].push_back(a);
  vector<bool> taken(m.n);
  int count = 0, tried = 0;
  auto forced = [&](int a, int b) {
    ++tried;
    for (int h = 0; h < m.n; h++)
      if (h != a && h != b && possible(m, groups[h], a, b, h, minimum))
        return false;
    return true;
  };
  vector<vector<int>> cliques;
  // Bounded deterministic subset. Each success has checked every column.
  for (int step = 0; step < 10; step++) {
    int target = minimum ? step + 1 : (name == "graph" ? 15 : 16) - step;
    for (int a = 0; a < m.n; a++)
      if (!taken[a]) {
        for (int b = a + 1; b < m.n; b++)
          if (!taken[b] && m.at(a, b) == target) {
            if (forced(a, b)) {
              taken[a] = taken[b] = true;
              cliques.push_back({a, b});
              ++count;
              break;
            }
            if (tried >= 40000)
              break;
          }
        if (tried >= 40000)
          break;
      }
    if (tried >= 40000)
      break;
  }
  int matching = count;
  for (int a = 0; a < m.n; a++)
    if (!taken[a])
      cliques.push_back({a});
  for (size_t cap : {1, 2, 4, 8, 16, 32, 64})
    for (auto &x : cliques)
      if (!x.empty() && x.size() <= cap) {
        for (auto &y : cliques)
          if (&x != &y && !y.empty() && y.size() <= cap) {
            if (tried > 70000)
              break;
            bool fits = true;
            for (int i : x) {
              for (int j : y)
                if (!forced(i, j)) {
                  fits = false;
                  break;
                }
              if (!fits)
                break;
            }
            if (fits) {
              x.insert(x.end(), y.begin(), y.end());
              y.clear();
              ++count;
              break;
            }
          }
      }
  cerr << name << "," << (minimum ? "min" : "max") << "," << tried << ","
       << matching << "," << count << "\n";
}

// All gates share one symmetric table in the constructive search.
int cell(int x, int y) { return min(x, y) * 17 + max(x, y); }
Gate learn(Matrix &m, const vector<int> &cols, bool minimum, bool robust) {
  array<array<uint32_t, 17>, 289> stats{};
  for (int h : cols)
    for (int a = 0; a < m.n; a++) {
      auto x = m.at(h, a);
      for (int b = a + 1; b < m.n; b++)
        stats[cell(x, m.at(h, b))][m.at(a, b)]++;
    }
  Gate g{};
  for (int x = 0; x <= 16; x++)
    for (int y = x; y <= 16; y++) {
      auto &f = stats[cell(x, y)];
      int total = accumulate(f.begin(), f.end(), 0);
      // Move inward from the required extreme when tolerating errors.
      int skip = robust ? total / (cols.size() + 1) : 0;
      int r = minimum ? 16 : 1;
      while (total && skip >= int(f[r])) {
        skip -= f[r];
        r += minimum ? -1 : 1;
      }
      g[x * 17 + y] = g[y * 17 + x] = r;
    }
  return g;
}

Bytes predict(int n, int k, bool minimum, const U *g, const U *columns) {
  Bytes result(n * (n - 1) / 2, minimum ? 16 : 1);
  for (int i = 0; i < k; i++) {
    const U *row = columns + i * n;
    int j = 0;
    for (int a = 0; a < n; a++) {
      const U *map = g + 17 * row[a];
      for (int b = a + 1; b < n; b++, j++) {
        auto r = map[row[b]];
        result[j] = minimum ? min(r, result[j]) : max(r, result[j]);
      }
    }
  }
  return result;
}
Bytes zip(const Bytes &raw) {
  if (raw.empty())
    return {};
  Bytes v(ZSTD_compressBound(raw.size()));
  size_t len = ZSTD_compress(v.data(), v.size(), raw.data(), raw.size(), 6);
  assert(!ZSTD_isError(len));
  v.resize(len);
  return v;
}
Bytes unzip(const Bytes &raw, int n) {
  if (n == 0) {
    assert(raw.empty());
    return {};
  }
  Bytes v(n);
  auto len = ZSTD_decompress(v.data(), n, raw.data(), raw.size());
  assert(len == v.size());
  return v;
}
// Header, model frame and optional correction frame.
Bytes decode(const Bytes &archive) {
  int n = archive[0] + 256 * archive[1], k = archive[2];
  bool minimum = archive[3];
  uint32_t len;
  memcpy(&len, archive.data() + 4, 4);
  auto end = archive.begin() + 8 + len;
  Bytes raw = unzip({archive.begin() + 8, end}, k ? k * n + 289 : 0);
  Bytes out;
  if (k)
    out = predict(n, k, minimum, raw.data(), raw.data() + 289);
  else
    out.assign(n * (n - 1) / 2, 1);
  if (end != archive.end()) {
    auto corrections = unzip({end, archive.end()}, out.size());
    for (size_t i = 0; i < out.size(); i++)
      out[i] = 1 + ((out[i] - 1 + corrections[i]) & 15);
  }
  return out;
}

void trial(Matrix &m, const string &name, const vector<int> &cols,
           const string &method, bool minimum, const Gate &g) {
  int n = m.n, k = cols.size();
  Bytes raw, predicted;
  if (k) {
    raw.assign(g.begin(), g.end());
    for (int h : cols)
      raw.insert(raw.end(), m.d.begin() + h * n, m.d.begin() + (h + 1) * n);
    predicted = predict(n, k, minimum, raw.data(), raw.data() + 289);
  } else
    predicted.assign(n * (n - 1) / 2, 1);
  Bytes archive = {U(n), U(n >> 8), U(k), U(minimum), 0, 0, 0, 0};
  auto z = zip(raw);
  uint32_t len = z.size();
  memcpy(archive.data() + 4, &len, 4);
  archive.insert(archive.end(), z.begin(), z.end());
  Bytes ranks;
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++)
      ranks.push_back(m.at(a, b));
  int misses = 0;
  for (size_t i = 0; i < ranks.size(); i++) {
    misses += ranks[i] != predicted[i];
    predicted[i] = (16 + ranks[i] - predicted[i]) & 15;
  }
  if (misses) {
    auto v = zip(predicted);
    archive.insert(archive.end(), v.begin(), v.end());
  }
  assert(decode(archive) == ranks);
  cout << name << "," << method << "," << k << "," << misses << "," << len
       << "," << archive.size() - 8 - len << "," << archive.size() << "\n";
}
void run(Matrix &m, const string &name) {
  vector<int> cols(m.n);
  iota(cols.begin(), cols.end(), 0);
  vector<int> weight;
  for (int h : cols)
    weight.push_back(
        accumulate(m.d.begin() + h * m.n, m.d.begin() + (h + 1) * m.n, 0));
  stable_sort(cols.begin(), cols.end(),
              [&](int a, int b) { return weight[a] < weight[b]; });
  trial(m, name, {}, "literal", true, {});
  for (int k : {4, 16, 64}) {
    vector<int> sub(cols.begin(), cols.begin() + k);
    for (bool minimum : {true, false}) {
      Gate fixed{};
      for (int x = 0; x <= 16; x++)
        for (int y = 0; y <= 16; y++)
          fixed[17 * x + y] =
              minimum ? min(16, x + y) : clamp(abs(x - y), 1, 16);
      trial(m, name, sub, minimum ? "sum" : "difference", minimum, fixed);
      for (bool robust : {false, true}) {
        Gate g = learn(m, sub, minimum, robust);
        trial(m, name, sub,
              string(minimum ? "min" : "max") +
                  (robust ? "-quantile" : "-extreme"),
              minimum, g);
      }
    }
    if (name == "control")
      break;
  }
}
int main(int argc, char **argv) {
  assert(argc == 3);
  cout << "input,method,columns,wrong,model,corrections,total\n";
  auto synthetic = control();
  run(synthetic, "control");
  cerr << "input,reduction,trials,matching,lower_bound\n";
  for (int f = 1; f <= 2; f++) {
    auto m = load(argv[f]);
    string name = f == 1 ? "graph" : "vector";
    run(m, name);
    for (bool s : {true, false})
      certificate(m, name, s);
  }
}
