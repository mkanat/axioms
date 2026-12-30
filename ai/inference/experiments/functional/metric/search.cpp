// Fit sums of hierarchical functions to exact four-bit ranks.
// Files used here are trusted products of the experiment.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#include <zstd.h>

using namespace std;
using Bytes = vector<uint8_t>;
using Scores = vector<int16_t>; // units of one eighth
static constexpr int unit = 8;
struct Table {
  int n;
  Bytes d; // symmetric, rank 1 to 16, diagonal 0
  explicit Table(int n) : n(n), d(n * n) {}
  void put(int i, int j, int value) { d[i * n + j] = d[j * n + i] = value; }
};

Table load(const string &filename) {
  ifstream in(filename, ios::binary);
  Bytes file((istreambuf_iterator<char>(in)), {});
  assert(file.size() == 9359021 && file[4] + 256 * file[5] == 6119);
  Table t(6119);
  int k = 0;
  for (int i = 0; i < t.n; i++)
    for (int j = i + 1; j < t.n; j++, k++)
      t.put(i, j, 1 + ((file[10 + k / 2] >> (4 * (k % 2))) & 15));
  return t;
}

Table control(int mode, int seed = 82310) {
  Table t(4096);
  mt19937 rng(seed);
  vector<unsigned> a(t.n), b;
  iota(a.begin(), a.end(), 0);
  b = a;
  shuffle(a.begin(), a.end(), rng);
  shuffle(b.begin(), b.end(), rng);
  auto level = [](unsigned x, unsigned y) {
    return int((bit_width(x ^ y) + 1) / 2);
  };
  for (int i = 0; i < t.n; i++) {
    for (int j = i + 1; j < t.n; j++) {
      int u = level(a[i], a[j]);
      int v = level(b[i], b[j]);
      int value = mode == 0   ? u
                  : mode == 1 ? 2 * u + int((b[i] % 3) + (b[j] % 3))
                              : u + v;
      t.put(i, j, value);
    }
  }
  return t;
}

struct Merge {
  int a, b, delta;
};
using Tree = vector<Merge>;
enum Start { Zero, Means, Pivot };

Scores initial(const Table &t, Start method) {
  Scores h(t.n);
  if (method == Pivot) {
    for (int i = 0; i < t.n; i++)
      h[i] = unit * t.d[i];
  }
  if (method == Means) {
    vector<int> sums(t.n);
    int64_t total = 0;
    for (int i = 0; i < t.n; i++) {
      sums[i] =
          accumulate(t.d.begin() + i * t.n, t.d.begin() + (i + 1) * t.n, 0);
      total += sums[i];
    }
    double sum_effects = total / (2. * (t.n - 1));
    for (int i = 0; i < t.n; i++)
      h[i] = lround(unit * (sums[i] - sum_effects) / (t.n - 2));
  }
  return h;
}

// Pair scores from h_i + h_j plus the merge adjustment in each tree.
Scores pair_scores(const Scores &h) {
  int n = h.size();
  Scores out(n * n);
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
      out[i * n + j] = h[i] + h[j];
  return out;
}

void apply_tree(int n, Scores &pred, const Tree &tree) {
  vector<vector<int>> leaves(2 * n - 1);
  for (int i = 0; i < n; i++)
    leaves[i].push_back(i);
  int parent = n;
  for (auto [a, b, v] : tree) {
    auto &la = leaves[a], &lb = leaves[b];
    if (v)
      for (int x : la)
        for (int y : lb)
          pred[min(x, y) * n + max(x, y)] += v;
    if (la.size() < lb.size())
      la.swap(lb);
    auto &dst = leaves[parent++];
    dst.swap(la);
    dst.insert(dst.end(), lb.begin(), lb.end());
    vector<int>().swap(lb);
  }
}

