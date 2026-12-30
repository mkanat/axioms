// Learn tests on two Entity numbers and a short arithmetic rule at each leaf.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <numeric>
#include <random>
#include <sstream>
#include <vector>
using namespace std;

using Bytes = vector<uint8_t>;
using Hist = array<int, 16>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("invalid rank file or failed round trip");
}
int dimension(const Bytes &data) {
  check(data.size() >= 10 && string(data.begin(), data.begin() + 4) == "SR01" &&
        !data[6] && !data[7] && data[8] == 16 && data[9] == 4);
  int n = data[4] + 256 * data[5];
  check(n >= 8 && n <= 16000);
  return n;
}
int index(int n, int a, int b) { return a * (2 * n - a - 1) / 2 + b - a - 1; }
int value(const Bytes &data, int k) {
  return (data[10 + k / 2] >> (4 * (k % 2))) & 15;
}
int u(int a) { return (a * (a - 1) / 2) & 15; }
int feature(int k, int a, int b) {
  switch (k) {
  case 0:
    return a;
  case 1:
    return b;
  case 2:
    return b - a;
  case 3:
    return a + b;
  case 4:
    return a ^ b;
  case 5:
    return a * b;
  case 6:
    return a & b;
  case 7:
    return a | b;
  case 8:
    return popcount(unsigned(a ^ b));
  case 9:
    return bit_width(unsigned(a ^ b));
  case 10:
    return u(a);
  case 11:
    return u(b);
  case 12:
    return u(a) * b;
  case 13:
    return a * u(b);
  case 14:
    return u(a) * u(b);
  case 15:
    return 2 * a + b;
  case 16:
    return 2 * b + a;
  case 17:
    return 3 * a + b;
  case 18:
    return 3 * b + a;
  default:
    throw runtime_error("unknown feature");
  }
}
const char *names[] = {
    "a",       "b",       "(b-a)",   "(a+b)",         "(a^b)",
    "a*b",     "(a&b)",   "(a|b)",   "popcount(a^b)", "width(a^b)",
    "U(a)",    "U(b)",    "U(a)*b",  "a*U(b)",        "U(a)*U(b)",
    "(2*a+b)", "(2*b+a)", "(3*a+b)", "(3*b+a)"};

struct Rule {
  int c = 0;
  Bytes terms;
  void add(int i, int w) {
    if (w & 15)
      terms.push_back(((w & 15) << 4) + i);
  }
  int eval(int a, int b) const {
    int r = c;
    for (int t : terms)
      r += (t >> 4) * (feature(t & 15, a, b) & 15);
    return r & 15;
  }
  string str() const {
    ostringstream s;
    s << c;
    for (int t : terms)
      s << "+" << (t >> 4) << "*" << names[t & 15];
    return s.str();
  }
};

// For a consecutive 3x3 square, convert first along a and then along b
// to coefficients of 1, x, x(x-1)/2 about zero.
void fit(int &v, int &w, int &z, int x) {
  z = (z - 2 * w + v) & 15;
  w = (w - v - x * z) & 15;
  v = (v - x * w - u(x) * z) & 15;
}
Rule interpolate(const Bytes &data, int n, int a, int b) {
  int m[3][3];
  for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j)
      m[i][j] = value(data, index(n, a + i, b + j));
  for (int j = 0; j < 3; ++j)
    fit(m[0][j], m[1][j], m[2][j], a);
  for (auto &row : m)
    fit(row[0], row[1], row[2], b);
  Rule r{m[0][0], {}};
  int keys[3][3] = {{-1, 1, 11}, {0, 5, 13}, {10, 12, 14}};
  for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j)
      if (i + j)
        r.add(keys[i][j], m[i][j]);
  return r;
}
struct Point {
  int a, b, y;
};

