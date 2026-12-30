// Recover simple hidden coordinates from a complete symmetric rank list.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#include <zstd.h>

using namespace std;
using Bytes = vector<uint8_t>;
using Ints = vector<int>;
using Reals = vector<double>;
using Hist = array<int, 16>;

struct Data {
  int n;
  Bytes r;
  int at(int a, int b) const { return r[n * a + b]; }
  int size() const { return n * (n - 1) / 2; }
  template <class F> void pairs(F f) const {
    for (int a = 0; a < n; ++a)
      for (int b = a + 1; b < n; ++b)
        f(a, b, at(a, b));
  }
  template <class F> Data(int count, F value) : n(count), r(n * n) {
    pairs(
        [&](int a, int b, int) { r[a * n + b] = r[b * n + a] = value(a, b); });
  }
};

Data input(const char *path) {
  ifstream f(path, ios::binary);
  Bytes b((istreambuf_iterator<char>(f)), {});
  assert(b.size() == 9359021 && string(b.begin(), b.begin() + 4) == "SR01" &&
         b[4] == 231 && b[5] == 23 && b[6] == 0 && b[7] == 0 && b[8] == 16 &&
         b[9] == 4);
  int k = 0;
  return Data(6119, [&](int, int) {
    int j = k++;
    return (b[10 + j / 2] >> (4 * (j % 2))) & 15;
  });
}

Ints ids(int n) {
  Ints p(n);
  iota(p.begin(), p.end(), 0);
  return p;
}
template <class T> Ints order(const vector<T> &x) {
  Ints p = ids(x.size());
  stable_sort(p.begin(), p.end(), [&](int a, int b) { return x[a] < x[b]; });
  return p;
}
Ints invert(const Ints &p) {
  Ints x(p.size());
  for (int i = 0; i < (int)p.size(); ++i)
    x[p[i]] = i;
  return x;
}

// Compute two leading directions of the centered similarity table by
// simultaneous iteration. Only the resulting integer labels are serialized.
pair<Ints, Ints> spectral(const Data &d) {
  int n = d.n;
  Reals x(n), y(n), u(n), v(n);
  mt19937 rng(871);
  for (int i = 0; i < n; ++i) {
    x[i] = rng() / 4294967296. - .5;
    y[i] = rng() / 4294967296. - .5;
  }
  auto center = [&](Reals &z) {
    double mean = accumulate(z.begin(), z.end(), 0.) / n;
    for (double &a : z)
      a -= mean;
  };
  auto normalize = [](Reals &z) {
    double len = sqrt(inner_product(z.begin(), z.end(), z.begin(), 0.));
    if (len)
      for (double &a : z)
        a /= len;
  };
  center(x);
  center(y);
  for (int it = 0; it < 32; ++it) {
    for (int i = 0; i < n; ++i) {
      double a = 0, b = 0;
      for (int j = 0; j < n; ++j) {
        double t = -d.at(i, j);
        a += x[j] * t;
        b += y[j] * t;
      }
      u[i] = a;
      v[i] = b;
    }
    center(u);
    center(v);
    normalize(u);
    double proj = inner_product(v.begin(), v.end(), u.begin(), 0.);
    for (int i = 0; i < n; ++i)
      v[i] -= proj * u[i];
    normalize(v);
    x.swap(u);
    y.swap(v);
  }
  for (int i = 0; i < n; ++i)
    y[i] = atan2(y[i], x[i]);
  return {invert(order(x)), invert(order(y))};
}

enum Mode { Literal, Sum, Gap, Arc, LinearStep, ArcStep };
struct Rule {
  Mode mode;
  Ints coord, table;
  int width = 0;
  int gap(int a, int b) const {
    int g = abs(coord[a] - coord[b]);
    return mode == Arc || mode == ArcStep ? min(g, int(coord.size()) - g) : g;
  }
  int predict(int a, int b) const {
    if (mode == Literal)
      return 0;
    if (mode == Sum)
      return clamp((coord[a] + coord[b] - 8192 + 64) / 128, 0, 15);
    if (mode == LinearStep || mode == ArcStep)
      return min(15, (gap(a, b) - 1) / width);
    return table[gap(a, b)];
  }
};

Rule learnGap(const Data &d, Ints pos, bool circle) {
  Rule f{circle ? Arc : Gap, pos, {}};
  int limit = circle ? d.n / 2 : d.n - 1;
  vector<Hist> h(limit + 1);
  d.pairs([&](int a, int b, int r) { ++h[f.gap(a, b)][r]; });
  f.table.resize(limit + 1);
  int w = 0;
  for (int g = 1; g <= limit; ++g) {
    auto &row = h[g];
    f.table[g] = max_element(row.begin(), row.end()) - row.begin();
    if (!w && f.table[g])
      w = g - 1;
  }
  if (w) {
    for (int g = 1; g <= limit; ++g)
      if (f.table[g] != min(15, (g - 1) / w))
        return f;
    return {circle ? ArcStep : LinearStep, pos, {}, w};
  }
  return f;
}

