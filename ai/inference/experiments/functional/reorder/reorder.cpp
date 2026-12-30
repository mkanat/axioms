// A whole-list codec for four-bit symmetric rank tables. Input is ranks.bin.
// The only information transmitted is the byte array returned by encode().
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#include <zstd.h>

using Bytes = std::vector<uint8_t>;
using Matrix = std::vector<Bytes>;

struct Order {
  std::vector<int> id, parent;
};

// Use a fixed set of evenly spaced columns to compare rows. Subtracting
// the squared difference of means makes the distance invariant to shifts.
std::pair<Order, Order> arrange(const Matrix &a, int k) {
  int n = a.size();
  Matrix sketch(n, Bytes(k));
  std::vector<int> sums(n), parent(n);
  for (int i = 0; i < n; ++i) {
    for (int j = 0; j < k; ++j)
      sketch[i][j] = a[i][j * n / k];
    sums[i] = std::accumulate(sketch[i].begin(), sketch[i].end(), 0);
  }
  std::vector<std::vector<int64_t>> cost(n, std::vector<int64_t>(n));
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < i; ++j) {
      int q = 0;
      for (int t = 0; t < k; ++t) {
        int d = sketch[i][t] - sketch[j][t];
        q += d * d;
      }
      int64_t delta = sums[i] - sums[j];
      cost[i][j] = cost[j][i] = int64_t(k) * q - delta * delta;
    }
  auto make = [&](bool tree) {
    std::vector<bool> visited(n);
    std::vector<int64_t> best(n, std::numeric_limits<int64_t>::max());
    Order result;
    int u = 0;
    for (int i = 0; i < n; ++i) {
      visited[u] = true;
      result.id.push_back(u);
      result.parent.push_back(parent[u]);
      int next = -1;
      for (int v = 0; v < n; ++v) {
        if (visited[v])
          continue;
        if (!tree || cost[u][v] < best[v]) {
          best[v] = cost[u][v];
          parent[v] = i;
        }
        if (next < 0 || best[v] < best[next])
          next = v;
      }
      u = next;
    }
    return result;
  };
  return {make(false), make(true)};
}

void append16(Bytes &out, int v) {
  out.push_back(v & 255);
  out.push_back(v >> 8);
}

Bytes pack(const Matrix &a, const Bytes &header) {
  Bytes out(header.begin(), header.begin() + 10);
  bool high = false;
  for (size_t i = 0; i < a.size(); ++i)
    for (size_t j = i + 1; j < a.size(); ++j) {
      if (high)
        out.back() |= a[i][j] << 4;
      else
        out.push_back(a[i][j]);
      high = !high;
    }
  return out;
}

struct Metadata {
  Order order;
  std::vector<int> shift;
  std::vector<int> quality;
};

Metadata analyze(const Matrix &a, const Order &o) {
  Metadata meta{o, {}, {}};
  int n = a.size();
  for (int i = 0; i < n; ++i) {
    // Median row difference and fraction explained by that shift.
    int hist[31] = {};
    for (int j = 0; j < n; ++j)
      ++hist[15 + a[o.id[i]][j] - a[o.id[o.parent[i]]][j]];
    int total = 0, m = 0;
    while ((total += hist[m]) <= n / 2)
      ++m;
    meta.shift.push_back(m - 15);
    int matches = hist[m];
    meta.quality.push_back(matches * 100 >= 99 * n ? 3
                           : matches * 10 >= 8 * n ? 2
                           : matches * 2 >= n      ? 1
                                                   : 0);
  }
  return meta;
}

// Symmetry makes both the references available when decoding row i in
// increasing j. Diagonal cells are dummies with value zero.
int predict(const Matrix &a, int i, int j, const Metadata &m, int mode) {
  auto &o = m.order;
  if (mode == 0)
    return 0;
  const int u = o.id[i], v = o.id[j], p = o.parent[i], q = o.parent[j];
  const int top = i ? a[o.id[p]][v] : 0;
  if (mode == 1)
    return i ? top : 0;
  int x = std::clamp(top + m.shift[i], 0, 15);
  int y = std::clamp(a[u][o.id[q]] + m.shift[j], 0, 15);
  if (!i)
    return q == i ? 0 : y;
  if (mode == 2 || q == i || m.quality[i] > m.quality[j])
    return x;
  if (m.quality[j] > m.quality[i])
    return y;
  return (x + y + 1) / 2;
}

