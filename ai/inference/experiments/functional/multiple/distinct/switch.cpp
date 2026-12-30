// Exact global and switched score discovery. All ranks start at zero.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;
using U = uint32_t;
using I = int64_t;
using W = __int128;
using Ranks = vector<U>;
constexpr array names{"none", "x",       "y",    "sum",   "gap",
                      "xor",  "product", "sum2", "diff2", "gap2",
                      "sum3", "diff3",   "gap3"};
constexpr int N = names.size() - 1;
void require(bool ok) {
  if (!ok)
    throw runtime_error("test failed");
}
U countPairs(U n) { return n * (n - 1) / 2; }
struct Pair {
  I x, y;
  I term(int id) const {
    if (id < 0)
      return -term(-id);
    I d = y - x;
    switch (id) {
    case 0:
      return 0;
    case 1:
      return x;
    case 2:
      return y;
    case 3:
      return y + x;
    case 4:
      return d;
    case 5:
      return x ^ y;
    case 6:
      return x * y;
    case 7:
      return x * x + y * y;
    case 8:
      return y * y - x * x;
    case 9:
      return d * d;
    case 10:
      return y * y * y + x * x * x;
    case 11:
      return y * y * y - x * x * x;
    case 12:
      return d * d * d;
    default:
      throw runtime_error("bad term");
    }
  }
};
// selector zero means a global sum. Otherwise use one branch at a time.
struct Rule {
  int selector = 0, cut = 0, f = 0, g = 0;
  bool key = false;
  I a = 1, b = 1;
  pair<I, I> components(Pair p) const {
    if (!selector)
      return {p.term(f), p.term(g)};
    if (p.term(selector) <= cut)
      return {p.term(f), 0};
    return {0, p.term(g)};
  }
};
vector<Pair> pairs(U n) {
  vector<Pair> p;
  for (U x = 1; x < n; ++x)
    for (U y = x + 1; y <= n; ++y)
      p.push_back({x, y});
  return p;
}
Ranks indices(U m) {
  Ranks v(m);
  iota(v.begin(), v.end(), 0);
  return v;
}
Ranks evaluate(U n, const Rule &t) {
  vector<W> s;
  for (auto p : pairs(n)) {
    auto [f, g] = t.components(p);
    s.push_back(W(f) * t.a + W(g) * t.b);
  }
  auto cmp = [&](U i, U j) { return s[i] == s[j] ? i < j : s[i] < s[j]; };
  Ranks order = indices(s.size()), r(order.size());
  sort(order.begin(), order.end(), cmp);
  U v = 0;
  for (U j = 0; j < order.size(); ++j) {
    if (j && (t.key || s[order[j]] != s[order[j - 1]]))
      ++v;
    r[order[j]] = v;
  }
  return r;
}
// Bounds on z in F+zG, with non-strict endpoints when pair order breaks a tie.
struct Bound {
  I u, v;
  bool open;
  int compare(Bound t) const {
    W d = W(u) * t.v - W(t.u) * v;
    return (d > 0) - (d < 0);
  }
};
struct Interval {
  Bound lo{0, 1, true}, hi{1, 0, true};
  void lower(Bound x) {
    int d = lo.compare(x);
    if (d < 0 || (!d && x.open))
      lo = x;
  }
  void upper(Bound x) {
    int d = hi.compare(x);
    if (d > 0 || (!d && x.open))
      hi = x;
  }
  bool test(I a, I b, bool equal, bool strict) {
    if (!b)
      return equal ? a == 0 : strict ? a > 0 : a >= 0;
    auto z = b > 0 ? Bound{-a, b, strict} : Bound{a, -b, strict};
    if (equal || b > 0)
      lower(z);
    if (equal || b < 0)
      upper(z);
    int d = lo.compare(hi);
    return d < 0 || (!d && !lo.open && !hi.open);
  }
  void choose(Rule &t) const {
    I u = lo.u + hi.u, v = lo.v + hi.v;
    I divisor = gcd(u, v);
    t.a = v / divisor;
    t.b = t.g ? u / divisor : 0;
  }
};
struct Data {
  U n;
  vector<Pair> p;
  Ranks r, order, sample;
  bool unique;
  Data(U n, const Ranks &ranks)
      : n(n), p(pairs(n)), r(ranks), order(indices(r.size())) {
    require(n >= 3 && n <= 2048 && r.size() == p.size());
    // Stable counting sort.
    Ranks starts(r.size() + 1);
    for (U v : r)
      ++starts.at(v + 1);
    partial_sum(starts.begin(), starts.end(), starts.begin());
    for (U i = 0; i < r.size(); ++i)
      order[starts[r[i]]++] = i;
    unique = true;
    for (U i = 1; i < order.size(); ++i)
      if (r[order[i]] == r[order[i - 1]])
        unique = false;
    // A subsample of the ordered comparisons is necessary but not sufficient.
    mt19937 rng(146);
    for (U i = 0; i < 1024; ++i)
      sample.push_back(order[rng() % r.size()]);
    sort(sample.begin(), sample.end(),
         [&](U i, U j) { return pair{r[i], i} < pair{r[j], j}; });
    sample.erase(std::unique(sample.begin(), sample.end()), sample.end());
  }
  bool feasible(Rule &t) const {
    Interval z;
    for (const auto *v : {&sample, &order}) {
      U i = v->front();
      auto prev = t.components(p[i]);
      for (U k = 1; k < v->size(); ++k) {
        U j = (*v)[k];
        auto curr = t.components(p[j]);
        bool tie = r[i] == r[j];
        if (!z.test(curr.first - prev.first, curr.second - prev.second, tie,
                    !tie && (!t.key || i > j)))
          return false;
        i = j;
        prev = curr;
      }
    }
    z.choose(t);
    return true;
  }
  optional<Rule> global() const {
    for (int f = -N; f <= N; ++f)
      if (f)
        for (int g = 1 - abs(f); g < abs(f); ++g)
          for (int key = 0; key <= int(unique); ++key) {
            Rule t{0, 0, f, g, bool(key)};
            if (feasible(t))
              return t;
          }
    return {};
  }
  optional<Rule> switched() const {
    for (int key = 0; key <= int(unique); ++key)
      for (int h = 1; h <= 5; ++h) {
        // If a comparison contradicts a branch, both inputs cannot be there.
        // Use these exclusions to skip whole ranges of thresholds.
        array<int, 2 * N + 1> low{}, high{};
        high.fill(2 * n);
        for (int f = -N; f <= N; ++f)
          if (f)
            for (U k = 1; k < sample.size(); ++k) {
              U i = sample[k - 1], j = sample[k];
              I d = p[j].term(f) - p[i].term(f);
              bool valid =
                  (r[i] == r[j]) ? d == 0 : d > 0 || (d == 0 && key && i < j);
              if (!valid) {
                int a = p[i].term(h), b = p[j].term(h);
                high[f + N] = min(high[f + N], max(a, b) - 1);
                low[f + N] = max(low[f + N], min(a, b));
              }
            }
        for (int f = -N; f <= N; ++f)
          if (f)
            for (int g = -N; g <= N; ++g)
              if (g)
                for (int cut = low[g + N]; cut <= high[f + N]; ++cut) {
                  Rule t{h, cut, f, g, bool(key)};
                  if (feasible(t))
                    return t;
                }
      }
    return {};
  }
  // Any number of primary terms with a free selector, even an arbitrary mask.
  // Each equal-rank group may use at most one distinct primary value per term.
  array<U, 5> bounds() const {
    array<U, 5> cost{};
    array<array<U, N>, N> both{};
    for (U a = 0; a < order.size();) {
      U b = a + 1;
      while (b < order.size() && r[order[b]] == r[order[a]])
        ++b;
      array<U, N> modes{};
      for (int f = 1; f <= N; ++f) {
        vector<I> v;
        for (U k = a; k < b; ++k)
          v.push_back(p[order[k]].term(f));
        sort(v.begin(), v.end());
        for (U i = 0; i < v.size();) {
          U j = i + 1;
          while (j < v.size() && v[i] == v[j])
            ++j;
          modes[f - 1] = max(modes[f - 1], j - i);
          i = j;
        }
      }
      for (int i = 0; i < N; ++i)
        for (int j = 0; j < N; ++j)
          both[i][j] += b - a - min(b - a, modes[i] + modes[j]);
      U largest = *max_element(modes.begin(), modes.end());
      // Even allowing a fresh choice of terms at each rank, one branch
      // can supply at most "largest" members of this tied group.
      for (U i = 1; i < 4; ++i)
        cost[i] += b - a - min(b - a, largest * (2U << i));
      cost[4] = max(cost[4], (b - a + largest - 1) / largest);
      a = b;
    }
    cost[0] = r.size();
    for (auto row : both)
      cost[0] = min(cost[0], *min_element(row.begin(), row.end()));
    return cost;
  }
};
struct Buffer {
  vector<uint8_t> bytes;
  size_t pos = 0;
  void put(uint64_t v, U width) {
    for (U k = 0; k < width; ++k, ++pos) {
      if (!(pos % 8))
        bytes.push_back(0);
      bytes.back() |= ((v >> k) & 1) << (pos % 8);
    }
  }
  uint64_t get(U width) {
    uint64_t v = 0;
    for (U k = 0; k < width; ++k, ++pos)
      v |= uint64_t(bytes.at(pos / 8) >> (pos % 8) & 1) << k;
    return v;
  }
};
constexpr U magic = 0x31535752;
U index(U n, U a, U b) {
  if (a > b)
    swap(a, b);
  return a * (2 * n - a - 1) / 2 + b - a - 1;
}
Ranks remap(const Ranks &r, const Ranks &p) {
  U n = p.size();
  Ranks v;
  v.reserve(r.size());
  for (U a = 0; a < n; ++a)
    for (U b = a + 1; b < n; ++b)
      v.push_back(r[index(n, p[a], p[b])]);
  return v;
}
vector<Ranks> paths(U n, const Ranks &r) {
  auto k = min_element(r.begin(), r.end()) - r.begin();
  auto first = pairs(n)[k];
  vector<Ranks> all{indices(n)};
  for (I start : {first.x, first.y}) {
    Ranks p{U(start - 1)};
    vector<bool> seen(n);
    while (p.size() < n) {
      U x = p.back(), best = n;
      seen[x] = true;
      for (U y = 0; y < n; ++y)
        if (!seen[y] && (best == n || r[index(n, x, y)] < r[index(n, x, best)]))
          best = y;
      p.push_back(best);
    }
    if (find(all.begin(), all.end(), p) == all.end())
      all.push_back(p);
  }
  return all;
}
Buffer encode(U n, const Ranks &r, optional<Rule> opt, const Ranks &p = {}) {
  Buffer w;
  w.put(magic, 32);
  w.put(n, 16);
  if (!opt) {
    w.put(0, 8);
    U width = bit_width(*max_element(r.begin(), r.end()));
    w.put(width, 8);
    for (U v : r)
      w.put(v, width);
  } else {
    const auto &t = *opt;
    w.put(1 + bool(t.selector) + 2 * t.key + 4 * (!p.empty()), 8);
    w.put(abs(t.f), 8);
    w.put(abs(t.g), 8);
    w.put(t.f < 0 ? -t.a : t.a, 64);
    w.put(t.g < 0 ? -t.b : t.b, 64);
    if (t.selector) {
      w.put(t.selector, 8);
      w.put(t.cut, 16);
    }
    for (U id : p)
      w.put(id, bit_width(n - 1));
  }
  return w;
}
Ranks decode(Buffer &w) {
  w.pos = 0;
  require(w.get(32) == magic);
  U n = w.get(16), mode = w.get(8);
  if (!mode) {
    U width = w.get(8);
    Ranks v(countPairs(n));
    for (U &x : v)
      x = w.get(width);
    return v;
  }
  bool relabeled = mode > 4;
  if (relabeled)
    mode -= 4;
  Rule t;
  t.f = w.get(8);
  t.g = w.get(8);
  t.a = bit_cast<I>(w.get(64));
  t.b = bit_cast<I>(w.get(64));
  t.key = mode > 2;
  if (mode % 2 == 0) {
    t.selector = w.get(8);
    t.cut = w.get(16);
  }
  if (!relabeled)
    return evaluate(n, t);
  Ranks inverse(n);
  for (U i = 0; i < n; ++i)
    inverse.at(w.get(bit_width(n - 1))) = i;
  return remap(evaluate(n, t), inverse);
}
void run(const string &label, U n, const Ranks &r, bool bound = false) {
  auto raw = encode(n, r, {});
  require(decode(raw) == r);
  auto chosen = raw;
  optional<Rule> best;
  array<U, 5> errorBound;
  errorBound.fill(r.size());
  size_t global = raw.bytes.size(), original = raw.bytes.size();
  auto orders = paths(n, r);
  for (auto &order : orders) {
    bool ids = order == orders.front();
    Data d(n, ids ? r : remap(r, order));
    if (bound) {
      auto v = d.bounds();
      for (U k = 0; k < v.size(); ++k)
        errorBound[k] = min(errorBound[k], v[k]);
    }
    auto g = d.global();
    auto t = g ? g : d.switched();
    if (t) {
      auto trial = encode(n, r, t, ids ? Ranks{} : order);
      require(decode(trial) == r);
      if (g)
        global = min(global, trial.bytes.size());
      if (ids)
        original = min(original, trial.bytes.size());
      if (trial.bytes.size() < chosen.bytes.size()) {
        best = t;
        chosen = std::move(trial);
      }
    }
  }
  require(decode(chosen) == r);
  cout << label << ',' << n << ',' << r.size() << ','
       << *max_element(r.begin(), r.end()) + 1 << ',' << raw.bytes.size() << ','
       << global << ',' << original << ',' << chosen.bytes.size() << ',';
  Rule a = best.value_or(Rule{});
  cout << (best ? (a.selector ? "switch" : "global") : "packed") << ','
       << names[a.selector] << ',' << a.cut << ',' << names[abs(a.f)] << ','
       << (best ? (a.f < 0 ? -a.a : a.a) : 0) << ',' << names[abs(a.g)] << ','
       << (best ? (a.g < 0 ? -a.b : a.b) : 0) << ',' << a.key << ',';
  if (bound)
    cout << errorBound[0];
  for (U k = 1; k < 5; ++k) {
    cout << ',';
    if (bound)
      cout << errorBound[k];
  }
  cout << endl;
}
int main(int argc, char **argv) {
  cout << "list,n,pairs,ranks,packed,global_or_packed,original_numbers,chosen,"
          "mode,selector,cut,"
          "f,a,g,b,tiebreak,errors_2,errors_4,errors_8,errors_16,minimum_"
          "rules\n";
  U n = 2048;
  run("global", n, evaluate(n, {0, 0, 8, 4, false, 65537, 7927}));
  Rule planted{4, 743, 8, 6, true, 163, 249};
  Ranks original = evaluate(n, planted);
  run("gap", n, original);
  run("gap-ties", n, evaluate(n, {4, 743, 8, 6, false, 163, 249}));
  run("sum", n, evaluate(n, {3, 1580, 7, 8, true, 347, 103}));
  run("xor", n, evaluate(n, {5, 653, 6, 11, true, 1933, 1}));
  mt19937 rng(213);
  Ranks ids = indices(n);
  for (U i = n; i > 1; --i)
    swap(ids[i - 1], ids[rng() % i]);
  Ranks permuted;
  for (U x = 0; x < n; ++x)
    for (U y = x + 1; y < n; ++y) {
      U a = min(ids[x], ids[y]), b = max(ids[x], ids[y]);
      permuted.push_back(original[a * (2 * n - a - 1) / 2 + b - a - 1]);
    }
  run("gap-shuffled-ids", n, permuted);
  run("gap-ties-shuffled-ids", n,
      remap(evaluate(n, {4, 743, 8, 6, false, 163, 249}), ids));
  swap(permuted[0], permuted[7]);
  run("gap-one-swap", n, permuted);
  for (U i = original.size(); i > 1; --i)
    swap(original[i - 1], original[rng() % i]);
  run("shuffled-ranks", n, original);
  for (int i = 1; i <= 5; ++i) {
    int cut = 100 + int(rng() % 300);
    if (i == 3)
      cut *= 2;
    for (int j = 0; j < 4; ++j) {
      Rule t{i,
             cut,
             1 + int(rng() % N),
             1 + int(rng() % N),
             bool(j % 2),
             1 + I(rng() % 100),
             1 + I(rng() % 100)};
      run("seed-" + to_string(i) + "-" + to_string(j), 512, evaluate(512, t));
    }
  }
  for (int i = 1; i < argc; ++i) {
    ifstream src(argv[i]);
    require(bool(src));
    Ranks r;
    for (U x; src >> x;)
      r.push_back(x);
    run(argv[i], 120, r, true);
  }
}
