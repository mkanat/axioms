// g++ -std=c++20 -O3 -Wall -Wextra discover.cpp -o discover
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
using I = int64_t;
using Wide = __int128;
using U = uint32_t;
using List = vector<U>;
using Bytes = vector<uint8_t>;

void check(bool ok) {
  if (!ok)
    throw runtime_error("rank check failed");
}
U pairs(U n) { return n * (n - 1) / 2; }
U index(U a, U b, U n) {
  if (a > b)
    swap(a, b);
  return a * (2 * n - a - 1) / 2 + b - a - 1;
}
List positions(U n) {
  List p(n);
  iota(p.begin(), p.end(), 0);
  return p;
}

// Number scores densely starting at zero. Regeneration needs no original ranks.
template <class Score> List dense(U n, Score score) {
  vector<Wide> values;
  values.reserve(pairs(n));
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++)
      values.push_back(score(a, b));
  List order = positions(values.size()), r(order.size());
  sort(order.begin(), order.end(),
       [&](U i, U j) { return values[i] < values[j]; });
  U rank = 0, prev = order.front();
  for (U i : order) {
    rank += values[i] != values[prev];
    r[i] = rank;
    prev = i;
  }
  return r;
}

constexpr array names{"0",       "x",    "y",     "sum",  "gap",
                      "product", "sum2", "diff2", "gap2", "sum3",
                      "diff3",   "gap3", "xor"};
using Features = array<I, names.size()>;
Features terms(I a, I b) {
  I x = min(a, b) + 1, y = max(a, b) + 1, g = y - x;
  return {0,
          x,
          y,
          x + y,
          g,
          x * y,
          x * x + y * y,
          y * y - x * x,
          g * g,
          x * x * x + y * y * y,
          y * y * y - x * x * x,
          g * g * g,
          x ^ y};
}
struct Fraction {
  I u, v;
  int cmp(Fraction z) const {
    Wide a = Wide(u) * z.v, b = Wide(v) * z.u;
    return (a > b) - (a < b);
  }
};
struct Candidate {
  U f, g;
  I s, t;
  Fraction low{0, 1}, high{1, 0};
  optional<Fraction> forced{};
  // Test A + z B > 0, or A + z B = 0 for a tie. z must be positive.
  bool accept(const Features &d, bool tie) {
    I a = s * d[f], b = t * d[g];
    if (!b)
      return tie ? a == 0 : a > 0;
    Fraction bound = b < 0 ? Fraction{a, -b} : Fraction{-a, b};
    if (tie) {
      if (forced && forced->cmp(bound) != 0)
        return false;
      forced = bound;
    } else if (b > 0 && low.cmp(bound) < 0)
      low = bound;
    else if (b < 0 && high.cmp(bound) > 0)
      high = bound;
    return forced ? forced->cmp(low) > 0 && forced->cmp(high) < 0
                  : low.cmp(high) < 0;
  }
  Fraction ratio() const {
    Fraction a = forced.value_or(Fraction{low.u + high.u, low.v + high.v});
    I divisor = gcd(a.u, a.v);
    return {s * a.v / divisor,
            g ? t * a.u / divisor : 0}; // coefficients for f and g
  }
};
vector<Candidate> dictionary() {
  vector<Candidate> options;
  for (U g = 0; g < names.size(); g++)
    for (U f = g + 1; f < names.size(); f++)
      for (int s : {1, -1})
        for (int t : {1, -1})
          if (g || t == 1)
            options.push_back({f, g, s, t});
  return options;
}