// Fit a linear combination of two features by voting for the intercept.
// Refit on unexplained pairs so a minority rule can enter the pool.
vector<Rule> candidates(const vector<Point> &sample, const Bytes &data, int n) {
  vector<Rule> pool(1);
  vector<Point> rest = sample;
  for (int step = 0; step < 8 && rest.size() >= 128; ++step) {
    int count = min(2048, int(rest.size()));
    array<Bytes, 12> cols;
    Bytes y;
    for (int i = 0; i < count; ++i) {
      auto [a, b, v] = rest[i];
      y.push_back(v);
      for (int j = 0; j < 12; ++j)
        cols[j].push_back(feature(j, a, b) & 15);
    }
    int best = -1;
    Rule rule;
    Bytes tmp(count);
    // Two arbitrary features, or a, b and one additional feature.
    for (int x = 0; x < 12; ++x)
      for (int z = x + 1; z < 12; ++z)
        for (int w = 0; w < (x == 0 && z >= 4 ? 16 : 1); ++w)
          for (int p = 0; p < 16; ++p) {
            for (int i = 0; i < count; ++i)
              tmp[i] = y[i] - p * cols[x][i] - w * cols[1][i];
            for (int q = (w != 0); q < 16; ++q) {
              Hist votes{};
              for (int i = 0; i < count; ++i)
                ++votes[(tmp[i] - q * cols[z][i]) & 15];
              int c = max_element(votes.begin(), votes.end()) - votes.begin();
              int score = votes[c] * 4 - (p != 0) - (q != 0) - (w != 0);
              if (score > best) {
                best = score;
                rule = {c, {}};
                rule.add(x, p);
                rule.add(1, w);
                rule.add(z, q);
              }
            }
          }
    for (int i = 0; i < 64; ++i) {
      auto [a, b, v] = rest[i];
      if (a + 2 >= b || b + 2 >= n)
        continue;
      Rule r = interpolate(data, n, a, b);
      int hits = 0;
      for (int j = 0; j < count; ++j)
        hits += r.eval(rest[j].a, rest[j].b) == y[j];
      int score = 4 * hits - int(r.terms.size());
      if (score > best) {
        best = score;
        rule = r;
      }
    }
    if (best < count / 2)
      break;
    pool.push_back(rule);
    erase_if(rest, [&](Point t) { return t.y == rule.eval(t.a, t.b); });
  }
  return pool;
}