Ints sums(const Data &d) {
  Ints s(d.n);
  d.pairs([&](int i, int j, int v) {
    s[i] += v;
    s[j] += v;
  });
  return s;
}
Rule learnSum(const Data &d) {
  auto x = sums(d);
  long long total = accumulate(x.begin(), x.end(), 0LL) / 2;
  for (int &a : x)
    a = 4096 + lround(128. * (a - double(total) / (d.n - 1)) / (d.n - 2));
  return {Sum, x, {}};
}

// One packed stream of correction values modulo 16 in the original order.
// Decode the actual bytes independently and check every output.
void measure(const string &name, const Data &d, const string &label,
             const Rule &f) {
  Bytes archive{'L', 'B', '0', '1'};
  auto put = [&](int x) {
    assert(0 <= x && x <= 65535);
    archive.push_back(x & 255);
    archive.push_back(x >> 8);
  };
  put(d.n);
  archive.push_back(f.mode);
  archive.push_back(0);
  for (int x : f.coord)
    put(x);
  for (int x : f.table)
    archive.push_back(x);
  if (f.width)
    put(f.width);
  size_t overhead = archive.size();
  Bytes raw((d.size() + 1) / 2);
  int misses = 0, k = 0;
  d.pairs([&](int a, int b, int v) {
    int residual = (v - f.predict(a, b)) & 15;
    raw[k / 2] |= residual << (4 * (k % 2));
    ++k;
    misses += residual != 0;
  });
  if (misses) {
    archive[7] = 1;
    archive.resize(overhead + ZSTD_compressBound(raw.size()));
    auto len =
        ZSTD_compress(archive.data() + overhead, archive.size() - overhead,
                      raw.data(), raw.size(), 3);
    assert(!ZSTD_isError(len));
    archive.resize(overhead + len);
  }
  int p = 4;
  auto get = [&]() {
    p += 2;
    return archive[p - 2] + 256 * archive[p - 1];
  };
  int n = get();
  assert(n == d.n);
  auto mode = Mode(archive[p++]);
  bool correction = archive[p++];
  Rule decoded{mode, {}, {}};
  if (mode != Literal)
    for (int i = 0; i < n; ++i)
      decoded.coord.push_back(get());
  if (mode == Gap || mode == Arc)
    for (int i = 0; i < (mode == Gap ? n : n / 2 + 1); ++i)
      decoded.table.push_back(archive[p++]);
  if (mode == LinearStep || mode == ArcStep)
    decoded.width = get();
  assert(size_t(p) == overhead);
  Bytes changes(raw.size());
  if (correction) {
    auto restored = ZSTD_decompress(changes.data(), changes.size(),
                                    archive.data() + p, archive.size() - p);
    assert(restored == changes.size());
  }
  k = 0;
  d.pairs([&](int i, int j, int v) {
    int c = changes[k / 2] >> (4 * (k % 2));
    ++k;
    if (((decoded.predict(i, j) + c) & 15) != v)
      throw runtime_error("incorrect decoding");
  });
  cout << name << ',' << label << ',' << d.n << ',' << f.mode << ',' << f.width
       << ',' << misses << ',' << overhead << ',' << archive.size() << '\n';
}