// Average linkage via mutual nearest neighbors. Prefer the previous
// chain member in a tie, ensuring that the chain terminates.
Tree learn(const Table &t, const Scores &pred, int sign) {
  int n = t.n;
  vector<float> cost(n * n);
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
      cost[i * n + j] = cost[j * n + i] =
          sign * (unit * t.d[i * n + j] - pred[i * n + j]);
  vector<int> count(n, 1), id(n), chain;
  iota(id.begin(), id.end(), 0);
  Tree tree;
  while (int(tree.size()) < n - 1) {
    if (chain.empty()) {
      int a = 0;
      while (!count[a])
        ++a;
      chain.push_back(a);
    }
    int a = chain.back(),
        prev = chain.size() > 1 ? chain[chain.size() - 2] : -1, b = prev;
    auto row = &cost[a * n];
    for (int j = 0; j < n; j++)
      if (j != a && count[j] && (b == -1 || row[j] < row[b]))
        b = j;
    if (b != prev) {
      chain.push_back(b);
      continue;
    }
    chain.pop_back();
    chain.pop_back();
    int v = clamp<int>(lround(sign * row[b]), -32768, 32767);
    tree.push_back({id[a], id[b], v});
    id[a] = n + int(tree.size()) - 1;
    for (int j = 0; j < n; j++)
      if (count[j] && j != a && j != b) {
        float val = (row[j] * count[a] + cost[b * n + j] * count[b]) /
                    (count[a] + count[b]);
        row[j] = cost[j * n + a] = val;
      }
    count[a] += count[b];
    count[b] = 0;
  }
  return tree;
}

void put16(Bytes &out, int x) {
  out.push_back(x & 255);
  out.push_back((x >> 8) & 255);
}

int rank_of(int score) { return clamp((score + unit / 2) / unit, 1, 16); }

Bytes encode(const Table &t, Start method, const Scores &h,
             const vector<Tree> &trees, const Scores &p, int &errors) {
  int n = t.n;
  Bytes out = {'M', 'T', '0', '1'};
  put16(out, n);
  out.push_back(method);
  out.push_back(trees.size());
  if (method != Zero)
    for (int v : h)
      put16(out, v);
  for (auto &tree : trees)
    for (auto [a, b, v] : tree) {
      put16(out, a);
      put16(out, b);
      put16(out, v);
    }
  Bytes residual((n * (n - 1) / 2 + 1) / 2);
  errors = 0;
  int k = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++, k++) {
      int d = t.d[i * n + j] - rank_of(p[i * n + j]);
      errors += d != 0;
      residual[k / 2] |= (d & 15) << (4 * (k % 2));
    }
  if (errors) {
    size_t pos = out.size();
    out.resize(pos + ZSTD_compressBound(residual.size()));
    size_t z = ZSTD_compress(out.data() + pos, out.size() - pos,
                             residual.data(), residual.size(), 3);
    assert(!ZSTD_isError(z));
    out.resize(pos + z);
  }
  return out;
}

Table decode(const Bytes &file) {
  size_t pos = 4;
  auto get16 = [&]() {
    int x = file.at(pos) + 256 * file.at(pos + 1);
    pos += 2;
    return x >= 32768 ? x - 65536 : x;
  };
  int n = get16(), method = file.at(pos++), num = file.at(pos++);
  Scores h(n);
  if (method != Zero)
    for (auto &v : h)
      v = get16();
  auto p = pair_scores(h);
  for (int k = 0; k < num; k++) {
    Tree tree;
    for (int j = 0; j < n - 1; j++)
      tree.push_back({get16(), get16(), get16()});
    apply_tree(n, p, tree);
  }
  Bytes residual((n * (n - 1) / 2 + 1) / 2);
  if (pos < file.size()) {
    size_t z = ZSTD_decompress(residual.data(), residual.size(),
                               file.data() + pos, file.size() - pos);
    assert(z == residual.size());
  }
  Table t(n);
  int k = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++, k++) {
      int d = (residual[k / 2] >> (4 * (k % 2))) & 15;
      t.put(i, j, 1 + ((rank_of(p[i * n + j]) - 1 + d) & 15));
    }
  return t;
}