// Code 0 denotes a threshold on the feature, codes 1..31 test
// individual bits and larger codes select a modulus.
struct Test {
  int k = 0, code = 0, cut = 0;
  int bin(int a, int b) const {
    int x = feature(k, a, b);
    if (!code)
      return x;
    if (code < 32)
      return (x >> (code - 1)) & 1;
    return x % (code - 32);
  }
  bool left(int a, int b) const { return bin(a, b) < cut; }
  string str() const {
    string s = names[k];
    if (code >= 32)
      s += "%" + to_string(code - 32);
    else if (code)
      s = "bit" + to_string(code - 1) + "(" + s + ")";
    return s + "<" + to_string(cut);
  }
};
struct Node {
  Rule rule;
  Test test;
  unique_ptr<Node> l, r;
  Hist counts{}, base{};
  Node &leaf(int a, int b) {
    Node *p = this;
    while (p->l)
      p = p->test.left(a, b) ? p->l.get() : p->r.get();
    return *p;
  }
  string str() const {
    if (!l)
      return rule.str();
    return "(" + test.str() + " ? " + l->str() + " : " + r->str() + ")";
  }
};
struct Search {
  int n;
  vector<Point> sample;
  vector<Rule> pool;
  vector<Bytes> errors;
  vector<double> xlogx;
  vector<Test> tests;
  Search(const Bytes &data, int n) : n(n) {
    mt19937 g(837);
    auto point = [&](int a, int b) {
      sample.push_back({a, b, value(data, index(n, a, b))});
    };
    if (n * (n - 1) / 2 <= 32768) {
      for (int a = 0; a < n; ++a)
        for (int b = a + 1; b < n; ++b)
          point(a, b);
      shuffle(sample.begin(), sample.end(), g);
    } else {
      while (sample.size() < 32768) {
        int a = g() % n, b = g() % n;
        if (a != b)
          point(min(a, b), max(a, b));
      }
    }
    pool = candidates(sample, data, n);
    for (auto &rule : pool) {
      Bytes e;
      for (auto [a, b, y] : sample)
        e.push_back((y - rule.eval(a, b)) & 15);
      errors.push_back(move(e));
    }
    xlogx.resize(sample.size() + 1);
    for (int i = 1; i <= int(sample.size()); ++i)
      xlogx[i] = i * log2(i);
    for (int k = 0; k < 19; ++k) {
      if (k >= 10 && k < 15)
        continue;
      if (k < 4)
        tests.push_back({k, 0});
      for (int i = 0; i < 15; ++i)
        tests.push_back({k, i + 1});
      for (int m : {3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16})
        tests.push_back({k, m + 32});
    }
  }
  double bits(const Hist &h, int total, int j) const {
    double b = xlogx[total] + 8 * pool[j].terms.size();
    for (int v : h)
      b -= xlogx[v];
    return b;
  }
  void grow(Node &node, const vector<int> &ids, int depth) {
    int size = ids.size(), nr = pool.size();
    vector<Hist> total(nr);
    double best = 1e20;
    for (int j = 0; j < nr; ++j) {
      for (int i : ids)
        ++total[j][errors[j][i]];
      double cost = bits(total[j], size, j);
      if (cost < best) {
        best = cost;
        node.rule = pool[j];
      }
    }
    if (depth == 6 || size < 128 || best < 80)
      return;
    best -= 80;
    vector<int> bins(sample.size());
    for (Test t : tests) {
      int width = t.code == 0   ? n * (t.k == 3 ? 2 : 1)
                  : t.code < 32 ? 2
                                : t.code - 32;
      vector<int> freq(width);
      for (int i : ids) {
        auto [a, b, y] = sample[i];
        int x = t.bin(a, b);
        bins[i] = x;
        ++freq[bins[i]];
      }
      if (*max_element(freq.begin(), freq.end()) == size)
        continue;
      vector<double> left(width, 1e20), right(width, 1e20);
      for (int j = 0; j < nr; ++j) {
        vector<Hist> by_bin(width);
        for (int i : ids)
          ++by_bin[bins[i]][errors[j][i]];
        Hist l{}, r = total[j];
        int cnt = 0;
        for (int b = 0; b < width - 1; ++b) {
          if (!freq[b])
            continue;
          cnt += freq[b];
          for (int y = 0; y < 16; ++y) {
            l[y] += by_bin[b][y];
            r[y] -= by_bin[b][y];
          }
          if (cnt < 48 || size - cnt < 48)
            continue;
          left[b] = min(left[b], bits(l, cnt, j));
          right[b] = min(right[b], bits(r, size - cnt, j));
          if (left[b] + right[b] < best) {
            best = left[b] + right[b];
            node.test = t;
            node.test.cut = b + 1;
          }
        }
      }
    }
    if (!node.test.cut)
      return;
    vector<int> l, r;
    for (int i : ids) {
      auto [a, b, y] = sample[i];
      (node.test.left(a, b) ? l : r).push_back(i);
    }
    node.l = make_unique<Node>();
    node.r = make_unique<Node>();
    grow(*node.l, l, depth + 1);
    grow(*node.r, r, depth + 1);
  }
};

// Refit the intercept to the modal residual and compare subtrees
// bottom-up using full counts. Final selection uses actual encoded bytes.
double prune(Node &node) {
  auto &h = node.counts;
  int offset = max_element(h.begin(), h.end()) - h.begin();
  rotate(h.begin(), h.begin() + offset, h.end());
  node.rule.c = (node.rule.c + offset) & 15;
  int n = accumulate(h.begin(), h.end(), 0);
  double cost = 8 * (4 + node.rule.terms.size()) + n * log2(n) - 24;
  for (int f : h)
    if (f)
      cost += 24 - f * log2(f);
  if (node.l) {
    double split = 32 + prune(*node.l) + prune(*node.r);
    if (split < cost)
      return split;
    node.l.reset();
    node.r.reset();
  }
  return cost;
}

