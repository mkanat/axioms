// Adaptive rectangular partitions of the upper triangle of a rank table.
// Bivariate interpolation follows ../../panel/newton.cpp.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using Byte = uint8_t;
using Bytes = vector<Byte>;
static void check(bool ok) {
  if (!ok)
    throw runtime_error("Malformed input or failed reconstruction");
}

struct Region {
  int lo, hi, left, right;
  // Remove empty rows/columns.
  Region(int a, int b, int c, int d)
      : lo(a), hi(min(b, d - 1)), left(max(c, a + 1)), right(d) {}
  int area() const {
    int t = max(0, hi - left);
    return (hi - lo) * (right - left) - t * (t + 1) / 2;
  }
  pair<Region, Region> split(int axis, int k) const {
    if (axis)
      return {{lo, hi, left, k}, {lo, hi, k, right}};
    return {{lo, k, left, right}, {k, hi, left, right}};
  }
};
struct Point {
  int x, y;
};
struct Shape {
  int n;
  vector<array<int, 6>> basis;
  explicit Shape(int n) : n(n), basis(2 * n + 1) {
    basis[n][0] = 1;
    for (int i = 1; i <= n; ++i) {
      basis[n - i][0] = basis[n + i][0] = 1;
      for (int j = 1; j < 6; ++j) {
        basis[n + i][j] = (basis[n + i - 1][j] + basis[n + i - 1][j - 1]) & 15;
        basis[n - i][j] = (basis[n - i + 1][j] - basis[n - i][j - 1]) & 15;
      }
    }
  }
  int index(int a, int b) const { return a * (2 * n - a - 1) / 2 + b - a - 1; }
  Region root() const { return {0, n, 0, n}; }
};
// Single-byte base model and offset; or sparse Newton coefficients.
struct Model {
  int op = 0, offset = 0;
  Bytes terms;
  int eval(const Shape &s, int a, int b) const {
    int v = offset;
    if (op == 1) {
      for (size_t i = 0; i < terms.size(); i += 2) {
        int k = terms[i];
        v += s.basis[s.n + a][k / 6] * s.basis[s.n + b][k % 6] * terms[i + 1];
      }
    } else if (op == 2)
      v += a ^ b;
    else if (op == 3)
      v += popcount(unsigned(a ^ b));
    else if (op == 4)
      v += bit_width(unsigned(a ^ b));
    else if (op == 5)
      v += popcount(unsigned(b - a));
    else if (op >= 6 && op < 19)
      v += (b - a) >> (op - 6);
    else if (op >= 19 && op < 32)
      v += (a >> (op - 19)) + (b >> (op - 19));
    else if (op >= 32 && op < 45)
      v += (a ^ b) >> (op - 32);
    else if (op < 58 && op >= 45)
      v += min(15, (b - a) >> (op - 45));
    else if (op < 71 && op >= 58)
      v += popcount(unsigned(a ^ b) >> (op - 58));
    else if (op < 84 && op >= 71)
      v += (a + b) >> (op - 71);
    else if (op < 97 && op >= 84)
      v += (b >> (op - 84)) - (a >> (op - 84));
    return v & 15;
  }
  Bytes pack() const {
    Bytes t(2 + terms.size());
    t[0] = Byte(op);
    t[1] = Byte(op == 1 ? terms.size() : offset);
    copy(terms.begin(), terms.end(), t.begin() + 2);
    return t;
  }
};
Bytes compress(const Bytes &input) {
  Bytes z(ZSTD_compressBound(input.size()));
  auto n = ZSTD_compress(z.data(), z.size(), input.data(), input.size(), 3);
  check(!ZSTD_isError(n));
  z.resize(n);
  return z;
}
static void append(Bytes &b, unsigned x, int len) {
  while (len--) {
    b.push_back(x & 255);
    x >>= 8;
  }
}
static void delta(Bytes &b, unsigned x) {
  while (x >= 128) {
    b.push_back((x & 127) | 128);
    x >>= 7;
  }
  b.push_back(x);
}