void run(const string &name, const Table &t, Start method, int last) {
  auto h = initial(t, method);
  auto p = pair_scores(h);
  vector<Tree> trees;
  for (int r = 0; r <= last; r++) {
    if (r) {
      trees.push_back(learn(t, p, r % 2 ? 1 : -1));
      apply_tree(t.n, p, trees.back());
    }
    int errors;
    Bytes file = encode(t, method, h, trees, p, errors);
    assert(decode(file).d == t.d);
    int model = 8 + (method != Zero) * 2 * t.n + 6 * r * (t.n - 1);
    cout << name << ',' << array{"zero", "means", "pivot"}[method] << ',' << r
         << ',' << errors << ',' << model << ',' << file.size() - model << ','
         << file.size() << endl;
    if (!errors)
      break;
  }
}

using Group = vector<int>;
// Peel maximal groups from two hidden nested families. An edge of weight
// one identifies one group, visible as the common closed neighborhood.
vector<Group> peel(const Table &t, int cap) {
  int n = t.n;
  Bytes left(n * n);
  vector<int> singles;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      left[i * n + j] = left[j * n + i] = cap - t.d[i * n + j];
      if (left[i * n + j] == 1)
        singles.push_back(i * n + j);
    }
  vector<Group> groups;
  while (!singles.empty()) {
    int edge = singles.back();
    singles.pop_back();
    if (left[edge] != 1)
      continue;
    int x = edge / n, y = edge % n;
    Group g;
    for (int i = 0; i < n; i++)
      if (i == x || i == y || (left[x * n + i] && left[y * n + i]))
        g.push_back(i);
    for (int i : g)
      for (int j : g)
        if (i < j) {
          if (!left[i * n + j]) {
            cerr << "inconsistent group " << groups.size() << " at " << x << ','
                 << y << ',' << i << ',' << j << " ranks";
            for (int a : {x, y})
              for (int b : {i, j})
                cerr << " " << int(t.d[a * n + b]);
            cerr << " and " << int(t.d[x * n + y]) << " " << int(t.d[i * n + j])
                 << endl;
            return {};
          }
          if (--left[i * n + j] == 1)
            singles.push_back(i * n + j);
          --left[j * n + i];
        }
    groups.push_back(move(g));
  }
  if (any_of(left.begin(), left.end(), [](int c) { return c != 0; }))
    return {};
  return groups;
}

// Try to express the extracted groups as one or two complete regular
// hierarchies. Use a bit for each binary choice in a base-2^k tree.
Bytes prefix_codes(int n, int cap, vector<Group> groups) {
  if (groups.empty())
    return {};
  int g = groups.size();
  sort(groups.begin(), groups.end(),
       [](auto &a, auto &b) { return a.size() > b.size(); });
  int branching = n / int(groups.front().size());
  if (branching < 2 || !has_single_bit(unsigned(branching)) ||
      !has_single_bit(unsigned(n)))
    return {};
  int bits = countr_zero(unsigned(branching)), width = countr_zero(unsigned(n));
  if (width % bits)
    return {};
  int height = width / bits, k = cap / height;
  if ((k != 1 && k != 2) || k * height != cap)
    return {};
  vector<vector<int>> incident(n), conflict(g);
  for (int i = 0; i < g; i++) {
    vector<int> overlap(i);
    for (int x : groups[i]) {
      for (int j : incident[x])
        overlap[j]++;
      incident[x].push_back(i);
    }
    for (int j = 0; j < i; j++)
      if (overlap[j] && (groups[i].size() == groups[j].size() ||
                         overlap[j] < int(groups[i].size()))) {
        conflict[i].push_back(j);
        conflict[j].push_back(i);
      }
  }
  vector<int> color(g, -1);
  for (int i = 0; i < g; i++)
    if (color[i] < 0) {
      color[i] = 0;
      vector<int> stack = {i};
      while (!stack.empty()) {
        int u = stack.back();
        stack.pop_back();
        for (int v : conflict[u]) {
          if (color[v] < 0) {
            color[v] = 1 - color[u];
            stack.push_back(v);
          }
          if (color[u] == color[v])
            return {};
        }
      }
    }
  Bytes file = {'P', 'F', '0', '1'};
  put16(file, n);
  file.push_back(bits);
  file.push_back(k);
  file.resize(8 + (k * n * width + 7) / 8);
  int pos = 64;
  for (int c = 0; c < k; c++) {
    vector<int> order(n);
    iota(order.begin(), order.end(), 0);
    vector<int> code(n);
    for (int i = g - 1; i >= 0; i--)
      if (color[i] == c) {
        // Stable sorting by membership at each level places each group
        // in a contiguous interval in the final order.
        stable_partition(order.begin(), order.end(), [&](int x) {
          return binary_search(groups[i].begin(), groups[i].end(), x);
        });
      }
    for (int i = 0; i < n; i++)
      code[order[i]] = i;
    for (int x : code)
      for (int j = 0; j < width; j++, pos++)
        file[pos / 8] |= ((x >> j) & 1) << (pos % 8);
  }
  return file;
}

