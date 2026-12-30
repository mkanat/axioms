// Genetic programming for a fixed four-bit sequence in triangular pair order.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>

using namespace std;
using U = uint32_t;
using Bytes = vector<uint8_t>;
using Code = string;
constexpr int limit = 31;
constexpr string_view atoms = "abi0123456789ABCDEFSGH", unary = "pl",
                      binary = "+-*%/^&";
constexpr int count(int n) { return n * (n - 1) / 2; }
void check(bool ok) {
  if (!ok)
    throw runtime_error("verification failed");
}
struct Data {
  int n;
  Bytes y;
};
Data read_file(const char *path) {
  ifstream f(path, ios::binary);
  Bytes x((istreambuf_iterator<char>(f)), {});
  check(x.size() >= 10);
  int n = x[4] + 256 * x[5];
  check(n >= 2 && n <= 16000 && x.size() == 10u + (count(n) + 1) / 2 &&
        string(x.begin(), x.begin() + 4) == "SR01" && x[6] == 0 && x[7] == 0 &&
        x[8] == 16 && x[9] == 4 && (count(n) % 2 == 0 || x.back() < 16));
  Bytes y(count(n));
  for (int i = 0; i < count(n); ++i)
    y[i] = x[10 + i / 2] >> (4 * (i % 2)) & 15;
  return {n, move(y)};
}
template <class Fn> void pairs(int n, Fn fn) {
  int i = 0;
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b)
      fn(a, b, i++);
}
Data synthetic(string name) {
  int n = 1024;
  Data d{n, Bytes(count(n))};
  mt19937 rng(7682);
  pairs(n, [&](U a, U b, U i) {
    U x;
    if (name == "stairs")
      x = (a / 16 + b / 8);
    else if (name == "weights")
      x = popcount(a) + 2 * popcount(b);
    else if (name == "mixture" || name == "noise")
      x = popcount(a ^ b) + a / 64;
    else if (name == "cubic")
      x = i * i * i + 3 * i + 4;
    else if (name == "random")
      x = rng();
    else
      throw logic_error(name);
    if (name == "noise" && rng() % 100 == 0)
      ++x;
    d.y[i] = x & 15;
  });
  return d;
}