void collect(Node &root, const Bytes &data, int n) {
  int k = 0;
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b) {
      int v = value(data, k++);
      Node *p = &root;
      for (;;) {
        ++p->counts[(v - p->rule.eval(a, b)) & 15];
        if (!p->l)
          break;
        p = p->test.left(a, b) ? p->l.get() : p->r.get();
      }
    }
  prune(root);
}

// Each leaf has a separate distribution over residuals. Share one rANS
// state across all leaves so a route needs no stream length or offset.
constexpr unsigned precision = 22, scale = 1u << precision;
constexpr uint64_t low = uint64_t(1) << 47;
void put(Bytes &out, unsigned x, int len) {
  for (int j = 0; j < len; ++j)
    out.push_back(x >> (8 * j));
}
unsigned take(const Bytes &in, size_t &pos, int len) {
  unsigned x = 0;
  for (int j = 0; j < len; ++j)
    x |= unsigned(in.at(pos++)) << (8 * j);
  return x;
}
struct Archive {
  Bytes bytes;
  int errors = 0, leaves = 0, formulas = 0, model = 0;
  void write(Node &node) {
    if (node.l) {
      auto [k, c, t] = node.test;
      put(bytes, 128 + k, 1);
      put(bytes, c, 1);
      put(bytes, t, 2);
      write(*node.l);
      write(*node.r);
      return;
    }
    ++leaves;
    auto &rule = node.rule;
    errors += accumulate(node.counts.begin() + 1, node.counts.end(), 0);
    formulas += 2 + rule.terms.size();
    put(bytes, rule.c, 1);
    put(bytes, rule.terms.size(), 1);
    for (int t : rule.terms)
      put(bytes, t, 1);
    int mask = 0;
    for (int i = 0; i < 16; ++i)
      if (node.counts[i])
        mask |= 1 << i;
    check(mask != 0);
    put(bytes, mask, 2);
    int remaining = scale,
        mass = accumulate(node.counts.begin(), node.counts.end(), 0);
    for (int i = 0; i < 16; ++i) {
      node.base[i] = scale - remaining;
      int f = node.counts[i];
      if (!f)
        continue;
      int active = popcount(unsigned(mask) >> i);
      int length = 1 + int(int64_t(remaining - active) * f / mass);
      if (active > 1)
        put(bytes, length, 3);
      node.counts[i] = length;
      remaining -= length;
      mass -= f;
    }
    check(!remaining);
  }
  Archive(Node &tree, const Bytes &input, int n)
      : bytes(input.begin(), input.begin() + 10) {
    int k = n * (n - 1) / 2;
    write(tree);
    model = bytes.size();
    uint64_t state = low;
    for (int a = n - 2; a >= 0; --a)
      for (int b = n - 1; b > a; --b) {
        Node &p = tree.leaf(a, b);
        int e = (value(input, --k) - p.rule.eval(a, b)) & 15;
        unsigned f = p.counts[e];
        while (state >= ((low >> precision) << 8) * f) {
          bytes.push_back(state & 255);
          state >>= 8;
        }
        state = ((state / f) << precision) + state % f + p.base[e];
      }
    put(bytes, state, 4);
    put(bytes, state >> 32, 4);
  }
};
void read(Node &p, const Bytes &code, size_t &pos) {
  int tag = take(code, pos, 1);
  if (tag >= 128) {
    p.test = {tag - 128, int(take(code, pos, 1)), int(take(code, pos, 2))};
    p.l = make_unique<Node>();
    p.r = make_unique<Node>();
    read(*p.l, code, pos);
    read(*p.r, code, pos);
    return;
  }
  p.rule.c = tag;
  int terms = take(code, pos, 1);
  for (int i = 0; i < terms; ++i)
    p.rule.terms.push_back(take(code, pos, 1));
  int mask = take(code, pos, 2);
  int remaining = scale;
  for (int i = 0; i < 16; ++i) {
    p.base[i] = scale - remaining;
    if (mask >> i & 1) {
      p.counts[i] = (mask >> i) > 1 ? int(take(code, pos, 3)) : remaining;
      remaining -= p.counts[i];
    }
  }
  check(!remaining);
}
Bytes decode(const Bytes &code) {
  int n = dimension(code);
  Bytes out(code.begin(), code.begin() + 10);
  Node root;
  size_t pos = 10;
  read(root, code, pos);
  size_t end = code.size() - 8, start = end;
  uint64_t state = take(code, start, 4);
  state |= uint64_t(take(code, start, 4)) << 32;
  int k = 0;
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b) {
      Node &p = root.leaf(a, b);
      int x = state & (scale - 1), e = 0;
      while (e < 15 && p.base[e + 1] <= x)
        ++e;
      state = (state >> precision) * p.counts[e] + x - p.base[e];
      while (state < low) {
        check(end > pos);
        state = (state << 8) + code.at(--end);
      }
      int v = (p.rule.eval(a, b) + e) & 15;
      if (k++ % 2)
        out.back() |= v << 4;
      else
        out.push_back(v);
    }
  check(end == pos && state == low);
  return out;
}