// Put packed pairs into buckets so only adjacent constraints are needed.
struct Order {
  List ordered, ends;
  Order(U n, const List &r)
      : ordered(r.size()), ends(*max_element(r.begin(), r.end()) + 1, 0) {
    for (U v : r)
      ends[v]++;
    U start = 0;
    for (U &count : ends) {
      check(count > 0);
      U old = count;
      count = start;
      start += old;
    }
    U i = 0;
    for (U a = 0; a < n; a++)
      for (U b = a + 1; b < n; b++)
        ordered[ends[r[i++]]++] = (a << 16) | b;
  }
  optional<Candidate> fit(const List &p, U stride, U offset) const {
    vector<Candidate> options = dictionary();
    auto row = [&](U code) { return terms(p[code >> 16], p[code & 65535]); };
    U rank = 0;
    for (U i = 1; i < ordered.size(); i++) {
      bool tie = i != ends[rank];
      if (!tie)
        rank++;
      if (i % stride != offset)
        continue;
      Features prev = row(ordered[i - 1]), cur = row(ordered[i]), d;
      for (U k = 0; k < d.size(); k++)
        d[k] = cur[k] - prev[k];
      erase_if(options, [&](Candidate &x) { return !x.accept(d, tie); });
      if (options.empty())
        return nullopt;
    }
    return options.front();
  }
};

vector<List> orders(U n, const List &r, const Order &o) {
  vector<List> all;
  auto add = [&](List sorted) {
    for (int reverse_order = 0; reverse_order < 2; reverse_order++) {
      List p(n);
      for (U i = 0; i < n; i++)
        p[sorted[i]] = i;
      if (find(all.begin(), all.end(), p) == all.end())
        all.push_back(p);
      reverse(sorted.begin(), sorted.end());
    }
  };
  List ids = positions(n);
  add(ids);
  vector<I> totals(n);
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++) {
      U v = r[index(a, b, n)];
      totals[a] += v;
      totals[b] += v;
    }
  stable_sort(ids.begin(), ids.end(),
              [&](U a, U b) { return totals[a] < totals[b]; });
  add(ids);
  // Small lists allow trying every anchor.
  List anchors;
  if (n <= 128)
    anchors = positions(n);
  else
    for (U code : {o.ordered.front(), o.ordered.back()}) {
      anchors.push_back(code >> 16);
      anchors.push_back(code & 65535);
    }
  for (U anchor : anchors) {
    auto key = [&](U a) {
      return a == anchor ? 0 : r[index(a, anchor, n)] + 1;
    };
    ids = positions(n);
    stable_sort(ids.begin(), ids.end(),
                [&](U a, U b) { return key(a) < key(b); });
    add(ids);
  }
  return all;
}

