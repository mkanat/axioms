// Fit one scalar pair function and a combination of two scalar pair functions.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using U = unsigned;
using B = vector<uint8_t>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("invalid SR01 or verification failure");
}
enum Op { gap = 0, wrap, xr, top, bottom, mean2, sat, hier, plain };
const string names[] = {"gap",  "wrap", "xor",   "max",   "min",
                        "mean", "sat",  "width", "single"};
int apply(int op, int x, int y) {
  switch (op) {
  case gap:
    return abs(x - y);
  case wrap:
    return (x + y) & 15;
  case xr:
    return x ^ y;
  case top:
    return max(x, y);
  case bottom:
    return min(x, y);
  case mean2:
    return (x + y) >> 1;
  case sat:
    return min(15, x + y);
  case hier:
    return bit_width(U(x ^ y));
  case plain:
    return x;
  default:
    throw runtime_error("unknown operator");
  }
}
struct Rule {
  int u, v, join;
  int eval(int a, int b) const {
    return apply(join, apply(u, a & 15, b & 15), apply(v, a >> 4, b >> 4));
  }
  string name() const {
    return join == plain ? names[u]
                         : names[join] + "(" + names[u] + "." + names[v] + ")";
  }
};
struct Data {
  int n;
  B m;
  int get(int a, int b) const { return m[n * a + b]; }
  int count() const { return n * (n - 1) / 2; }
  explicit Data(int size) : n(size), m(n * n) {}
};
Data read(const string &path) {
  ifstream fs(path, ios::binary);
  B in(istreambuf_iterator<char>(fs), {});
  check(in.size() >= 10 && string(in.begin(), in.begin() + 4) == "SR01" &&
        in[6] == 0 && in[7] == 0 && in[8] == 16 && in[9] == 4);
  int n = in[4] + 256 * in[5];
  check(n >= 120 && n <= 6119);
  Data d(n);
  check(in.size() == size_t(10 + (d.count() + 1) / 2));
  int i = 0;
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++, i++)
      d.m[a * n + b] = d.m[b * n + a] = (in[10 + i / 2] >> (4 * (i % 2))) & 15;
  return d;
}
Data synthetic(int n, Rule r, int errors) {
  Data d(n);
  mt19937 rng(2701);
  B h(n);
  for (auto &b : h)
    b = rng() & 255;
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++) {
      int x = r.eval(h[a], h[b]);
      if (int(rng() % 100) < errors)
        x = (x + 1 + rng() % 15) & 15;
      d.m[a * n + b] = d.m[b * n + a] = x;
    }
  return d;
}
struct Candidate {
  Rule r;
  B h;
  int loss;
};
// For each label of the other Entity, desired rank, and fixed half-label,
// precompute the costs for all 16 possible values of the free half.
using Row = array<uint16_t, 16>;
using Costs = array<Row, 256 * 16 * 16>;
int penalty(int delta, bool numeric) { return numeric ? delta : delta != 0; }
struct Fit {
  Rule r;
  B pairRanks;
  vector<Costs> table;
  bool numeric;
  Fit(Rule rule, bool smooth)
      : r(rule), pairRanks(65536), table(r.join == plain ? 1 : 2),
        numeric(smooth) {
    for (int other = 0; other < (r.join == plain ? 16 : 256); other++) {
      for (int val = 0; val < (r.join == plain ? 16 : 256); val++) {
        int p = r.eval(other, val);
        pairRanks[other * 256 + val] = p;
        for (int y = 0; y < 16; y++) {
          int cost = penalty(abs(p - y), smooth);
          table[0][(other * 16 + y) * 16 + (val >> 4)][val & 15] = cost;
          if (r.join != plain)
            table[1][(other * 16 + y) * 16 + (val & 15)][val >> 4] = cost;
        }
      }
    }
  }
  // Update one Entity from comparisons with a set of already assigned Entities.
  int improve(int from, const Data &d, const B &h, const vector<int> &refs,
              int start, int rounds) const {
    int val = start;
    for (int pass = 0; pass < rounds; pass++) {
      int before = val;
      for (int side = 0; side < int(table.size()); side++) {
        array<unsigned, 16> scores{};
        int shift = side * 4;
        int fixed = (val >> (4 - shift)) & 15;
        for (int to : refs)
          if (to != from) {
            const auto &row =
                table[side][(h[to] * 16 + d.get(from, to)) * 16 + fixed];
            for (int j = 0; j < 16; j++)
              scores[j] += row[j];
          }
        int winner = (val >> shift) & 15;
        for (int j = 0; j < 16; j++)
          if (scores[j] < scores[winner])
            winner = j;
        val = (val & ~(15 << shift)) | (winner << shift);
      }
      if (before == val)
        break;
    }
    return val;
  }
  int loss(int from, const Data &d, const B &h, const vector<int> &refs,
           int val) const {
    int total = 0;
    for (int j : refs)
      if (from != j)
        total +=
            penalty(abs(d.get(from, j) - pairRanks[val * 256 + h[j]]), numeric);
    return total;
  }
};
constexpr int K = 80;
struct Trial {
  Candidate c;
  bool smooth;
};
Trial train(const Data &d, const vector<int> &refs, const Rule &r, bool smooth,
            mt19937 &rng) {
  Fit f(r, smooth);
  Trial best{{r, {}, numeric_limits<int>::max()}, smooth};
  bool two = r.join != plain;
  for (int seed = 0; seed < 3; seed++) {
    B h(d.n);
    int anchor = refs[seed];
    for (int i : refs) {
      int avg = 0;
      for (int j : refs)
        avg += d.get(i, j);
      int val = seed == 0   ? d.get(i, anchor)
                : seed == 1 ? int(rng() & 15)
                            : avg / K;
      h[i] = val + (two ? int(rng() & 240) : 0);
    }
    for (int epoch = 0; epoch < 7; epoch++) {
      int changes = 0;
      for (int i : refs) {
        int next = f.improve(i, d, h, refs, h[i], 1);
        if (two && epoch % 2 == 1) {
          int rival = f.improve(i, d, h, refs, rng() & 255, 2);
          if (f.loss(i, d, h, refs, rival) < f.loss(i, d, h, refs, next))
            next = rival;
        }
        changes += h[i] != next;
        h[i] = next;
      }
      if (!changes && epoch >= 2)
        break;
    }
    int cost = 0;
    for (int i : refs)
      cost += f.loss(i, d, h, refs, h[i]);
    if (cost < best.c.loss)
      best.c = {r, h, cost};
  }
  return best;
}
Candidate extend(const Data &d, const vector<int> &refs, Trial t) {
  Candidate c = t.c;
  Fit f(c.r, t.smooth);
  vector<int> ids(d.n);
  iota(ids.begin(), ids.end(), 0);
  // Evaluate every possible combined label against a small reference panel.
  auto assign = [&](int i) {
    int best = c.h[i], cost = f.loss(i, d, c.h, refs, best);
    for (int x = 0; x < (c.r.join == plain ? 16 : 256) && cost; x++) {
      int sum = 0;
      for (int j : refs)
        if (i != j) {
          sum += penalty(abs(d.get(i, j) - f.pairRanks[x * 256 + c.h[j]]),
                         t.smooth);
          if (sum >= cost)
            break;
        }
      if (sum < cost) {
        cost = sum;
        best = x;
      }
    }
    bool changed = c.h[i] != best;
    c.h[i] = best;
    return changed;
  };
  for (int epoch = 0; epoch < 10; ++epoch) {
    bool changed = false;
    for (int i : refs)
      changed |= assign(i);
    if (!changed)
      break;
  }
  for (int i : ids)
    assign(i);
  int epochs = d.n <= 1200 ? 10 : 1;
  for (int k = 0; k < epochs; ++k) {
    bool changes = false;
    for (int i : ids) {
      int v = f.improve(i, d, c.h, ids, c.h[i], 1);
      changes |= c.h[i] != v;
      c.h[i] = v;
    }
    if (!changes)
      break;
  }
  return c;
}
B compress(const B &src) {
  B out(ZSTD_compressBound(src.size()));
  size_t len = ZSTD_compress(out.data(), out.size(), src.data(), src.size(), 2);
  check(!ZSTD_isError(len));
  out.resize(len);
  return out;
}
struct Result {
  B archive;
  string name;
  int misses;
  int header;
};
Result encode(const Data &d, const Candidate &c) {
  B out = {'A',
           'C',
           '0',
           '1',
           uint8_t(d.n),
           uint8_t(d.n >> 8),
           uint8_t(c.r.u),
           uint8_t(c.r.v),
           uint8_t(c.r.join)};
  if (c.r.join == plain) {
    for (int i = 0; i < d.n; i += 2)
      out.push_back(c.h[i] + (i + 1 < d.n ? c.h[i + 1] * 16 : 0));
  } else
    out.insert(out.end(), c.h.begin(), c.h.end());
  B delta;
  delta.reserve(d.count());
  int misses = 0;
  for (int a = 0; a < d.n; a++)
    for (int b = a + 1; b < d.n; b++) {
      int e = (d.get(a, b) - c.r.eval(c.h[a], c.h[b])) & 15;
      delta.push_back(e);
      misses += e != 0;
    }
  int header = out.size();
  if (misses) {
    auto encoded = compress(delta);
    out.insert(out.end(), encoded.begin(), encoded.end());
  }
  return {move(out), c.r.name(), misses, header};
}
void verify(const Data &d, const B &in) {
  check(string(in.begin(), in.begin() + 4) == "AC01" &&
        in[4] + 256 * in[5] == d.n);
  Rule r{in[6], in[7], in[8]};
  B h(d.n);
  int pos = 9;
  if (r.join == plain) {
    for (int i = 0; i < d.n; i++)
      h[i] = (in[pos + i / 2] >> (4 * (i % 2))) & 15;
    pos += (d.n + 1) / 2;
  } else {
    copy_n(in.begin() + pos, d.n, h.begin());
    pos += d.n;
  }
  B delta(d.count());
  if (in.size() > size_t(pos))
    check(ZSTD_decompress(delta.data(), delta.size(), in.data() + pos,
                          in.size() - pos) == delta.size());
  int k = 0;
  for (int a = 0; a < d.n; a++)
    for (int b = a + 1; b < d.n; b++)
      check(((r.eval(h[a], h[b]) + delta[k++]) & 15) == d.get(a, b));
}
void study(const string &name, const Data &d) {
  mt19937 rng(47);
  vector<int> refs(d.n);
  iota(refs.begin(), refs.end(), 0);
  shuffle(refs.begin(), refs.end(), rng);
  refs.resize(K);
  cout << name << "," << d.n << "," << 10 + (d.count() + 1) / 2;
  for (bool two : {false, true}) {
    Result best;
    for (bool smooth : {false, true}) {
      vector<Trial> models;
      for (int u = gap; u <= hier; u++) {
        if (!two) {
          models.push_back(train(d, refs, {u, gap, plain}, smooth, rng));
          continue;
        }
        for (int v = u; v <= hier; v++)
          for (int op = gap; op <= sat; op++)
            models.push_back(train(d, refs, {u, v, op}, smooth, rng));
      }
      stable_sort(
          models.begin(), models.end(),
          [](const Trial &a, const Trial &b) { return a.c.loss < b.c.loss; });
      for (int j = 0; j < 2; j++) {
        auto result = encode(d, extend(d, refs, models[j]));
        verify(d, result.archive);
        if (best.archive.empty() || best.archive.size() > result.archive.size())
          best = move(result);
      }
    }
    cout << "," << best.name << "," << best.misses << "," << best.header << ","
         << best.archive.size();
  }
  B original;
  original.reserve(d.count());
  for (int a = 0; a < d.n; ++a)
    for (int b = a + 1; b < d.n; ++b)
      original.push_back(d.get(a, b));
  auto raw = compress(original);
  raw.insert(raw.begin(),
             {'A', 'R', '0', '1', uint8_t(d.n), uint8_t(d.n >> 8)});
  B checkRaw(d.count());
  check(string(raw.begin(), raw.begin() + 4) == "AR01" &&
        raw[4] + 256 * raw[5] == d.n &&
        ZSTD_decompress(checkRaw.data(), checkRaw.size(), raw.data() + 6,
                        raw.size() - 6) == checkRaw.size() &&
        checkRaw == original);
  // Distinct restrictions to the first K Entities require distinct labels.
  set<array<uint8_t, K>> seen;
  for (int a = K; a < d.n; a++) {
    array<uint8_t, K> pattern;
    for (int b = 0; b < K; b++)
      pattern[b] = d.get(a, b);
    seen.insert(pattern);
  }
  cout << "," << raw.size() << "," << seen.size() << endl;
}
int main(int argc, char **argv) {
  cout << "input,n,packed,single,errors1,model1,bytes1,composed,errors2,model2,"
          "bytes2,raw_zstd,min_labels"
       << endl;
  if (argc == 1) {
    for (int noise : {0, 1}) {
      for (auto r :
           {Rule{gap, gap, top}, Rule{gap, gap, mean2}, Rule{gap, xr, bottom},
            Rule{wrap, top, wrap}, Rule{gap, top, top}}) {
        study(r.name() + "-" + to_string(noise), synthetic(1024, r, noise));
      }
    }
  } else
    for (int i = 1; i < argc; i++)
      study(argv[i], read(argv[i]));
}
