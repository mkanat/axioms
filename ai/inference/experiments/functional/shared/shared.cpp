// Mine one program shared by many rows, then mine the row parameters.
// Trusted experimental data only. All ranks are stored minus one.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
#include <zstd.h>

using namespace std;
using Byte = uint8_t;
using Bytes = vector<Byte>;
using U = uint32_t;
using Signature = uint64_t;
using Sample = array<unsigned, 16>;

constexpr string_view ops = "123456789abcdefg";
U op(char c, U v) {
  switch (c) {
  case '1':
    return v + 1;
  case '2':
    return v * 2;
  case '3':
    return v * 3;
  case '4':
    return v * v;
  case '5':
    return popcount(v);
  case '6':
    return bit_width(v);
  case '7':
    return v / 2;
  case '8':
    return v / 3;
  case '9':
    return v / 5;
  case 'a':
    return v / 7;
  case 'b':
    return v % 11;
  case 'c':
    return v % 31;
  case 'd':
    return v % 97;
  case 'e':
    return v ^ (v >> 1);
  case 'f':
    return v ^ (v >> 4);
  case 'g':
    return v ^ (v >> 8);
  default:
    abort();
  }
}
Byte run(const string &p, U v) {
  for (char c : p)
    v = op(c, v);
  return v & 15;
}
Bytes unpack(const Bytes &x, int n) {
  Bytes y(n);
  for (int i = 0; i < n; i++)
    y[i] = (x[i / 2] >> (4 * (i % 2))) & 15;
  return y;
}
Bytes pack(const Bytes &x) {
  Bytes y((x.size() + 1) / 2);
  for (size_t i = 0; i < x.size(); i++)
    y[i / 2] |= x[i] << (4 * (i % 2));
  return y;
}
Bytes compressData(const Bytes &x) {
  if (all_of(x.begin(), x.end(), [](Byte v) { return !v; }))
    return {};
  Bytes y(ZSTD_compressBound(x.size()));
  auto size = ZSTD_compress(y.data(), y.size(), x.data(), x.size(), 6);
  assert(!ZSTD_isError(size));
  y.resize(size);
  return y;
}
struct Table {
  int n;
  Bytes values;
  int offset(int i, int j) const { return i * (2 * n - i - 1) / 2 + j - i - 1; }
  Byte operator()(int i, int j) const { return values[offset(i, j)]; }
};
Table load(const string &filename) {
  ifstream in(filename, ios::binary);
  Bytes file((istreambuf_iterator<char>(in)), {});
  assert(file.size() >= 10 && string(file.begin(), file.begin() + 4) == "SR01");
  int n = file[4] + 256 * file[5];
  assert(n >= 32 && n <= 8192 && file[6] == 0 && file[7] == 0 &&
         file[8] == 16 && file[9] == 4);
  Bytes packed(file.begin() + 10, file.end());
  assert(packed.size() == size_t((n * (n - 1) / 2 + 1) / 2));
  return {n, unpack(packed, n * (n - 1) / 2)};
}
// Canonical representative under all odd multipliers and additive shifts
// mod 16. With an odd difference the unique normalizing multiplier is its
// inverse.
Signature signature(const Sample &y) {
  for (U x : y)
    if ((x - y[0]) & 1) {
      U delta = x - y[0], inv = delta * delta * delta;
      Signature s = 0;
      for (U v : y)
        s = (s << 4) | (((v - y[0]) * inv) & 15);
      return s;
    }
  return 0;
}
struct Trial {
  Sample index;
  unordered_map<Signature, int> seen;
};
using Trials = array<Trial, 4>;
using View = array<Sample, 4>;
struct Candidate {
  int score;
  string expr;
  bool operator<(const Candidate &other) const {
    if (score != other.score)
      return score > other.score;
    if (expr.size() != other.expr.size())
      return expr.size() < other.expr.size();
    return expr < other.expr;
  }
};
void enumerate(const Trials &trials, const View &x, const string &p,
               vector<Candidate> &top) {
  int score = 0;
  for (int k = 0; k < 4; k++) {
    auto sig = signature(x[k]);
    if (sig)
      if (auto it = trials[k].seen.find(sig); it != trials[k].seen.end())
        score += it->second;
  }
  if (score)
    top.push_back({score, p});
  if (p.size() == 4)
    return;
  for (char c : ops) {
    View y;
    for (int k = 0; k < 4; k++)
      for (int j = 0; j < 16; j++)
        y[k][j] = op(c, x[k][j]);
    enumerate(trials, y, p + c, top);
  }
}
vector<Candidate> discover(const Table &t) {
  mt19937 rng(92025);
  Trials trials;
  View v;
  int split = t.n / 2;
  for (int k = 0; k < 4; k++) {
    auto &trial = trials[k];
    for (auto &j : trial.index)
      j = split + rng() % (t.n - split);
    v[k] = trial.index;
    for (int i = 0; i < split; i++) {
      Sample y;
      for (int a = 0; a < 16; a++)
        y[a] = t(i, trial.index[a]);
      trial.seen[signature(y)]++;
    }
  }
  vector<Candidate> top;
  enumerate(trials, v, "", top);
  sort(top.begin(), top.end());
  // Compare finalists on the complete columns, merging affine-equivalent
  // programs.
  vector<Candidate> chosen;
  vector<Bytes> keys;
  for (auto &c : top) {
    if (chosen.size() >= 4)
      break;
    Bytes y(t.n);
    for (int j = 0; j < t.n; j++)
      y[j] = run(c.expr, j);
    U a = y[0], inv = 0;
    for (U x : y)
      if ((x - a) & 1) {
        U d = x - a;
        inv = d * d * d;
        break;
      }
    for (auto &x : y)
      x = (inv * (x - a)) & 15;
    if (find(keys.begin(), keys.end(), y) == keys.end()) {
      chosen.push_back(c);
      keys.push_back(move(y));
    }
  }
  return chosen;
}
// Fit independent odd slopes and offsets by modal agreement on the full row.
pair<Bytes, Bytes> fit(const Table &t, const Bytes &basis) {
  Bytes slopes(t.n - 1), offsets(t.n - 1);
  for (int i = 0; i < t.n - 1; i++) {
    int best = -1;
    for (int a = 1; a < 16; a += 2) {
      int hist[16] = {};
      for (int j = i + 1; j < t.n; j++)
        hist[(t(i, j) - a * basis[j]) & 15]++;
      for (int b = 0; b < 16; b++)
        if (hist[b] > best) {
          best = hist[b];
          slopes[i] = a;
          offsets[i] = b;
        }
    }
  }
  return {slopes, offsets};
}
// Fit a single scalar parameter series by an expression with an affine suffix.
struct Fit {
  int hits = -1;
  string p;
  Byte a = 0, b = 0;
};
void solve(const Sample &x, const Sample &y, const string &p, Fit &best) {
  if (best.hits == 16 && p.size() >= best.p.size())
    return;
  for (int a = 0; a < 16; a++) {
    int hist[16] = {};
    for (int j = 0; j < 16; j++)
      hist[(y[j] - a * x[j]) & 15]++;
    for (int b = 0; b < 16; b++)
      if (hist[b] > best.hits ||
          (hist[b] == best.hits && p.size() < best.p.size())) {
        best = {hist[b], p, Byte(a), Byte(b)};
      }
  }
  if (p.size() == 4)
    return;
  for (char c : ops) {
    Sample z;
    for (int j = 0; j < 16; j++)
      z[j] = op(c, x[j]);
    solve(z, y, p + c, best);
  }
}
Fit solve(const Bytes &values) {
  Sample x, y;
  for (int j = 0; j < 16; j++) {
    x[j] = j * values.size() / 24;
    y[j] = values[x[j]];
  }
  Fit best;
  solve(x, y, "", best);
  return best;
}
void put(Bytes &f, const Fit &g) {
  f.push_back(g.p.size());
  f.insert(f.end(), g.p.begin(), g.p.end());
  f.push_back(16 * g.a + g.b);
}
Bytes get(Bytes::const_iterator &it, int n) {
  int len = *it++;
  string p(it, it + len);
  it += len;
  int ab = *it++;
  Bytes vals(n);
  for (int i = 0; i < n; i++)
    vals[i] = ((ab >> 4) * run(p, i) + (ab & 15)) & 15;
  return vals;
}
Bytes predict(const Bytes &f, Bytes::const_iterator &it) {
  // SRP1, 16-bit n, flags: bits 0/1/2 literal basis/slope/intercept.
  assert(string(f.begin(), f.begin() + 4) == "SRP1");
  int n = f[4] + 256 * f[5];
  it = f.begin() + 7;
  auto read = [&](int bit, int m) {
    if (f[6] & bit) {
      int count = (m + 1) / 2;
      Bytes v = unpack(Bytes(it, it + count), m);
      it += count;
      return v;
    }
    return get(it, m);
  };
  auto z = read(1, n), a = read(2, n - 1), b = read(4, n - 1);
  Bytes out;
  out.reserve(n * (n - 1) / 2);
  for (int i = 0; i < n - 1; i++)
    for (int j = i + 1; j < n; j++)
      out.push_back((a[i] * z[j] + b[i]) & 15);
  return out;
}
Bytes decode(const Bytes &file) {
  auto it = file.begin();
  auto out = predict(file, it);
  if (it != file.end()) {
    Bytes packed((out.size() + 1) / 2);
    size_t sz =
        ZSTD_decompress(packed.data(), packed.size(), &*it, file.end() - it);
    assert(sz == packed.size());
    auto d = unpack(packed, out.size());
    for (size_t i = 0; i < out.size(); i++)
      out[i] = (out[i] + d[i]) & 15;
  }
  return out;
}
struct Score {
  size_t total = SIZE_MAX, model = 0, misses = 0;
  string formula;
};
void append(Bytes &dest, const Bytes &data) {
  dest.insert(dest.end(), data.begin(), data.end());
}
string desc(const Fit &f) {
  return to_string(f.a) + "*(" + f.p + ")+" + to_string(f.b);
}
void evaluate(const Table &t, int flags, const Bytes &z, const Bytes &a,
              const Bytes &b, const Fit &basis, const Fit &slope,
              const Fit &offset, Score &best) {
  Bytes file = {'S', 'R', 'P', '1', Byte(t.n), Byte(t.n >> 8), Byte(flags)};
  if (flags & 1)
    append(file, pack(z));
  else
    put(file, basis);
  if (flags & 2)
    append(file, pack(a));
  else
    put(file, slope);
  if (flags & 4)
    append(file, pack(b));
  else
    put(file, offset);
  size_t model = file.size();
  Bytes::const_iterator it;
  auto y = predict(file, it);
  assert(it == file.cend());
  int misses = 0;
  for (size_t i = 0; i < y.size(); i++) {
    y[i] = (t.values[i] - y[i]) & 15;
    misses += bool(y[i]);
  }
  append(file, compressData(pack(y)));
  if (file.size() < best.total) {
    assert(decode(file) == t.values);
    best = {file.size(), model, size_t(misses),
            (flags & 1 ? "data" : desc(basis)) + ";" +
                (flags & 2 ? "data" : desc(slope)) + ";" +
                (flags & 4 ? "data" : desc(offset))};
  }
}
void study(const string &name, const Table &t) {
  auto packed = pack(t.values);
  size_t direct = 10 + compressData(packed).size();
  Score raw, formula;
  vector<Candidate> programs = discover(t);
  for (int row = 0; row < 4; row++) {
    Bytes z(t.n);
    for (int j = row + 1; j < t.n; j++)
      z[j] = t(row, j);
    auto [a, b] = fit(t, z);
    evaluate(t, 7, z, a, b, {}, {}, {}, raw);
    // Re-estimate each template entry from the first 64 available rows.
    // Drop the initial template row's errors when the other rows agree.
    for (int j = 1; j < t.n; j++) {
      int votes[16] = {};
      for (int i = 0; i < min(j, 64); i++) {
        int inv = a[i] * a[i] * a[i];
        votes[(inv * (t(i, j) - b[i])) & 15]++;
      }
      z[j] = max_element(votes, votes + 16) - votes;
    }
    auto [a2, b2] = fit(t, z);
    evaluate(t, 7, z, a2, b2, {}, {}, {}, raw);
  }
  for (auto &c : programs) {
    Bytes z(t.n);
    for (int j = 0; j < t.n; j++)
      z[j] = run(c.expr, j);
    auto [a, b] = fit(t, z);
    Fit p{0, c.expr, 1, 0};
    evaluate(t, 6, z, a, b, p, {}, {}, formula);
    auto s = solve(a), h = solve(b);
    evaluate(t, 0, z, a, b, p, s, h, formula);
    if (s.hits == 16 || h.hits == 16) {
      evaluate(t, 2, z, a, b, p, s, h, formula);
      evaluate(t, 4, z, a, b, p, s, h, formula);
    }
  }
  cout << name << ',' << t.n << ',' << 10 + packed.size() << ',' << direct
       << ',' << programs.size();
  for (auto &s : {raw, formula}) {
    if (s.total == SIZE_MAX)
      cout << ",,,,";
    else
      cout << ',' << s.model << ',' << s.misses << ',' << s.total << ','
           << s.formula;
  }
  cout << endl;
}
Table control(int mode) {
  const int n = 2048;
  mt19937 rng(39050);
  Table t{n, {}};
  vector<int> perm(n);
  iota(perm.begin(), perm.end(), 0);
  for (unsigned i = n - 1; i > 0; i--)
    swap(perm[i], perm[rng() % (i + 1)]);
  Bytes hidden(n);
  for (auto &x : hidden)
    x = rng() & 15;
  for (int u = 0; u < n; u++)
    for (int v = u + 1; v < n; v++) {
      unsigned a = u, b = v;
      if (mode == 2) {
        a = min(perm[u], perm[v]);
        b = max(perm[u], perm[v]);
      }
      U z = (b * b / 7) % 97;
      z ^= z >> 4;
      U s = 2 * popcount((a * 3) ^ (a * 3 >> 1)) + 1;
      U h = (a * a / 5) % 31;
      U y = (s * z + h) & 15;
      if (mode == 1 && rng() % 100 == 0)
        y = (y + 1) & 15;
      if (mode == 3)
        y = (s * z + hidden[a]) & 15;
      if (mode == 4)
        y = (s * hidden[b] + hidden[a]) & 15;
      if (mode == 5)
        y = rng() & 15;
      t.values.push_back(y);
    }
  return t;
}
int main(int argc, char **argv) {
  cout << "input,n,packed,zstd,finalists,template_bytes,template_misses,"
          "template_total,template_code,rule_bytes,rule_misses,rule_total,rule_"
          "code"
       << endl;
  int k = 0;
  for (auto x : {"formula", "noisy", "permuted", "offsets", "hidden", "random"})
    study(x, control(k++));
  for (int i = 1; i < argc; i++)
    study(argv[i], load(argv[i]));
}
