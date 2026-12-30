// A learned dictionary of earlier row functions. All streams are in-memory.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using Byte = uint8_t;
using Bytes = vector<Byte>;
using Table = vector<Bytes>;
using Hist = array<int, 16>;
constexpr int Tile = 64;
// Align halves to a fixed grid so that different rows can share boundaries.
int middle(int a, int b) { return ((a + b + Tile) / (2 * Tile)) * Tile; }
enum Model { OneRow, ManyRow, OneSplit, ManySplit };
enum Mode { Split, Literal, Constant, Sparse, Huffman };
void check(bool ok) {
  if (!ok)
    throw runtime_error("Invalid input or round-trip failure");
}
void word(Bytes &out, int x) {
  out.push_back(x);
  out.push_back(x >> 8);
}
struct Input {
  const Bytes &buf;
  size_t i = 0;
  int get() { return buf.at(i++); }
  int word() {
    int l = get();
    return l + 256 * get();
  }
};
struct Writer {
  Bytes &out;
  unsigned acc = 0;
  int bits = 0;
  void emit(unsigned value, int count) {
    acc = (acc << count) | value;
    bits += count;
    while (bits >= 8) {
      bits -= 8;
      out.push_back(acc >> bits);
    }
  }
  void finish() {
    if (bits)
      emit(0, 8 - bits);
  }
};
struct Reader {
  Input &in;
  unsigned acc = 0;
  int bits = 0;
  int read(int count) {
    while (bits < count) {
      acc = (acc << 8) | in.get();
      bits += 8;
    }
    bits -= count;
    return (acc >> bits) & ((1u << count) - 1);
  }
};
Table unpack(const Bytes &raw) {
  check(raw.size() >= 10 && string(raw.begin(), raw.begin() + 4) == "SR01" &&
        raw[6] == 0 && raw[7] == 0 && raw[8] == 16 && raw[9] == 4);
  int n = raw[4] + 256 * raw[5];
  check(n >= 2 && n <= 8192 && raw.size() == 10u + (n * (n - 1) / 2 + 1) / 2);
  Table rows(n, Bytes(n));
  int p = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++p)
      rows[i][j] = raw[10 + p / 2] >> (4 * (p & 1)) & 15;
  if (p & 1)
    check(raw.back() < 16);
  return rows;
}
struct Function {
  int ref = -1;
  bool xorMask = false;
  int estimate(const Table &t, int j) const { return ref < 0 ? 0 : t[ref][j]; }
  int error(const Table &t, int i, int j) const {
    int y = t[i][j], x = estimate(t, j);
    return xorMask ? (y ^ x) : ((y - x) & 15);
  }
  int recover(const Table &t, int e, int j) const {
    int x = estimate(t, j);
    return xorMask ? (x ^ e) : ((x + e) & 15);
  }
};
// Always include the first and latest available templates. Also choose
// the row with the least centered variation in each of three strips.
vector<Function> shortlist(const Table &t, int i) {
  vector<Function> funcs(1);
  if (!i)
    return funcs;
  auto add = [&](int k) {
    for (auto f : funcs)
      if (k == f.ref)
        return;
    funcs.push_back({k, false});
    funcs.push_back({k, true});
  };
  add(0);
  add(i - 1);
  int n = t.size();
  for (int s = 0; s < 3; ++s) {
    int a = i + 1 + (n - i - 1) * s / 3, b = i + 1 + (n - i - 1) * (s + 1) / 3;
    if (b - a < 8)
      continue;
    int best = -1, minimum = 1 << 30, mid = -1, minimum2 = 1 << 30;
    array<int, 8> p;
    for (int j = 0; j < 8; ++j)
      p[j] = a + ((2 * j + 1) * (b - a)) / 16;
    for (int k = 0; k < i; ++k) {
      int sum = 0, sq = 0, eq = 0;
      for (int j : p) {
        int d = t[i][j] - t[k][j];
        sum += d;
        sq += d * d;
        eq += d != 0;
      }
      int v = 8 * sq - sum * sum;
      if (v < minimum) {
        best = k;
        minimum = v;
      }
      if (eq < minimum2) {
        mid = k;
        minimum2 = eq;
      }
    }
    add(best);
    add(mid);
  }
  return funcs;
}
// Cost is the sum of all weights merged when constructing the Huffman tree.
// Only rebuild the lengths for selected leaves.
int huffman(Hist h, Hist *lengths = nullptr) {
  array<int, 16> masks;
  int len = 0;
  if (lengths)
    for (int j = 0; j < 16; ++j)
      masks[j] = 1 << j;
  for (;;) {
    int a = -1, b = -1;
    for (int k = 0; k < 16; ++k)
      if (h[k]) {
        if (a < 0 || h[k] < h[a]) {
          b = a;
          a = k;
        } else if (b < 0 || h[k] < h[b])
          b = k;
      }
    if (b < 0)
      return len;
    h[a] += h[b];
    h[b] = 0;
    len += h[a];
    if (lengths) {
      masks[a] |= masks[b];
      for (int k = 0; k < 16; ++k)
        if (masks[a] >> k & 1)
          ++(*lengths)[k];
    }
  }
}
struct Canon {
  Hist codes{}, start{}, count{}, offset{}, sym{};
  explicit Canon(const Hist &length) {
    int code = 0, u = 0;
    for (int l = 1; l < 16; ++l) {
      code *= 2;
      start[l] = code;
      offset[l] = u;
      for (int k = 0; k < 16; ++k)
        if (length[k] == l) {
          codes[k] = code++;
          ++count[l];
          sym[u++] = k;
        }
    }
    check(code == (1 << 15));
  }
  int read(Reader &r) const {
    int code = 0;
    for (int l = 1; l < 16; ++l) {
      code = 2 * code + r.read(1);
      int pos = code - start[l];
      if (pos >= 0 && pos < count[l])
        return sym[offset[l] + pos];
    }
    throw runtime_error("Invalid code");
  }
};
int width(int size) { return bit_width(unsigned(size - 1)); }
int bytes(int bits) { return (bits + 7) / 8; }
struct Choice {
  int size = 1 << 30;
  Function f{};
  int mode = 0;
  int common = 0;
};
void choose(Choice &c, const Hist &h, Function f, int len) {
  int cost = 1 + (f.ref < 0 ? 0 : 2);
  int bias = max_element(h.begin(), h.end()) - h.begin(), miss = len - h[bias];
  auto offer = [&](int mode, int extra) {
    if (cost + extra < c.size)
      c = {cost + extra, f, mode, bias};
  };
  if (!miss) {
    offer(Constant, 0);
    return;
  }
  offer(Sparse, 2 + bytes(miss * (4 + width(len))));
  if (cost + 8 + bytes(len) < c.size)
    offer(Huffman, 8 + bytes(huffman(h)));
}
struct Node {
  int a, b, left = -1, right = -1;
  array<Choice, 4> choice{};
};
struct Tree {
  const Table &t;
  int i;
  vector<Function> funcs;
  vector<Node> nodes;
  Tree(const Table &src, int row) : t(src), i(row), funcs(shortlist(t, i)) {
    nodes.reserve(2 * t.size() / Tile + 8);
    build(i + 1, t.size());
  }
  vector<Hist> build(int a, int b) {
    int n = b - a, idx = nodes.size();
    nodes.push_back({a, b});
    vector<Hist> counts(funcs.size());
    if (n > Tile) {
      int mid = middle(a, b);
      nodes[idx].left = nodes.size();
      counts = build(a, mid);
      nodes[idx].right = nodes.size();
      auto more = build(mid, b);
      for (size_t k = 0; k < funcs.size(); ++k)
        for (int s = 0; s < 16; ++s)
          counts[k][s] += more[k][s];
    } else {
      for (size_t k = 0; k < funcs.size(); ++k)
        for (int j = a; j < b; ++j)
          ++counts[k][funcs[k].error(t, i, j)];
    }
    auto &v = nodes[idx];
    Choice best{1 + bytes(4 * n), {}, Literal, 0};
    for (size_t k = 0; k < funcs.size(); ++k) {
      choose(best, counts[k], funcs[k], n);
      if (k + 1 == min(size_t(3), funcs.size()))
        v.choice[OneRow] = best;
    }
    v.choice[ManyRow] = best;
    for (int m : {OneSplit, ManySplit}) {
      v.choice[m] = v.choice[m - 2];
      if (v.left >= 0) {
        int size =
            1 + nodes[v.left].choice[m].size + nodes[v.right].choice[m].size;
        if (size < v.choice[m].size)
          v.choice[m] = {size, {}, Split, 0};
      }
    }
    return counts;
  }
  void write(int idx, int m, Bytes &out) const {
    auto &v = nodes[idx];
    auto c = v.choice[m];
    int a = v.a, b = v.b;
    auto f = c.f;
    out.push_back((c.common << 4) + (f.ref >= 0 ? 8 : 0) + c.mode);
    if (f.ref >= 0)
      word(out, f.ref + (f.xorMask ? 32768 : 0));
    if (c.mode == Split) {
      write(v.left, m, out);
      write(v.right, m, out);
      return;
    }
    if (c.mode == Constant)
      return;
    Writer w{out};
    if (c.mode == Literal) {
      for (int j = a; j < b; ++j)
        w.emit(t[i][j], 4);
    } else if (c.mode == Sparse) {
      size_t pos = out.size();
      word(out, 0);
      int miss = 0;
      for (int j = a; j < b; ++j) {
        int e = f.error(t, i, j);
        if (e != c.common) {
          ++miss;
          w.emit(j - a, width(b - a));
          w.emit(e, 4);
        }
      }
      out[pos] = miss;
      out[pos + 1] = miss >> 8;
    } else {
      Hist h{}, length{};
      for (int j = a; j < b; ++j)
        ++h[f.error(t, i, j)];
      huffman(h, &length);
      Canon code(length);
      for (int j = 0; j < 16; j += 2)
        out.push_back(length[j] + 16 * length[j + 1]);
      for (int j = a; j < b; ++j) {
        int e = f.error(t, i, j);
        w.emit(code.codes[e], length[e]);
      }
    }
    w.finish();
  }
};
struct Stats {
  int leaves = 0, selectors = 0;
  set<int> refs;
};
void read(Input &in, Table &t, int i, int a, int b, Stats &s) {
  int tag = in.get(), mode = tag & 7;
  ++s.selectors;
  if (mode == Split) {
    int mid = middle(a, b);
    read(in, t, i, a, mid, s);
    read(in, t, i, mid, b, s);
    return;
  }
  ++s.leaves;
  Function f;
  if (tag & 8) {
    int k = in.word();
    f = {k & 32767, bool(k >> 15)};
    check(f.ref < i);
    s.selectors += 2;
    s.refs.insert(f.ref);
  }
  Reader r{in};
  if (mode == Literal)
    for (int j = a; j < b; ++j)
      t[i][j] = r.read(4);
  else if (mode == Huffman) {
    Hist length{};
    for (int j = 0; j < 16; j += 2) {
      int pair = in.get();
      length[j] = pair & 15;
      length[j + 1] = pair >> 4;
    }
    Canon code(length);
    for (int j = a; j < b; ++j)
      t[i][j] = f.recover(t, code.read(r), j);
  } else {
    for (int j = a; j < b; ++j)
      t[i][j] = f.recover(t, tag >> 4, j);
    if (mode == Sparse) {
      int count = in.word();
      for (int k = 0; k < count; ++k) {
        int j = a + r.read(width(b - a));
        check(j < b);
        t[i][j] = f.recover(t, r.read(4), j);
      }
    } else
      check(mode == Constant);
  }
}
Stats verify(const Bytes &data, const Table &t) {
  Input in{data};
  check(in.get() == 'D' && in.get() == 'R' && in.get() == '0' &&
        in.get() == '1');
  int n = in.word();
  Table out(n, Bytes(n));
  Stats s;
  for (int i = 0; i < n - 1; ++i)
    read(in, out, i, i + 1, n, s);
  check(in.i == data.size() && out == t);
  return s;
}
void trial(const string &name, const Bytes &raw) {
  Table t = unpack(raw);
  int n = t.size();
  array<Bytes, 4> archives;
  for (auto &a : archives) {
    a = {'D', 'R', '0', '1'};
    word(a, n);
  }
  for (int i = 0; i < n - 1; ++i) {
    Tree tree(t, i);
    for (int m = 0; m < 4; ++m) {
      auto &out = archives[m];
      size_t begin = out.size();
      tree.write(0, m, out);
      check(out.size() - begin == size_t(tree.nodes[0].choice[m].size));
    }
  }
  Bytes z(ZSTD_compressBound(raw.size()));
  auto zs = ZSTD_compress(z.data(), z.size(), raw.data(), raw.size(), 6);
  check(!ZSTD_isError(zs));
  Bytes restored(raw.size());
  check(ZSTD_decompress(restored.data(), restored.size(), z.data(), zs) ==
            raw.size() &&
        restored == raw);
  Stats stats;
  size_t chosen = min(raw.size(), zs);
  cout << name << ',' << raw.size() << ',' << zs;
  for (auto &data : archives) {
    stats = verify(data, t);
    cout << ',' << data.size();
    chosen = min(chosen, data.size());
  }
  cout << ',' << chosen << ',' << stats.leaves << ',' << stats.refs.size()
       << ',' << stats.selectors << endl;
}
// A row chooses a template for its entire suffix, or chooses a new one
// independently every 256 columns. Only the resulting table enters trial().
Bytes controls(int k, bool local, bool noise, bool shuffled) {
  constexpr int n = 1024;
  mt19937 rng(109), perturb(939);
  Table templates(k, Bytes(n));
  for (auto &row : templates)
    for (auto &x : row)
      x = rng() & 15;
  Bytes labels;
  for (int i = 0; i < n - 1; ++i) {
    int f = -1, offset = -1;
    for (int j = i + 1; j < n; ++j) {
      if (j == i + 1 || (local && !(j % 256))) {
        f = rng() % k;
        offset = rng() & 15;
      }
      int x = (templates[f][j] + offset) & 15;
      if (noise && perturb() % 100 == 0)
        x = (x + 1 + perturb() % 15) & 15;
      labels.push_back(x);
    }
  }
  if (shuffled)
    shuffle(labels.begin(), labels.end(), rng);
  Bytes raw = {'S', 'R', '0', '1', 0, 4, 0, 0, 16, 4};
  for (size_t p = 0; p < labels.size(); p += 2)
    raw.push_back(labels[p] + 16 * labels[p + 1]);
  return raw;
}
int main(int argc, char **argv) {
  cout << "file,packed,zstd,one_row,many_row,one_split,many_split,chosen,"
          "leaves,references,selector_bytes\n";
  if (argc == 1) {
    trial("one", controls(1, false, false, false));
    trial("four", controls(4, false, false, false));
    trial("switch", controls(4, true, false, false));
    trial("noise", controls(4, true, true, false));
    trial("shuffled", controls(4, true, false, true));
  }
  for (int i = 1; i < argc; ++i) {
    ifstream f(argv[i], ios::binary);
    trial(argv[i], Bytes(istreambuf_iterator<char>(f), {}));
  }
}
