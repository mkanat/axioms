// Discover bivariate integer-valued polynomials in the Entity numbers
// modulo 16.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <vector>
#include <zstd.h>
using namespace std;

using Bytes = vector<uint8_t>;
using Basis = array<int, 6>;
struct Term {
  uint8_t a, b, c;
};
using Rule = vector<Term>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("invalid input or failed round trip");
}
struct List {
  int n;
  Bytes data;
  vector<Basis> choose;
  explicit List(const char *path) {
    ifstream f(path, ios::binary);
    data.assign(istreambuf_iterator<char>(f), {});
    check(data.size() >= 10 &&
          string(data.begin(), data.begin() + 4) == "SR01" && data[8] == 16 &&
          data[9] == 4 && !data[6] && !data[7]);
    n = data[4] + 256 * data[5];
    check(n >= 32 && n <= 16000 &&
          data.size() == 10 + (size_t(n) * (n - 1) + 3) / 4);
    // Pascal's identity forward and backward from zero.
    choose.resize(2 * n + 1);
    choose[n][0] = 1;
    for (int i = 1; i <= n; ++i) {
      choose[n + i][0] = choose[n - i][0] = 1;
      for (int j = 1; j < 6; ++j) {
        choose[n + i][j] =
            (choose[n + i - 1][j] + choose[n + i - 1][j - 1]) & 15;
        choose[n - i][j] = (choose[n - i + 1][j] - choose[n - i][j - 1]) & 15;
      }
    }
  }
  int index(int a, int b) const { return a * (2 * n - a - 1) / 2 + b - a - 1; }
  int get(int a, int b) const {
    int i = index(a, b);
    return data[10 + i / 2] >> (4 * (i & 1)) & 15;
  }
  int eval(const Rule &p, int a, int b) const {
    int sum = 0;
    for (auto t : p)
      sum += choose[n + a][t.a] * choose[n + b][t.b] * t.c;
    return sum & 15;
  }
  Rule interpolate(int x, int y) const {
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
    // Translate the origin to (0,0) using the binomial addition identity.
    Rule p;
    for (uint8_t i = 0; i < 6; ++i)
      for (uint8_t j = 0; j < 6; ++j) {
        int c = 0;
        for (int a = i; a < 6; ++a)
          for (int b = j; b < 6; ++b)
            c += w[a][b] * choose[n - x][a - i] * choose[n - y][b - j];
        if (c & 15)
          p.push_back({i, j, uint8_t(c & 15)});
      }
    return p;
  }
};
struct Region {
  int lo, hi, left, right;
};
Rule learn(const List &l, Region r, mt19937 &g) {
  auto [lo, hi, left, right] = r;
  auto sample = [&](int width) {
    int x, y;
    do {
      x = lo + int(g() % (hi - lo - width + 1));
      y = left + int(g() % (right - left - width + 1));
    } while (x + width > y);
    return pair{x, y};
  };
  vector<pair<int, int>> points;
  for (int i = 0; i < 1024; ++i)
    points.push_back(sample(1));
  Rule best;
  int score = -1;
  auto test = [&](Rule p) {
    int hits = 0;
    for (auto [x, y] : points)
      hits += l.eval(p, x, y) == l.get(x, y);
    if (hits > score || (hits == score && p.size() < best.size())) {
      score = hits;
      best = p;
    }
  };
  for (uint8_t c = 0; c < 16; ++c)
    test(c ? Rule{{0, 0, c}} : Rule{});
  for (int k = 0; k < 64; ++k) {
    auto [a, b] = sample(6);
    test(l.interpolate(a, b));
  }
  return best;
}

Bytes encode(const List &l, const vector<Region> &parts) {
  mt19937 g(140);
  Bytes out(l.data.begin(), l.data.begin() + 10);
  out.push_back(parts.size());
  for (auto r : parts) {
    Rule rule = learn(l, r, g);
    out.push_back(rule.size());
    for (auto t : rule) {
      out.push_back(6 * t.a + t.b);
      out.push_back(t.c);
    }
    Bytes errors;
    for (int a = r.lo; a < r.hi; ++a)
      for (int b = max(r.left, a + 1); b < r.right; ++b) {
        int v = l.get(a, b);
        if (v != l.eval(rule, a, b)) {
          unsigned e = unsigned(l.index(a, b)) * 16 + v;
          for (int j = 0; j < 4; ++j)
            errors.push_back(e >> (8 * j));
        }
      }
    size_t pos = out.size();
    out.resize(pos + 4 + ZSTD_compressBound(errors.size()));
    auto size = ZSTD_compress(out.data() + pos + 4, out.size() - pos - 4,
                              errors.data(), errors.size(), 6);
    check(!ZSTD_isError(size));
    for (int j = 0; j < 4; ++j)
      out[pos + j] = size >> (8 * j);
    out.resize(pos + 4 + size);
  }
  return out;
}
vector<Region> regions(int n, int mode) {
  int h = n / 2;
  if (mode == 1)
    return {{0, n, 0, n}};
  check(mode == 3);
  return {{0, h, 0, h}, {0, h, h, n}, {h, n, h, n}};
}
void verify(const List &l, const Bytes &code) {
  int n = code[4] + 256 * code[5];
  auto parts = regions(n, code[10]);
  size_t pos = 11, total = 0, errors = 0;
  for (auto r : parts) {
    int count = code.at(pos++);
    Rule rule;
    cout << ';';
    for (int j = 0; j < count; ++j) {
      uint8_t k = code.at(pos++);
      rule.push_back({uint8_t(k / 6), uint8_t(k % 6), code.at(pos++)});
      cout << ' ' << int(k / 6) << int(k % 6) << ':' << int(rule.back().c);
    }
    size_t size = 0;
    for (int i = 0; i < 4; ++i)
      size |= size_t(code.at(pos++)) << (8 * i);
    check(size <= code.size() - pos);
    Bytes raw(ZSTD_getFrameContentSize(code.data() + pos, size));
    check(ZSTD_decompress(raw.data(), raw.size(), code.data() + pos, size) ==
          raw.size());
    pos += size;
    size_t k = 0;
    for (int a = r.lo; a < r.hi; ++a)
      for (int b = max(r.left, a + 1); b < r.right; ++b) {
        ++total;
        int predicted = l.eval(rule, a, b);
        if (k < raw.size()) {
          unsigned e = 0;
          for (int j = 0; j < 4; ++j)
            e |= unsigned(raw.at(k + j)) << (8 * j);
          if (int(e >> 4) == l.index(a, b)) {
            predicted = e & 15;
            k += 4;
            ++errors;
          }
        }
        check(predicted == l.get(a, b));
      }
    check(k == raw.size());
  }
  check(pos == code.size() && total == size_t(n) * (n - 1) / 2);
  cout << ',' << errors << ',' << code.size() << ',' << l.data.size() << endl;
}
int main(int argc, char **argv) {
  cout << "file,regions,terms,corrections,bytes,packed\n";
  for (int i = 1; i < argc; ++i) {
    List l(argv[i]);
    for (int mode : {1, 3}) {
      auto code = encode(l, regions(l.n, mode));
      cout << argv[i] << ',' << mode << ',';
      verify(l, code);
    }
  }
}