// Each context estimates a cumulative distribution on the 16 residuals.
// Forward encounter order fixes all updates on both sides. Range ANS
// encodes the resulting intervals in reverse order.
struct Interval {
  uint16_t start, frequency;
};
struct Histogram {
  std::array<uint32_t, 16> count{};
  uint32_t total = 0;
  uint32_t boundary(uint32_t partial, int symbol) const {
    if (!total)
      return symbol * 2048;
    return symbol + partial * 32752 / total;
  }
  Interval interval(int &symbol, bool decode, unsigned slot) {
    uint32_t partial = 0, lo = 0, hi = 0;
    if (decode) {
      symbol = 0;
      for (;; ++symbol) {
        partial += count[symbol];
        hi = boundary(partial, symbol + 1);
        if (hi > slot)
          break;
        lo = hi;
      }
    } else {
      for (int k = 0; k < symbol; ++k)
        partial += count[k];
      lo = boundary(partial, symbol);
      hi = boundary(partial + count[symbol], symbol + 1);
    }
    count[symbol]++;
    if (++total == 65000) {
      total = 0;
      for (auto &v : count)
        total += (v = (v + 1) / 2);
    }
    return {uint16_t(lo), uint16_t(hi - lo)};
  }
};

struct Estimate {
  int guess, ctx;
};
Estimate estimate(const Matrix &a, int i, int j, const Metadata &m, int mode) {
  auto &o = m.order;
  const int u = o.id[i], v = o.id[j], p = o.parent[i], q = o.parent[j];
  if (!i || q == i)
    return {predict(a, i, j, m, 3), 0};
  int x = std::clamp(a[o.id[p]][v] + m.shift[i], 0, 15);
  int y = std::clamp(a[u][o.id[q]] + m.shift[j], 0, 15);
  int qi = m.quality[i], qj = m.quality[j];
  if (qi < qj || (qi == qj && x < y)) {
    std::swap(x, y);
    std::swap(qi, qj);
  }
  int guess = qi > qj ? x : (x + y + 1) / 2;
  int diff = std::clamp(y - x, -3, 3);
  int ctx = (qi * 4 + qj) * 7 + diff + 3;
  if (mode == 5) {
    int z = a[o.id[p]][o.id[q]] + m.shift[i] + m.shift[j];
    int skew = std::clamp(guess - z, -2, 2);
    ctx = ctx * 5 + skew + 2;
  }
  return {guess, 1 + ctx * 16 + guess};
}

constexpr unsigned lower = 1u << 23;

void encodeAns(const Matrix &a, const Metadata &meta, int mode, Bytes &out) {
  std::vector<Histogram> hist(16 * 7 * 5 * 16 + 1);
  std::vector<Interval> intervals;
  const int n = a.size();
  intervals.reserve(n * (n - 1) / 2);
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) {
      auto [guess, ctx] = estimate(a, i, j, meta, mode);
      int sym = (a[meta.order.id[i]][meta.order.id[j]] - guess) & 15;
      intervals.push_back(hist[ctx].interval(sym, false, 0));
    }
  unsigned state = lower;
  for (auto it = intervals.rbegin(); it != intervals.rend(); ++it) {
    unsigned freq = it->frequency;
    while (state >= 65536u * freq) {
      out.push_back(state & 255);
      state >>= 8;
    }
    state = ((state / freq) << 15) + (state % freq) + it->start;
  }
  for (int i = 0; i < 4; ++i) {
    out.push_back(state & 255);
    state >>= 8;
  }
}

Matrix decodeAns(const Bytes &file, const Metadata &meta, int mode,
                 size_t start) {
  std::vector<Histogram> hist(16 * 7 * 5 * 16 + 1);
  const int n = meta.order.id.size();
  Matrix a(n, Bytes(n));
  size_t pos = file.size();
  unsigned state = 0;
  for (int i = 0; i < 4; ++i)
    state = (state << 8) + file.at(--pos);
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) {
      auto [guess, ctx] = estimate(a, i, j, meta, mode);
      int sym = 0;
      unsigned slot = state & 32767;
      auto [begin, freq] = hist[ctx].interval(sym, true, slot);
      state = (state >> 15) * freq + slot - begin;
      while (state < lower)
        state = (state << 8) + file.at(--pos);
      int u = meta.order.id[i], v = meta.order.id[j];
      a[u][v] = a[v][u] = (guess + sym) & 15;
    }
  if (pos != start || state != lower)
    throw std::runtime_error("incomplete decoding");
  return a;
}