bool verify_prefix(const Table &t, const Bytes &file) {
  if (file.empty())
    return false;
  int n = file[4] + 256 * file[5], bits = file[6], k = file[7],
      width = countr_zero(unsigned(n));
  if (t.n != n)
    return false;
  int pos = 64;
  vector<unsigned> code(n * k);
  for (auto &x : code)
    for (int j = 0; j < width; j++, pos++)
      x |= ((file[pos / 8] >> (pos % 8)) & 1) << j;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      int value = 0;
      for (int l = 0; l < k; l++)
        value +=
            (bit_width(code[n * l + i] ^ code[n * l + j]) + bits - 1) / bits;
      if (value != t.d[i * n + j])
        return false;
    }
  return true;
}

void test_groups(const Table &t, const string &name) {
  int cap = *max_element(t.d.begin(), t.d.end());
  auto groups = peel(t, cap);
  Bytes file = prefix_codes(t.n, cap, groups);
  if (verify_prefix(t, file)) {
    cout << name << ",prefix-codes," << int(file[7]) << ",0," << file.size()
         << ",0," << file.size() << endl;
  } else {
    cerr << name << " groups " << groups.size() << " failed prefix discovery"
         << endl;
  }
}

// No pair occurs in two quartets. A tree metric must have two equal
// largest sums over the three ways to divide each quartet into pairs.
void quartets(const Table &t, const vector<int> &ids, int &count,
              int &violations) {
  int m = ids.size() / 4;
  if (!(m % 2))
    --m;
  if (m <= 0)
    return;
  auto d = [&](int i, int j) { return t.d[ids[i] * t.n + ids[j]]; };
  for (int x = 0; x < m; x++)
    for (int y = 0; y < m; y++) {
      int a = x, b = m + y, c = 2 * m + (x + y) % m,
          e = 3 * m + (x + 2 * y) % m;
      array sums = {d(a, b) + d(c, e), d(a, c) + d(b, e), d(a, e) + d(b, c)};
      sort(sums.begin(), sums.end());
      count++;
      violations += sums[2] > sums[1];
    }
  for (int k = 0; k < 4; k++)
    quartets(t, vector<int>(ids.begin() + m * k, ids.begin() + m * (k + 1)),
             count, violations);
}

int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  cout << "input,initial,trees,mistakes,formula_bytes,correction_bytes,bytes"
       << endl;
  for (int mode = 0; mode < 5; mode++) {
    string name = array{"prefix", "additive", "sum", "graph", "vectors"}[mode];
    Table t = mode < 3 ? control(mode) : load(argv[mode - 2]);
    vector<int> ids(t.n);
    iota(ids.begin(), ids.end(), 0);
    mt19937 rng(111);
    shuffle(ids.begin(), ids.end(), rng);
    int tested = 0, fail = 0;
    quartets(t, ids, tested, fail);
    cerr << name << " tested " << tested << " violated " << fail << endl;
    test_groups(t, name);
    run(name, t, Zero, mode == 2 ? 6 : 1);
    run(name, t, Pivot, 1);
    run(name, t, Means, mode == 2 ? 6 : mode >= 3 ? 12 : 1);
  }
  for (int seed = 1; seed <= 20; seed++)
    test_groups(control(2, seed), "sum-" + to_string(seed));
}