constexpr int arity(char c) {
  return atoms.find(c) != string_view::npos   ? 0
         : unary.find(c) != string_view::npos ? 1
                                              : 2;
}
constexpr U literal(char c) {
  if (c == 'S')
    return 16;
  if (c == 'G')
    return 32;
  if (c == 'H')
    return 64;
  return c <= '9' ? c - '0' : c - 'A' + 10;
}
// Evaluate one operation over a panel of examples at a time.
template <int N> struct Panel {
  using Row = array<U, N>;
  Row a, b, i, y;
  void sample(const Data &d, mt19937 &r) {
    for (int j = 0; j < N; j++) {
      int x = r() % d.n, z = r() % (d.n - 1);
      if (z >= x)
        ++z;
      if (z < x)
        swap(x, z);
      a[j] = x;
      b[j] = z;
      i[j] = x * (2 * d.n - x - 1) / 2 + z - x - 1;
      y[j] = d.y[i[j]];
    }
  }
  Row eval(const Code &code) const {
    Row stack[(limit + 1) / 2];
    int t = 0;
    for (char c : code) {
      if (arity(c) == 0) {
        Row &v = stack[t++];
        if (c == 'a')
          v = a;
        else if (c == 'b')
          v = b;
        else if (c == 'i')
          v = i;
        else
          v.fill(literal(c));
      } else if (arity(c) == 1) {
        Row &v = stack[t - 1];
        if (c == 'p')
          for (U &x : v)
            x = popcount(x);
        else
          for (U &x : v)
            x = bit_width(x);
      } else {
        const Row &r = stack[--t];
        Row &l = stack[t - 1];
        switch (c) {
#define OP(sym, expr)                                                          \
  case sym:                                                                    \
    for (int j = 0; j < N; j++) {                                              \
      U x = l[j], y = r[j];                                                    \
      l[j] = (expr);                                                           \
    }                                                                          \
    break
          OP('+', x + y);
          OP('-', max(x, y) - min(x, y));
          OP('*', x * y);
          OP('^', x ^ y);
          OP('&', x & y);
          OP('/', y ? x / y : 0);
          OP('%', y ? x % y : 0);
#undef OP
        default:
          throw logic_error("operator");
        }
      }
    }
    check(t == 1);
    for (U &x : stack[0])
      x &= 15;
    return stack[0];
  }
};
constexpr int sample_size = 1024;
using Freq = array<array<int, 16>, 16>;
template <int N> double score(const Panel<N> &p, const Code &c, int mode = 0) {
  static const auto h = [] {
    array<double, N + 1> a{};
    for (int i = 1; i <= N; ++i)
      a[i] = i * log2(i);
    return a;
  }();
  Freq freq{};
  auto z = p.eval(c);
  if (mode == 1 || mode == 2) {
    int loss = 0;
    for (int j = 0; j < N; j++) {
      U diff = (z[j] - p.y[j]) & 15;
      loss += mode == 1 ? (diff != 0) + min(diff, 16 - diff)
                        : 4 - countr_zero(diff | 16u);
    }
    return loss + 0.8 * c.size();
  }
  for (int j = 0; j < N; ++j)
    ++freq[z[j]][p.y[j]];
  double bits = 0;
  int misses = N;
  for (int x = 0; x < 16; ++x) {
    int total = 0;
    for (int k : freq[x]) {
      total += k;
      bits -= h[k];
    }
    bits += h[total];
    misses -= freq[x][x];
  }
  return bits + misses * 0.02 + c.size() * 0.8;
}
using Candidate = pair<double, Code>;
struct Search {
  mt19937 rng;
  Panel<sample_size> train;
  vector<Candidate> pool;
  int budget;
  int tested = 0;
  int pick(int m) { return rng() % m; }
  char one(string_view s) { return s[pick(s.size())]; }
  char terminal() { return pick(2) ? one("abi") : one(atoms); }
  Code tree(int depth) {
    if (!depth || !pick(4))
      return Code(1, terminal());
    Code l = tree(depth - 1);
    if (!pick(4))
      return l + one(unary);
    Code r = tree(depth - 1);
    return l + r + one(binary);
  }
  pair<int, int> cut(const Code &s) {
    int e = 1 + pick(s.size()), j = e, want = 1;
    while (want)
      want += arity(s[--j]) - 1;
    return {j, e - j};
  }
  int tournament(bool best) {
    int x = pick(pool.size());
    for (int j = 1; j < 4; ++j) {
      int y = pick(pool.size());
      if ((pool[y] < pool[x]) == best)
        x = y;
    }
    return x;
  }
  Code mutate() {
    Code c = pool[tournament(true)].second;
    auto [pos, len] = cut(c);
    int k = pos + len - 1;
    switch (pick(10)) {
    case 0:
      return tree(3);
    case 1:
    case 2: {
      Code donor = pool[tournament(true)].second;
      auto [j, n] = cut(donor);
      c.replace(pos, len, donor, j, n);
      break;
    }
    case 3:
    case 4:
      c[k] = arity(c[k]) == 0   ? terminal()
             : arity(c[k]) == 1 ? one(unary)
                                : one(binary);
      break;
    case 5:
      c.insert(k + 1, 1, one(unary));
      break;
    case 6:
    case 7: {
      Code sub = tree(1), orig = c.substr(pos, len);
      c.replace(pos, len, (pick(2) ? sub + orig : orig + sub) + one(binary));
      break;
    }
    default:
      c.replace(pos, len, tree(pick(3)));
      break;
    }
    return c;
  }
  Search(const Data &d, U seed, int b, int mode) : rng(seed), budget(b) {
    train.sample(d, rng);
    unordered_set<Code> seen;
    for (int t = 0; t < 45000; ++t) {
      Code c = pool.size() < 192 ? tree(2) : mutate();
      if (c.size() > size_t(budget) || !seen.insert(c).second)
        continue;
      ++tested;
      Candidate cand = {score(train, c, mode), c};
      if (pool.size() < 192)
        pool.push_back(cand);
      else {
        int k = tournament(false);
        if (cand < pool[k])
          pool[k] = cand;
      }
    }
    sort(pool.begin(), pool.end());
  }
};
Code select_code(const Data &d, int budget, int &tried, U shift) {
  if (!budget)
    return "0";
  mt19937 rng(1123 + shift);
  Panel<8192> valid;
  valid.sample(d, rng);
  Candidate best = {1e10, ""};
  for (int mode = 0; mode < 3; ++mode)
    for (U seed : {509U, 611U, 801U, 909U}) {
      Search s(d, seed + shift, budget, mode);
      tried += s.tested;
      for (int k = 0; k < 12; ++k) {
        const auto &c = s.pool[k].second;
        best = min(best, Candidate{score(valid, c), c});
      }
    }
  return best.second;
}
// Adaptive binary arithmetic coder for the four bits of the required value.
// A context comprises the formula output and the preceding bits of this value.
struct Coder {
  U lo = 0, hi = ~U(0), code = 0, pending = 0;
  Bytes &bytes;
  size_t bit;
  U weight[16][16][2];
  bool reading;
  U read_bit() {
    size_t i = bit++;
    return i / 8 < bytes.size() ? (bytes[i / 8] >> (i % 8)) & 1 : 0;
  }
  void append(U x) {
    if (bit % 8 == 0)
      bytes.push_back(0);
    bytes.back() |= x << (bit++ % 8);
  }
  void emit(U x) {
    append(x);
    while (pending) {
      append(1 - x);
      --pending;
    }
  }
  Coder(Bytes &v, size_t off, bool dec) : bytes(v), bit(off * 8), reading(dec) {
    for (auto &row : weight)
      for (auto &pair : row)
        pair[0] = pair[1] = 1;
    if (reading)
      for (int j = 0; j < 32; ++j)
        code = code * 2 + read_bit();
  }
  U transfer(U x, U y) {
    constexpr U half = 1U << 31, q = half / 2;
    int node = 1;
    for (int j = 3; j >= 0; --j) {
      auto &w = weight[x][node];
      U mid = lo + (uint64_t(hi - lo) + 1) * w[0] / (w[0] + w[1]);
      U b = reading ? U(code >= mid) : (y >> j) & 1;
      if (b)
        lo = mid;
      else
        hi = mid - 1;
      ++w[b];
      node = node * 2 + b;
      for (;;) {
        if ((lo ^ hi) < half) {
          if (!reading)
            emit(lo >> 31);
        } else if (lo >= q && hi < 3 * q) {
          lo -= q;
          hi -= q;
          code -= q;
          ++pending;
        } else
          break;
        lo *= 2;
        hi = hi * 2 + 1;
        if (reading)
          code = code * 2 + read_bit();
      }
    }
    return node - 16;
  }
  void finish() {
    ++pending;
    emit(lo >= (1U << 30));
  }
};
template <class Fn> void predict(int n, const Code &c, Fn fn) {
  constexpr int N = 1024;
  Panel<N> p{};
  pairs(n, [&](int a, int b, int i) {
    p.a[i % N] = a;
    p.b[i % N] = b;
    p.i[i % N] = i;
    if (i % N == N - 1 || i + 1 == count(n)) {
      auto x = p.eval(c);
      for (int j = 0; j <= i % N; ++j)
        fn(i - i % N + j, x[j]);
    }
  });
}
Bytes decode(Bytes &v) {
  int n = v[0] + 256 * v[1], len = v[2];
  Code c(v.begin() + 4, v.begin() + 4 + len);
  Bytes y(count(n));
  Coder in(v, 4 + len, true);
  predict(n, c, [&](int i, U x) { y[i] = v[3] ? in.transfer(x, 0) : x; });
  return y;
}
void trial(string name, const Data &d, int budget, U shift = 0) {
  int tried = 0;
  Code c = select_code(d, budget, tried, shift);
  Bytes out = {uint8_t(d.n), uint8_t(d.n >> 8), uint8_t(c.size()), 1};
  out.insert(out.end(), c.begin(), c.end());
  size_t header = out.size();
  Coder enc(out, header, false);
  int errors = 0;
  predict(d.n, c, [&](int i, U x) {
    errors += x != d.y[i];
    enc.transfer(x, d.y[i]);
  });
  enc.finish();
  if (!errors) {
    out.resize(header);
    out[3] = 0;
  }
  check(decode(out) == d.y);
  cout << name << ',' << budget << ',' << tried << ',' << c << ',' << c.size()
       << ',' << errors << ',' << out.size() - header << ',' << out.size()
       << endl;
}
int main(int argc, char **argv) {
  check(argc >= 2 && argc <= 4);
  U shift = argc == 4 ? stoul(argv[3]) : 0;
  cout << "input,budget,evaluations,expression,tokens,mismatches,conditional_"
          "bytes,total_bytes"
       << endl;
  if (argc == 2) {
    Data d = read_file(argv[1]);
    for (int budget : {0, 5, limit})
      trial("external", d, budget);
    return 0;
  }
  for (string name : {"stairs", "weights", "mixture", "noise", "cubic",
                      "random", "graph", "vector"}) {
    Data d = name == "graph"    ? read_file(argv[1])
             : name == "vector" ? read_file(argv[2])
                                : synthetic(name);
    for (int budget : {0, 5, limit})
      trial(name, d, budget, shift);
  }
}