Bytes encode(const Matrix &a, const Order &o, const Bytes &input, int order,
             int mode) {
  int n = a.size();
  Bytes out(input.begin(), input.begin() + 10);
  out.push_back(order);
  out.push_back(mode);
  auto meta = analyze(a, o);
  if (order != 0)
    for (int id : o.id)
      append16(out, id);
  if (order == 2)
    for (int p : o.parent)
      append16(out, p);
  if (mode >= 2)
    for (int i = 0; i < n; ++i)
      out.push_back((meta.shift[i] + 15) * 4 + meta.quality[i]);
  if (mode >= 4) {
    encodeAns(a, meta, mode, out);
    return out;
  }
  Bytes residual;
  bool high = false;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) {
      int r = (a[o.id[i]][o.id[j]] - predict(a, i, j, meta, mode)) & 15;
      if (high)
        residual.back() |= r << 4;
      else
        residual.push_back(r);
      high = !high;
    }
  size_t start = out.size();
  out.resize(start + ZSTD_compressBound(residual.size()));
  size_t used = ZSTD_compress(out.data() + start, out.size() - start,
                              residual.data(), residual.size(), 9);
  if (ZSTD_isError(used))
    throw std::runtime_error("compression");
  out.resize(start + used);
  return out;
}

Bytes decode(const Bytes &file) {
  int n = file[4] + 256 * file[5], order = file[10], mode = file[11];
  int pos = 12;
  auto next = [&]() {
    int x = file[pos] + 256 * file[pos + 1];
    pos += 2;
    return x;
  };
  Metadata m;
  for (int i = 0; i < n; ++i)
    m.order.id.push_back(order == 0 ? i : next());
  for (int i = 0; i < n; ++i)
    m.order.parent.push_back(order == 2 ? next() : std::max(i - 1, 0));
  if (mode >= 2)
    for (int i = 0; i < n; ++i) {
      int v = file[pos++];
      m.shift.push_back(v / 4 - 15);
      m.quality.push_back(v % 4);
    }
  if (mode >= 4)
    return pack(decodeAns(file, m, mode, pos), file);
  Bytes residual((size_t(n) * (n - 1) / 2 + 1) / 2);
  size_t used = ZSTD_decompress(residual.data(), residual.size(),
                                file.data() + pos, file.size() - pos);
  if (used != residual.size())
    throw std::runtime_error("decompression");
  Matrix a(n, Bytes(n));
  int t = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++t) {
      int u = m.order.id[i], v = m.order.id[j];
      int r = residual[t / 2] >> (4 * (t % 2));
      a[u][v] = a[v][u] = (r + predict(a, i, j, m, mode)) & 15;
    }
  return pack(a, file);
}

void run(const std::string &name) {
  std::ifstream stream(name, std::ios::binary);
  Bytes raw(std::istreambuf_iterator<char>(stream), {});
  if (raw.size() != 9359021 || raw[9] != 4 || raw[6] || raw[7])
    throw std::runtime_error("expected frozen input");
  int n = raw[4] + 256 * raw[5];
  if (n != 6119)
    throw std::runtime_error("expected 6,119 words");
  Matrix a(n, Bytes(n));
  Order identity;
  int t = 0;
  for (int i = 0; i < n; ++i) {
    identity.id.push_back(i);
    identity.parent.push_back(std::max(0, i - 1));
    for (int j = i + 1; j < n; ++j, ++t)
      a[i][j] = a[j][i] = (raw[10 + t / 2] >> (4 * (t % 2))) & 15;
  }
  for (int k : {512, n}) {
    auto [near, tree] = arrange(a, k);
    std::array<Order, 3> orders{identity, near, tree};
    for (int order = k == n ? 2 : 0; order < 3; ++order)
      for (int mode = k == n ? 5 : 0; mode <= 5; ++mode) {
        Bytes file = encode(a, orders[order], raw, order, mode);
        if (decode(file) != raw)
          throw std::runtime_error("round trip");
        std::cout << name << ',' << k << ',' << order << ',' << mode << ','
                  << file.size() << std::endl;
      }
  }
}

int main(int argc, char **argv) {
  std::cout << "file,columns,order,predictor,bytes\n";
  for (int i = 1; i < argc; ++i)
    run(argv[i]);
}