// For each ordering, find the fewest deletions making every threshold
// set a prefix, interval or arc. Ties are tested as a single level.
using Bounds = array<int, 5>;
using Sextet = array<int, 6>;
constexpr int powers = 46656; // six base-six digits
constexpr int perm_count = 720 + 360 + 60;
using Costs = array<uint8_t, perm_count>;
int pattern(const Sextet &x) {
  int key = 0;
  for (int a : x) {
    int smaller = 0;
    for (int b : x)
      smaller += b < a;
    key = 6 * key + smaller;
  }
  return key;
}
array<int, 3> deletions(const Sextet &x) {
  array<int, 3> best{6, 6, 6};
  for (unsigned retain = 1; retain < 64; ++retain) {
    int removed = 6 - __builtin_popcount(retain);
    if (removed >= best[0])
      continue;
    bool prefix = true, line = true, circle = true;
    for (int t = 0; t < 5; ++t) {
      int prev = -1, first = -1, runs = 0;
      for (int j = 0; j < 6; ++j)
        if (retain >> j & 1) {
          int member = x[j] <= t;
          if (first < 0)
            first = member;
          runs += member && prev != 1;
          if (member && prev == 0)
            prefix = false;
          prev = member;
        }
      if (runs > 1)
        line = false;
      if (runs - (first && prev) > 1)
        circle = false;
    }
    if (prefix)
      best[0] = min(best[0], removed);
    if (line)
      best[1] = min(best[1], removed);
    if (circle)
      best[2] = min(best[2], removed);
  }
  return best;
}
struct Orders {
  vector<int> index = Ints(powers, -1);
  vector<Costs> costs;
  Orders() {
    vector<array<int, 3>> baseline(powers);
    for (int key = 0; key < powers; ++key) {
      Sextet x{};
      int value = key;
      for (int i = 5; i >= 0; --i) {
        x[i] = value % 6;
        value /= 6;
      }
      if (pattern(x) != key)
        continue;
      baseline[key] = deletions(x);
      index[key] = costs.size();
      costs.emplace_back();
    }
    for (int key = 0; key < powers; ++key)
      if (index[key] >= 0) {
        Sextet x{};
        int value = key;
        for (int i = 5; i >= 0; --i) {
          x[i] = value % 6;
          value /= 6;
        }
        auto &entry = costs[index[key]];
        Ints p = ids(6);
        int a = 0, b = 720, c = 1080;
        do {
          int code = 0;
          for (int i : p)
            code = code * 6 + x[i];
          auto row = baseline[code];
          entry[a++] = row[0];
          if (p[0] < p[5])
            entry[b++] = row[1];
          if (p[0] == 0 && p[1] < p[5])
            entry[c++] = row[2];
        } while (next_permutation(p.begin(), p.end()));
        assert(a == 720 && b == 1080 && c == perm_count);
      }
  }
};
Bounds witness(const Data &d, const Ints &p) {
  static const Orders bad;
  Bounds ans{};
  for (int start = 0; start + 6 <= d.n; start += 6) {
    const int *g = p.data() + start;
    Ints hist(bad.costs.size());
    for (int j = 0; j < d.n; ++j) {
      if (find(g, g + 6, j) != g + 6)
        continue;
      Sextet x{};
      for (int t = 0; t < 6; ++t)
        x[t] = d.at(g[t], j);
      int id = bad.index[pattern(x)];
      assert(id >= 0);
      ++hist[id];
    }
    array<int, perm_count> lower{};
    for (unsigned id = 0; id < hist.size(); ++id)
      if (hist[id]) {
        auto &row = bad.costs[id];
        for (int k = 0; k < perm_count; ++k)
          lower[k] += hist[id] * row[k];
      }
    int boundaries[] = {0, 720, 1080, perm_count};
    for (int m = 0; m < 3; ++m)
      ans[m] += *min_element(lower.begin() + boundaries[m],
                             lower.begin() + boundaries[m + 1]);
  }
  for (auto &x : ans)
    x = (x + 1) / 2;
  return ans;
}

// For a gap-only profile, each count sequence on half the line is
// 1-Lipschitz. On the circle each count is constant.
Bounds bounds(const Data &d) {
  Ints p = ids(d.n);
  mt19937 rng(42);
  shuffle(p.begin(), p.end(), rng);
  auto b = witness(d, p), sorted = witness(d, order(sums(d)));
  for (int i = 0; i < 3; ++i)
    b[i] = max(b[i], sorted[i]);
  vector<Hist> rows(d.n);
  d.pairs([&](int a, int c, int r) {
    ++rows[a][r];
    ++rows[c][r];
  });
  array<int, 2> single{}, cuts{};
  Ints cumulative(d.n);
  for (int r = 0; r < 16; ++r) {
    Ints cnt(d.n);
    for (int i = 0; i < d.n; ++i) {
      cnt[i] = rows[i][r];
      cumulative[i] += cnt[i];
    }
    for (int k = 0; k < 2; ++k) {
      Ints sorted = k ? cumulative : cnt;
      sort(sorted.begin(), sorted.end());
      for (int circ = 0; circ <= 1; ++circ) {
        int cost = 0;
        for (int i = 0; i < d.n / 2; ++i) {
          int range = circ ? 0 : (d.n - 1) / 2 - 2 * (i / 2);
          cost += max(0, sorted[d.n - 1 - i] - sorted[i] - range);
        }
        if (k)
          cuts[circ] = max(cuts[circ], cost);
        else
          single[circ] += cost;
      }
    }
  }
  for (int i = 0; i < 2; ++i)
    b[i + 3] = max((single[i] + 3) / 4, (cuts[i] + 1) / 2);
  return b;
}