struct Fit {
  Shape s;
  Bytes values;
  int limit = 45;
  explicit Fit(int n, const Bytes &input) : s(n), values(n * (n - 1) / 2) {
    for (size_t i = 0; i < values.size(); i++)
      values[i] = (input[10 + i / 2] >> (4 * (i & 1))) & 15;
  }
  int get(int a, int b) const { return values[s.index(a, b)]; }
  Model polynomial(int x, int y) const {
    int w[6][6];
    for (int i = 0; i < 6; ++i)
      for (int j = 0; j < 6; ++j)
        w[i][j] = get(x + i, y + j);
    for (int k = 1; k < 6; ++k)
      for (int i = 5; i >= k; --i)
        for (int j = 0; j < 6; ++j)
          w[i][j] = (w[i][j] - w[i - 1][j]) & 15;
    for (int k = 1; k < 6; ++k)
      for (int j = 5; j >= k; --j)
        for (int i = 0; i < 6; ++i)
          w[i][j] = (w[i][j] - w[i][j - 1]) & 15;
    Model f;
    f.op = 1;
    for (int i = 0; i < 6; ++i)
      for (int j = 0; j < 6; ++j) {
        int c = 0;
        for (int a = i; a < 6; ++a)
          for (int b = j; b < 6; ++b)
            c += w[a][b] * s.basis[s.n - x][a - i] * s.basis[s.n - y][b - j];
        if (c & 15) {
          f.terms.push_back(6 * i + j);
          f.terms.push_back(c & 15);
        }
      }
    return f;
  }
  vector<Point> sample(Region r, mt19937 &g, int width, int count) const {
    vector<Point> points;
    if (r.hi - r.lo < width || r.right - r.left < width ||
        r.right - r.lo < 2 * width)
      return points;
    if (width == 1 && r.area() <= count) {
      for (int a = r.lo; a < r.hi; a++)
        for (int b = max(r.left, a + 1); b < r.right; b++)
          points.push_back({a, b});
      return points;
    }
    // A starting row at x must admit some y>=x+width.
    int xEnd = min(r.hi - width, r.right - 2 * width),
        yStart = max(r.left, r.lo + width);
    while (int(points.size()) < count) {
      int x = r.lo + int(g() % (xEnd - r.lo + 1)),
          y = yStart + int(g() % (r.right - width - yStart + 1));
      if (x + width <= y)
        points.push_back({x, y});
    }
    return points;
  }
  vector<Model> candidates(Region r, mt19937 &g,
                           const vector<Point> &points) const {
    vector<Model> models;
    for (int i = 0; i < 16; i++)
      models.push_back({0, i, {}});
    map<Bytes, int> polys;
    for (auto [x, y] : sample(r, g, 6, 192)) {
      auto p = polynomial(x, y);
      if (!p.terms.empty() && (p.terms.size() > 2 || p.terms[0] != 0))
        polys[p.terms]++;
    }
    for (auto &[terms, n] : polys)
      if (n >= 2)
        models.push_back({1, 0, terms});
    int test = min(4096, int(points.size()));
    for (int k = 2; k < limit; k++) {
      Model f{k, 0, {}};
      array<int, 16> freq{};
      for (int j = 0; j < test; j++) {
        auto [x, y] = points[j];
        ++freq[(get(x, y) - f.eval(s, x, y)) & 15];
      }
      auto p = max_element(freq.begin(), freq.end());
      if (*p * 10 >= test) {
        f.offset = p - freq.begin();
        models.push_back(f);
      }
    }
    return models;
  }
  struct Choice {
    Model rule;
    int axis = -1, pivot = 0;
  };
  Choice choose(Region r, int depth) const {
    mt19937 g(5221 + depth);
    int span = r.hi - r.lo + r.right - r.left;
    auto points = sample(r, g, 1, min(160000, max(2048, span * 16)));
    auto models = candidates(r, g, points);
    // For every row and column boundary, estimate the cheapest separate model
    // on each side using match counts from the same sample.
    int total = points.size();
    vector<double> xlog(total + 1);
    for (int i = 1; i <= total; ++i)
      xlog[i] = i * log2(i);
    auto cost = [&](int size, int hits) {
      int misses = size - hits;
      if (size > hits * 16)
        return 4.0 * size;
      return xlog[size] - xlog[hits] - xlog[misses] + misses * log2(15.);
    };
    Choice choice;
    double bestWhole = 4. * total + 1, bestSplit = 1e100;
    for (int axis = 0; axis < 2; axis++) {
      int lo = axis ? r.left : r.lo, len = (axis ? r.right : r.hi) - lo;
      vector<double> prefix(len + 1, 1e100), suffix(prefix);
      vector<int> n(len + 1), hits(len + 1);
      for (auto [x, y] : points)
        ++n[(axis ? y : x) - lo + 1];
      for (int i = 1; i <= len; i++)
        n[i] += n[i - 1];
      for (auto &f : models) {
        fill(hits.begin(), hits.end(), 0);
        for (auto [x, y] : points)
          hits[(axis ? y : x) - lo + 1] += get(x, y) == f.eval(s, x, y);
        for (int j = 1; j <= len; j++)
          hits[j] += hits[j - 1];
        double penalty = f.terms.size() * 8. * total / r.area();
        double whole = cost(total, hits[len]) + penalty;
        if (whole < bestWhole) {
          bestWhole = whole;
          choice.rule = f;
        }
        for (int j = 1; j < len; j++) {
          prefix[j] = min(prefix[j], cost(n[j], hits[j]) + penalty);
          suffix[j] =
              min(suffix[j], cost(total - n[j], hits[len] - hits[j]) + penalty);
        }
      }
      for (int j = 1; j < len; j++) {
        if (n[j] < 96 || n[len] - n[j] < 96)
          continue;
        if (prefix[j] + suffix[j] < bestSplit) {
          bestSplit = prefix[j] + suffix[j];
          choice.axis = axis;
          choice.pivot = lo + j;
        }
      }
    }
    if (bestWhole - bestSplit < max(48., total * .004) || depth >= 6 ||
        r.area() < 1024)
      choice.axis = -1;
    return choice;
  }
  // 0 raw packed ranks, 1 Zstd-packed ranks, 2 Zstd-packed residuals,
  // 3 gap-coded corrections, 4 compressed gaps, 5 exact model.
  Bytes leaf(Region r, const Model &f) const {
    Bytes raw((r.area() + 1) / 2), res(raw.size()), gaps;
    int i = 0, last = -1;

    for (int a = r.lo; a < r.hi; a++)
      for (int b = max(a + 1, r.left); b < r.right; b++) {
        int v = get(a, b), shift = (i & 1) * 4;
        raw[i / 2] |= v << shift;
        int error = (v - f.eval(s, a, b)) & 15;
        res[i / 2] |= error << shift;
        if (error && gaps.size() < raw.size()) {
          delta(gaps, (i - last - 1) * 16 + error);
          last = i;
        }
        i++;
      }
    check(i == r.area());
    Bytes best{0};
    best.insert(best.end(), raw.begin(), raw.end());
    auto offer = [&](int tag, const Bytes &block) {
      Bytes out{Byte(tag)};
      if (tag >= 2) {
        Bytes rule = f.pack();
        out.insert(out.end(), rule.begin(), rule.end());
      }
      if (tag != 5)
        append(out, block.size(), 4);
      if (out.size() + block.size() >= best.size())
        return;
      out.insert(out.end(), block.begin(), block.end());
      best = move(out);
    };
    offer(1, compress(raw));
    if (gaps.empty())
      offer(5, {});
    else {
      if (f.op || f.offset)
        offer(2, compress(res));
      if (gaps.size() < raw.size()) {
        offer(3, gaps);
        offer(4, compress(gaps));
      }
    }
    return best;
  }
  Bytes solve(Region r, int depth, Bytes *whole = nullptr) const {
    Choice c = choose(r, depth);
    auto out = leaf(r, c.rule);
    if (whole)
      *whole = out;

    if (c.axis >= 0) {
      auto [first, second] = r.split(c.axis, c.pivot);
      auto a = solve(first, depth + 1);
      auto b = solve(second, depth + 1);
      if (3 + a.size() + b.size() < out.size()) {
        out.clear();
        out.push_back(6 + c.axis);
        append(out, c.pivot, 2);
        out.insert(out.end(), a.begin(), a.end());
        out.insert(out.end(), b.begin(), b.end());
      }
    }
    return out;
  }
};
struct Reader {
  Shape s;
  const Bytes &data;
  size_t pos = 10;
  int leaves = 0, seen = 0;
  string desc;
  Bytes decoded;
  explicit Reader(const Bytes &data)
      : s(data[4] + 256 * data[5]), data(data),
        decoded(data.begin(), data.begin() + 10) {
    decoded[0] = 'S';
    decoded[1] = 'R';
    decoded.resize(10 + (s.n * (s.n - 1) + 3) / 4);
    if (data[0] == 'S') {
      leaves = 1;
      desc = "literal";
      decoded = data;
      return;
    }
    node(s.root());
    check(seen == s.n * (s.n - 1) / 2 && pos == data.size());
  }
  unsigned read(int len) {
    unsigned ans = 0;
    for (int i = 0; i < len; i++)
      ans |= unsigned(data.at(pos++)) << (8 * i);
    return ans;
  }
  void node(Region r) {
    int tag = read(1);
    if (tag >= 6) {
      int pivot = read(2);
      desc += (tag == 6 ? "a" : "b") + to_string(pivot) + "(";
      auto [a, b] = r.split(tag - 6, pivot);
      node(a);
      desc += ":";
      node(b);
      desc += ")";
      return;
    }
    ++leaves;
    Model f;
    if (tag >= 2) {
      f.op = read(1);
      int k = read(1);
      if (f.op == 1) {
        while (k--)
          f.terms.push_back(read(1));
      } else
        f.offset = k;
    }
    desc += to_string(tag) + "." + to_string(f.op);
    Bytes in;
    if (tag != 5) {
      size_t bytes = tag ? read(4) : (r.area() + 1) / 2;
      check(bytes <= data.size() - pos);
      if (tag == 1 || tag == 2 || tag == 4) {
        in.resize(ZSTD_getFrameContentSize(data.data() + pos, bytes));
        check(ZSTD_decompress(in.data(), in.size(), data.data() + pos, bytes) ==
              in.size());
      } else
        in.assign(data.begin() + pos, data.begin() + pos + bytes);
      pos += bytes;
    }
    int now = 0, next = -1, err = 0;
    size_t p = 0;
    auto advance = [&]() {
      if (p == in.size()) {
        next = -1;
        return;
      }
      unsigned e = 0, k = 0;
      for (;;) {
        int v = in.at(p++);
        e |= (v & 127) << k;
        k += 7;
        if (v < 128)
          break;
      }
      next += 1 + (e >> 4);
      err = e & 15;
    };
    if (tag == 3 || tag == 4)
      advance();
    for (int a = r.lo; a < r.hi; a++)
      for (int b = max(r.left, a + 1); b < r.right; b++, now++) {
        int v = f.eval(s, a, b);
        if (tag <= 2)
          v += (in.at(now / 2) >> ((now & 1) * 4)) & 15;
        if (next == now) {
          v += err;
          advance();
        }
        int i = s.index(a, b);
        decoded.at(10 + i / 2) |= (v & 15) << (4 * (i & 1));
      }
    check(next < 0);
    seen += now;
  }
};
void test(const char *path) {
  ifstream f(path, ios::binary);
  Bytes input(istreambuf_iterator<char>(f), {});
  check(input.size() >= 10 &&
        string(input.begin(), input.begin() + 4) == "SR01" && input[8] == 16 &&
        input[9] == 4 && !input[6] && !input[7]);
  int n = input[4] + 256 * input[5];
  check(n >= 32 && n <= 8192 &&
        input.size() == 10 + size_t(n * (n - 1) + 3) / 4);
  Fit fit(n, input);
  Bytes base;
  auto result = fit.solve(fit.s.root(), 0, &base);
  // A richer model bank can redirect the approximate split search.
  // Both searches produce the same format, so keep the smaller encoding.
  fit.limit = 97;
  Bytes otherBase;
  auto other = fit.solve(fit.s.root(), 0, &otherBase);
  if (otherBase.size() < base.size())
    base = move(otherBase);
  if (other.size() < result.size())
    result = move(other);
  auto save = [&](Bytes &tree) {
    if (tree.size() + 10 >= input.size())
      return input;
    Bytes file(input.begin(), input.begin() + 10);
    file[0] = 'R';
    file[1] = 'G';
    file.insert(file.end(), tree.begin(), tree.end());
    return file;
  };
  auto a = save(base), b = save(result);
  Reader r(b);
  check(Reader(a).decoded == input && r.decoded == input);
  cout << path << ',' << input.size() << ',' << a.size() << ',' << b.size()
       << ',' << r.leaves << ',' << 3 * (r.leaves - 1) << ',' << r.desc << endl;
}
int main(int argc, char **argv) {
  cout << "file,packed,baseline,adaptive,leaves,split_bytes,layout" << endl;
  for (int i = 1; i < argc; i++)
    test(argv[i]);
}