// Preserve every branch, but replace its formulas with the same rule.
// Recompute the residual tables without changing any thresholds or intercepts.
void force_rule(Node &node, const Rule &rule) {
  node.counts = {};
  if (!node.l) {
    node.rule = rule;
    return;
  }
  force_rule(*node.l, rule);
  force_rule(*node.r, rule);
}
size_t fixed_size(Node &tree, const Rule &rule, const Bytes &data, int n) {
  force_rule(tree, rule);
  int k = 0;
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b)
      ++tree.leaf(a, b).counts[(value(data, k++) - rule.eval(a, b)) & 15];
  Archive fixed(tree, data, n);
  check(decode(fixed.bytes) == data);
  return fixed.bytes.size();
}

int main(int argc, char **argv) {
  cout << "file,packed,baseline,chosen,baseline_errors,errors,leaves,selectors,"
          "formulas,model,residual,program,fixed_rule_bytes\n";
  for (int i = 1; i < argc; ++i) {
    ifstream f(argv[i], ios::binary);
    Bytes data(istreambuf_iterator<char>(f), {});
    int n = dimension(data);
    check(data.size() == 10 + (size_t(n) * (n - 1) + 3) / 4);
    Search search(data, n);
    vector<int> ids(search.sample.size());
    iota(ids.begin(), ids.end(), 0);
    Node tree, flat;
    search.grow(tree, ids, 0);
    collect(tree, data, n);
    flat.rule = tree.rule;
    flat.counts = tree.counts;
    Archive base(flat, data, n);
    check(decode(base.bytes) == data);
    auto split = tree.l ? make_unique<Archive>(tree, data, n) : nullptr;
    if (split)
      check(decode(split->bytes) == data);
    bool win = split && split->bytes.size() < base.bytes.size();
    auto &chosen = win ? *split : base;
    string program = (win ? tree : flat).str();
    size_t fixed =
        win ? fixed_size(tree, flat.rule, data, n) : base.bytes.size();
    cout << argv[i] << ',' << data.size() << ',' << base.bytes.size() << ','
         << chosen.bytes.size() << ',' << base.errors << ',' << chosen.errors
         << ',' << chosen.leaves << ',' << 4 * (chosen.leaves - 1) << ','
         << chosen.formulas << ',' << chosen.model << ','
         << chosen.bytes.size() - chosen.model << ',' << program << ',' << fixed
         << endl;
  }
}