struct Writer {
  Bytes b;
  U used = 0;
  void put(uint64_t v, U width) {
    for (U k = 0; k < width; k++) {
      if (!used)
        b.push_back(0);
      b.back() |= ((v >> k) & 1) << used;
      used = (used + 1) % 8;
    }
  }
};
struct Reader {
  const Bytes &b;
  size_t bit = 0;
  uint64_t get(U width) {
    uint64_t v = 0;
    for (U k = 0; k < width; k++, bit++)
      v |= uint64_t((b.at(bit / 8) >> (bit % 8)) & 1) << k;
    return v;
  }
};
constexpr U magic = 0x31524446;
Writer header(U n, U mode) {
  Writer w;
  w.put(magic, 32);
  w.put(n, 16);
  w.put(mode, 8);
  return w;
}
Bytes literal(U n, const List &r) {
  Writer w = header(n, 0);
  U width = bit_width(*max_element(r.begin(), r.end()));
  w.put(width, 8);
  for (U v : r)
    w.put(v, width);
  return w.b;
}
List evaluate(const List &p, U f, U g, I a, I b) {
  return dense(p.size(), [&](U i, U j) {
    auto t = terms(p[i], p[j]);
    return Wide(a) * t[f] + Wide(b) * t[g];
  });
}
Bytes encode(U n, const List &r, const Bytes &raw) {
  Order order(n, r);
  auto guesses = orders(n, r, order);
  Bytes best = raw;
  // Start with exact fits. If none succeeds, try five disjoint subsets.
  for (U stride : {1, 5})
    for (auto &p : guesses)
      for (U offset = 0; offset < stride; offset++) {
        auto c = order.fit(p, stride, offset);
        if (!c)
          continue;
        bool permuted = p != positions(n);
        auto [a, b] = c->ratio();
        bool direct = stride == 1 && order.ends.size() == r.size() &&
                      c->f == 7 && c->g == 4 && a > 0 && b > 0;
        Writer w = header(n, 1 + permuted + 2 * (stride > 1) + 4 * direct);
        w.put(c->f, 8);
        w.put(c->g, 8);
        w.put(a, 64);
        w.put(b, 64);
        if (permuted)
          for (U v : p)
            w.put(v, bit_width(n - 1));
        if (stride == 1)
          return w.b.size() < raw.size() ? w.b : raw;
        List pred = evaluate(p, c->f, c->g, a, b);
        U missed = 0;
        for (U i = 0; i < r.size(); i++)
          missed += pred[i] != r[i];
        if (w.b.size() + 4 + 8 * missed >= best.size())
          continue;
        w.put(missed, 32);
        for (U i = 0; i < r.size(); i++)
          if (pred[i] != r[i]) {
            w.put(i, 32);
            w.put(r[i], 32);
          }
        best = std::move(w.b);
      }
  return best;
}
// Number of pairs with smaller score, when there are no ties.
U single_rank(U n, U x, U y, I a, I b) {
  auto at = [&](Wide t) { return t * (a * t + b); };
  if (x > y)
    swap(x, y);
  Wide limit = at(y) - at(x);
  U rank = 0;
  for (U i = 1, j = 1; i < n; i++) {
    j = max(i, j);
    while (j < n && at(j + 1) - at(i) < limit)
      ++j;
    rank += j - i;
  }
  return rank;
}
List decode(const Bytes &data) {
  Reader reader{data};
  check(reader.get(32) == magic);
  U n = reader.get(16), mode = reader.get(8);
  if (!mode) {
    U width = reader.get(8);
    List r(pairs(n));
    for (U &v : r)
      v = reader.get(width);
    cout << "literal,0,0,0,0,0";
    return r;
  }
  U f = reader.get(8), g = reader.get(8);
  I a = reader.get(64), b = reader.get(64);
  List p = positions(n);
  if (mode % 2 == 0)
    for (U &v : p)
      v = reader.get(bit_width(n - 1));
  cout << (mode % 2 == 0 ? "permuted" : "ordered") << ',' << names[f] << ','
       << a << ',' << names[g] << ',' << b;
  bool direct = mode > 4;
  if (direct)
    mode -= 4;
  List r = evaluate(p, f, g, a, b);
  if (direct) {
    mt19937 query(98765);
    for (int k = 0; k < 4096; k++) {
      U i = query() % n, j = query() % (n - 1);
      j += (i <= j);
      check(single_rank(n, p[i] + 1, p[j] + 1, a, b) == r[index(i, j, n)]);
    }
  }
  U missed = mode > 2 ? reader.get(32) : 0;
  cout << ',' << missed;
  for (U j = 0; j < missed; j++) {
    U i = reader.get(32);
    r.at(i) = reader.get(32);
  }
  return r;
}
void run(const string &label, U n, const List &r) {
  check(n >= 2 && n <= 8192 && r.size() == pairs(n));
  U q = *max_element(r.begin(), r.end()) + 1;
  check(q <= pairs(n));
  auto raw = literal(n, r);
  auto encoded = encode(n, r, raw);
  cout << label << ',' << n << ',' << r.size() << ',' << q << ',' << raw.size()
       << ',' << encoded.size() << ',';
  auto rebuilt = decode(encoded);
  check(rebuilt == r);
  cout << endl;
}
void permute(List &p, mt19937 &rng);
// Disjoint sets of pairs whose equalities and inequalities are inconsistent
// with every candidate for a given numbering.
U lower_bound_on_errors(const Order &o, const List &p) {
  static const auto all = dictionary();
  auto options = all;
  auto row = [&](U code) { return terms(p[code >> 16], p[code & 65535]); };
  Features prev = row(o.ordered[0]);
  U rank = 0, conflicts = 0;
  for (U i = 1; i < o.ordered.size(); i++) {
    bool tie = i != o.ends[rank];
    if (!tie)
      ++rank;
    Features cur = row(o.ordered[i]), d;
    if (options.empty())
      options = all;
    else {
      for (U k = 0; k < d.size(); k++)
        d[k] = cur[k] - prev[k];
      erase_if(options, [&](Candidate &x) { return !x.accept(d, tie); });
      if (options.empty())
        ++conflicts;
    }
    prev = cur;
  }
  return conflicts;
}
void observed(const string &name) {
  ifstream src(name);
  List r;
  U n = 120;
  for (U x; src >> x;)
    r.push_back(x);
  check(r.size() == pairs(n));
  run(name, n, r);
  Order o(n, r);
  auto guesses = orders(n, r, o);
  // Permute equal-rank pairs so consecutive pairs rarely share an endpoint.
  mt19937 rng(543);
  U start = 0;
  for (U end : o.ends) {
    for (U i = end; i > start + 1; i--)
      swap(o.ordered[i - 1], o.ordered[start + rng() % (i - start)]);
    start = end;
  }
  U minimum = r.size();
  for (auto &p : guesses)
    minimum = min(minimum, lower_bound_on_errors(o, p));
  cerr << name << ',' << guesses.size() << ',' << minimum << '\n';
}
void file(const string &name, const string &path) {
  ifstream src(path, ios::binary);
  Bytes b(istreambuf_iterator<char>{src}, {});
  Reader reader{b};
  check(reader.get(32) == 0x31305253);
  U n = reader.get(32);
  reader.get(8);
  check(n >= 2 && n <= 8192 && reader.get(8) == 4 &&
        b.size() == 10 + (pairs(n) + 1) / 2);
  List r(pairs(n));
  for (U &v : r)
    v = reader.get(4);
  run(name, n, r);
}
void permute(List &p, mt19937 &rng) {
  for (U i = p.size(); i > 1; i--)
    swap(p[i - 1], p[rng() % i]);
}