// In a cycle with arbitrary gap values, reflection fixes a center and
// preserves all pair colors. Compare histograms of incident color pairs
// to find the two candidates at each distance. Return the other candidate.
Ints reflect(const Data &d, int center) {
  using Signature = array<int, 17 * 17>;
  vector<Signature> hist(d.n);
  for (int j = 0; j < d.n; ++j)
    for (int k = 0; k < d.n; ++k) {
      int a = k == center ? 16 : d.at(center, k);
      int b = k == j ? 16 : d.at(j, k);
      ++hist[j][17 * a + b];
    }
  Ints s = order(hist), mirror = ids(d.n);
  for (int i = 0; i < d.n;) {
    int j = i + 1;
    while (j < d.n && hist[s[j]] == hist[s[i]])
      ++j;
    if (j - i == 2)
      swap(mirror[s[i]], mirror[s[i + 1]]);
    else if (j - i != 1 || s[i] != center)
      return {};
    i = j;
  }
  return mirror;
}
Ints discoverCircle(const Data &d) {
  if (d.n % 2 == 0)
    return {};
  auto a = reflect(d, 0), b = reflect(d, 1);
  if (a.empty() || b.empty())
    return {};
  Ints position(d.n, -1);
  int j = 0;
  for (int k = 0; k < d.n; ++k) {
    if (position[j] != -1)
      return {};
    position[j] = k;
    j = b[a[j]];
  }
  return position;
}

void study(const string &name, const Data &d, ofstream &proof) {
  auto b = bounds(d);
  proof << name << ',' << d.n;
  for (int x : b)
    proof << ',' << x;
  proof << '\n';
  if (name == "sum")
    assert(!b[0]);
  if (name == "line")
    assert(!b[1] && !b[2] && !b[3]);
  if (name == "circle")
    assert(!b[2] && !b[4]);
  if (!b[4]) {
    auto pos = discoverCircle(d);
    if (name == "random_arc")
      assert(!pos.empty());
    if (!pos.empty())
      measure(name, d, "reflections", learnGap(d, pos, true));
  }
  measure(name, d, "zero", {Literal, {}, {}});
  measure(name, d, "sum", learnSum(d));
  measure(name, d, "raw_gap", learnGap(d, ids(d.n), false));
  measure(name, d, "raw_arc", learnGap(d, ids(d.n), true));
  auto [line, circle] = spectral(d);
  measure(name, d, "fit_gap", learnGap(d, line, false));
  measure(name, d, "fit_arc", learnGap(d, circle, true));
}
// Check each lower bound against a known feasible assignment. Random
// changes to distinct ranks can only reduce the edit cost of that assignment
// below the number of changed entries.
void selfTest() {
  mt19937 rng(101);
  for (int n = 7; n <= 40; ++n) {
    auto p = ids(n);
    shuffle(p.begin(), p.end(), rng);
    Ints label(n), profile(n);
    for (int &x : label)
      x = rng() % 32;
    for (int &x : profile)
      x = rng() % 16;
    for (int m = 0; m < 5; ++m) {
      Data d(n, [&](int i, int j) {
        int gap = abs(p[i] - p[j]), dist = abs(label[i] - label[j]);
        if (m == 0)
          return (label[i] + label[j]) / 4;
        if (m == 1)
          return dist / 2;
        if (m == 2)
          return min(15, min(dist, 32 - dist));
        if (m == 3)
          return profile[gap];
        return profile[min(gap, n - gap)];
      });
      assert(bounds(d)[m] == 0);
      int edits = 0;
      d.pairs([&](int i, int j, int v) {
        if (rng() % 13 == 0) {
          d.r[i * n + j] = d.r[j * n + i] = (v + 1) % 16;
          ++edits;
        }
      });
      assert(bounds(d)[m] <= edits);
    }
  }
}

int main(int argc, char **argv) {
  if (argc != 4)
    return 2;
  selfTest();
  ofstream proof(argv[3]);
  proof.exceptions(ios::badbit | ios::failbit);
  proof
      << "case,n,monotone_sum,monotone_line,monotone_circle,any_gap,any_arc\n";
  cout << "case,rule,n,mode,width,misses,model_bytes,total_bytes\n";
  constexpr int n = 1024;
  Ints labels = ids(n);
  mt19937 rng(2365);
  shuffle(labels.begin(), labels.end(), rng);
  study("line",
        Data(n, [&](int i,
                    int j) { return (abs(labels[i] - labels[j]) - 1) / 64; }),
        proof);
  study("circle",
        Data(n,
             [&](int i, int j) {
               int t = abs(labels[i] - labels[j]);
               return (min(t, n - t) - 1) / 32;
             }),
        proof);
  study("sum",
        Data(n, [&](int i, int j) { return labels[i] % 8 + labels[j] % 8; }),
        proof);
  study("noise", Data(n, [&](int, int) { return rng() % 16; }), proof);
  constexpr int m = 1021;
  auto hidden = ids(m);
  shuffle(hidden.begin(), hidden.end(), rng);
  Ints profile(m / 2 + 1);
  for (auto &x : profile)
    x = rng() % 16;
  study("random_arc",
        Data(m,
             [&](int i, int j) {
               int t = abs(hidden[i] - hidden[j]);
               return profile[min(t, m - t)];
             }),
        proof);
  study("graph", input(argv[1]), proof);
  study("vector", input(argv[2]), proof);
}