int main(int argc, char **argv) {
  cout << "list,entities,pairs,distinct,packed_bytes,chosen_bytes,layout,term1,"
          "weight1,term2,weight2,replacements\n";
  U n = 2048;
  mt19937 rng(334479);
  List p = positions(n);
  auto curved = [&](U a, U b) {
    auto position = [](I x) { return x * (65537 * x + 7927); };
    return abs(position(p[a] + 1) - position(p[b] + 1));
  };
  run("quadratic", n, dense(n, curved));
  permute(p, rng);
  List unique = dense(n, curved);
  run("quadratic-shuffled-ids", n, unique);
  auto product =
      dense(n, [&](U a, U b) { return (p[a] + 112) * (p[b] + 112); });
  run("translated-product", n, product);
  auto cubic = dense(n, [&](U a, U b) {
    auto position = [](I x) { return x * x * x + 37 * x * x; };
    return abs(position(p[a] + 1) - position(p[b] + 1));
  });
  run("cubic", n, cubic);
  auto tied = dense(n, [&](U a, U b) { return abs(I(p[a]) - I(p[b])); });
  run("uniform-spacing", n, tied);
  auto fourth = dense(n, [&](U a, U b) {
    auto position = [](I x) { return x * x * x * x; };
    return abs(position(p[a] + 1) - position(p[b] + 1));
  });
  run("fourth-power", n, fourth);
  swap(unique.at(11), unique.at(31));
  run("two-swapped", n, unique);
  permute(unique, rng);
  run("distinct-shuffled-ranks", n, unique);
  permute(product, rng);
  run("product-shuffled-ranks", n, product);
  cerr << "list,numberings,corrections_required\n";
  for (int i = 1; i < argc; i++)
    if (string(argv[i]).ends_with(".txt"))
      observed(argv[i]);
    else
      file(argv[i], argv[i]);
}
