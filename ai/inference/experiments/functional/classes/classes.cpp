// Symbolic recovery of a hidden operation on classes of Entities.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>

using Bytes = std::vector<uint8_t>;
using Ints = std::vector<int>;
using Table = std::vector<Bytes>;
using Counts = std::array<int, 16>;

void require(bool ok) {
  if (!ok)
    throw std::runtime_error("failed check");
}
int index(int a, int b) {
  if (b > a)
    std::swap(a, b);
  return a * (a + 1) / 2 + b;
}
int mode(const Counts &h) {
  return std::max_element(h.begin(), h.end()) - h.begin();
}
int size(const Bytes &b) { return int(b.size()); }

Table read(const std::string &path) {
  std::ifstream file(path, std::ios::binary);
  Bytes bytes((std::istreambuf_iterator<char>(file)), {});
  require(bytes.size() >= 10 &&
          std::string(bytes.begin(), bytes.begin() + 4) == "SR01" &&
          bytes[6] == 0 && bytes[7] == 0 && bytes[8] == 16 && bytes[9] == 4);
  int n = bytes[4] + 256 * bytes[5];
  require(n == 6119);
  int m = n * (n - 1) / 2;
  require(size(bytes) == 10 + (m + 1) / 2 && (bytes.back() >> 4) == 0);
  Table a(n, Bytes(n));
  int t = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++, t++)
      a[i][j] = a[j][i] = (bytes[10 + t / 2] >> (4 * (t % 2))) & 15;
  return a;
}

// A necessary equality of weighted sums filters pairs. Check every survivor.
Ints exact_classes(const Table &a) {
  int n = a.size();
  std::mt19937_64 rng(415);
  std::vector<uint64_t> w(n), h(n);
  for (auto &x : w)
    x = rng();
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
      h[i] += a[i][j] * w[j];
  Ints ids;
  int k = 0;
  for (int i = 0; i < n; i++) {
    int c = -1;
    for (int j = 0; j < i; j++) {
      if (h[i] - a[i][j] * w[j] != h[j] - a[i][j] * w[i])
        continue;
      bool ok = true;
      for (int t = 0; t < n; t++)
        if (t != i && t != j && a[i][t] != a[j][t]) {
          ok = false;
          break;
        }
      if (ok) {
        c = ids[j];
        break;
      }
    }
    ids.push_back(c < 0 ? k++ : c);
  }
  return ids;
}

// Row signatures on 128 fixed columns. Seed with farthest signatures or
// sample by squared distance. Refine by alternating modal choices.
Ints cluster(const Table &a, int k) {
  constexpr int width = 128;
  using Row = std::array<uint8_t, width>;
  int n = a.size();
  std::vector<Row> rows(n), centers(k);
  for (int i = 0; i < n; i++)
    for (int t = 0; t < width; t++)
      rows[i][t] = a[i][t * n / width];
  Ints dist(n, width + 1), c(n);
  auto assign = [&](int g) {
    for (int i = 0; i < n; i++) {
      int d = 0;
      for (int t = 0; t < width; t++)
        d += rows[i][t] != centers[g][t];
      if (d < dist[i]) {
        dist[i] = d;
        c[i] = g;
      }
    }
  };
  std::mt19937 rng(985);
  for (int g = 0; g < k; g++) {
    int s = 0;
    for (auto d : dist)
      s += d * d;
    int id = 0;
    if (s) {
      int p = rng() % s;
      while (p >= dist[id] * dist[id]) {
        p -= dist[id] * dist[id];
        id++;
      }
    }
    if (k <= 16)
      id = std::max_element(dist.begin(), dist.end()) - dist.begin();
    centers[g] = rows[id];
    assign(g);
  }
  for (int rep = 0; rep < 5; rep++) {
    std::vector<std::array<Counts, width>> counts(k);
    for (int i = 0; i < n; i++)
      for (int t = 0; t < width; t++)
        counts[c[i]][t][rows[i][t]]++;
    for (int g = 0; g < k; g++)
      for (int t = 0; t < width; t++)
        centers[g][t] = mode(counts[g][t]);
    Ints old = c;
    std::fill(dist.begin(), dist.end(), width + 1);
    for (int g = 0; g < k; g++)
      assign(g);
    if (c == old)
      break;
  }
  return c;
}

Bytes fit(const Table &a, const Ints &c, int k, bool exact) {
  Bytes result(index(k - 1, k - 1) + 1);
  std::vector<Counts> counts(exact ? 0 : size(result));
  for (int i = 0; i < int(a.size()); i++)
    for (int j = 0; j < i; j++) {
      int pos = index(c[i], c[j]);
      if (exact)
        result[pos] = a[i][j];
      else
        counts[pos][a[i][j]]++;
    }
  if (!exact)
    for (int p = 0; p < size(result); p++)
      result[p] = mode(counts[p]);
  return result;
}

// Each digit is added with its own modulus. The five partitions of four
// give the five tested groups with sixteen elements.
const std::array<Ints, 5> groups = {Ints{16}, Ints{8, 2}, Ints{4, 4},
                                    Ints{4, 2, 2}, Ints{2, 2, 2, 2}};
int sum(int x, int y, int g) {
  int z = 0, place = 1;
  for (int m : groups[g]) {
    z += ((x + y) % m) * place;
    x /= m;
    y /= m;
    place *= m;
  }
  return z;
}

// The first class serves as the origin. For a candidate generating set,
// derive every other class by repeated products and verify every relation.
bool discover(const Bytes &t, int g, Ints &labels, Bytes &out) {
  Ints inv(16, -1);
  for (int j = 0; j < 16; j++) {
    int r = t[index(0, j)];
    if (inv[r] >= 0)
      return false;
    inv[r] = j;
  }
  Ints ids(16); // the original class for each mixed-radix number
  auto extend = [&](this auto &&self, int axis, int place) -> bool {
    if (place == 16) {
      for (int a = 0; a < 16; a++)
        for (int b = 0; b <= a; b++)
          if (inv[t[index(ids[a], ids[b])]] != ids[sum(a, b, g)])
            return false;
      return true;
    }
    for (int x = 1; x < 16; x++) {
      int top = place * groups[g][axis], mask = 0;
      for (int j = place; j < top; j++)
        ids[j] = inv[t[index(ids[j - place], x)]];
      for (int j = 0; j < top; j++)
        mask |= 1 << ids[j];
      if (std::popcount(unsigned(mask)) == top && self(axis + 1, top))
        return true;
    }
    return false;
  };
  if (!extend(0, 1))
    return false;
  Ints radix(16);
  for (int j = 0; j < 16; j++) {
    radix[ids[j]] = j;
    out.push_back(t[index(0, ids[j])]);
  }
  for (auto &x : labels)
    x = radix[x];
  return true;
}

// Search all assignments of three distinct classes to 0,1,2. Six samples
// suffice for a symmetric polynomial of degree at most two in each argument
// in the binomial basis. Evaluate modulo 16 after integer division.
constexpr int polynomial = 5;
int evaluate(int a, int b, const Bytes &p) {
  int u = a * (a - 1) / 2, v = b * (b - 1) / 2;
  return (p[0] + p[1] * (a + b) + p[2] * (u + v) + p[3] * a * b +
          p[4] * (a * v + b * u) + p[5] * u * v) &
         15;
}
bool recover(const Bytes &t, int k, Ints &labels, Bytes &p) {
  for (int a = 0; a < k; a++)
    for (int b = 0; b < k; b++)
      if (a != b)
        for (int c = 0; c < k; c++)
          if (c != a && c != b) {
            int l = t[index(a, a)], m = t[index(a, b)], n = t[index(a, c)];
            int u = t[index(b, b)], v = t[index(b, c)], w = t[index(c, c)];
            Ints diff{l,
                      m - l,
                      n - 2 * m + l,
                      u - 2 * m + l,
                      v - n - 2 * u + 3 * m - l,
                      w - 4 * v + 2 * n + 4 * u - 4 * m + l};
            p.clear();
            for (int d : diff)
              p.push_back(d & 15);
            auto id = [](int i, int j, int h) { return (i * 16 + j) * 16 + h; };
            std::array<int, 4096> lookup{};
            for (int i = 0; i < k; i++)
              lookup[id(evaluate(i, 0, p), evaluate(i, 1, p),
                        evaluate(i, 2, p))] = i + 1;
            bool found = true;
            Ints newlabels(k);
            uint32_t used = 0;
            for (int i = 0; i < k; i++) {
              int r =
                  lookup[id(t[index(i, a)], t[index(i, b)], t[index(i, c)])] -
                  1;
              if (r < 0 || (used & (1U << r))) {
                found = false;
                break;
              }
              used |= 1U << r;
              newlabels[i] = r;
              for (int j = 0; j <= i; j++)
                if (t[index(i, j)] != evaluate(r, newlabels[j], p)) {
                  found = false;
                  break;
                }
              if (!found)
                break;
            }
            if (!found)
              continue;
            for (auto &x : labels)
              x = newlabels[x];
            return true;
          }
  return false;
}

Bytes pack(const Ints &values, int bits) {
  Bytes b((values.size() * bits + 7) / 8);
  int pos = 0;
  for (auto v : values)
    for (int j = 0; j < bits; j++, pos++)
      b[pos / 8] |= ((v >> j) & 1) << (pos % 8);
  return b;
}
Ints unpack(const Bytes &b, int &pos, int count, int bits) {
  Ints values(count);
  for (int &x : values)
    for (int j = 0; j < bits; j++, pos++)
      x |= ((b.at(pos / 8) >> (pos % 8)) & 1) << j;
  pos = (pos + 7) / 8 * 8;
  return values;
}

int predict(int a, int b, const Bytes &t, int g) {
  if (g == polynomial)
    return evaluate(a, b, t);
  return t[g < 0 ? index(a, b) : sum(a, b, g)];
}

Table decode(const Bytes &b) {
  int n = b[4] + 256 * b[5], k = b[10] + 256 * b[11], g = (b[12] & 63) - 1,
      pos = 13 * 8;
  bool sparse = b[12] & 128, periodic = b[12] & 64;
  Ints ids = unpack(b, pos, periodic ? k : n, std::bit_width(unsigned(k - 1)));
  if (periodic)
    for (int j = k; j < n; j++)
      ids.push_back(ids[j % k]);
  Ints table = unpack(
      b, pos, g < 0 ? index(k - 1, k - 1) + 1 : (g == polynomial ? 6 : 16), 4);
  Bytes t(table.begin(), table.end()), res(n * (n - 1) / 2);
  if (pos / 8 < size(b)) {
    size_t len = ZSTD_decompress(res.data(), res.size(), b.data() + pos / 8,
                                 b.size() - pos / 8);
    require(!ZSTD_isError(len));
    if (sparse) {
      int count = 0;
      for (int i = 0; i < 3; i++)
        count |= res[i] << (8 * i);
      Bytes raw(res.size());
      size_t read = 3 + count;
      int q = 0;
      for (int x = 0; x < count; x++) {
        int shift = 0;
        while (true) {
          int v = res.at(read++);
          q += (v & 127) << shift;
          if (v < 128)
            break;
          shift += 7;
        }
        raw.at(q++) = res.at(3 + x);
      }
      require(len == read);
      res.swap(raw);
    } else
      require(len == res.size());
  }
  Table a(n, Bytes(n));
  int p = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      int r = res[p++], guess = predict(ids[i], ids[j], t, g);
      a[i][j] = a[j][i] = (sparse && r) ? r - 1 : (guess + r) & 15;
    }
  return a;
}

Table synthetic(int g, int rate);

void measure(const std::string &name, const std::string &method, const Table &a,
             const Ints &ids, int k, const Bytes &t, int g = -1) {
  int n = a.size();
  Bytes b{'S', 'R', '0', '1',        uint8_t(n),      uint8_t(n >> 8), 0,
          0,   16,  4,   uint8_t(k), uint8_t(k >> 8), uint8_t(g + 1)};
  bool periodic = k < n && std::equal(ids.begin() + k, ids.end(), ids.begin());
  if (periodic)
    b[12] |= 64;
  Ints stored(ids.begin(), ids.begin() + (periodic ? k : n));
  for (auto v : {pack(stored, std::bit_width(unsigned(k - 1))),
                 pack(Ints(t.begin(), t.end()), 4)})
    b.insert(b.end(), v.begin(), v.end());
  int m = size(b), errors = 0;
  Bytes res;
  res.reserve(n * (n - 1) / 2);
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      int d = (a[i][j] - predict(ids[i], ids[j], t, g)) & 15;
      res.push_back(d);
      errors += d != 0;
    }
  if (g >= 0 && g < 5 && n == 2048)
    require(decode(b) == synthetic(g, 0));
  if (g >= 0 && n == 6119) {
    if (const char *folder = std::getenv("SAVE_MODELS")) {
      std::ofstream stream(std::string(folder) + "/" + name + "-" + method +
                               ".bin",
                           std::ios::binary);
      stream.write(reinterpret_cast<const char *>(b.data()), size(b));
      require(stream.good());
    }
  }
  if (errors) {
    b.resize(m + ZSTD_compressBound(res.size()));
    size_t len =
        ZSTD_compress(b.data() + m, b.size() - m, res.data(), res.size(), 3);
    require(!ZSTD_isError(len));
    b.resize(m + len);
    // For sparse errors, also try replacement symbols followed by
    // base-128 encoded gaps. Count the choice in the header.
    if (errors * 100 < size(res)) {
      Bytes raw;
      for (int i = 0; i < 3; i++)
        raw.push_back(errors >> (8 * i));
      int p = 0;
      for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
          if (res[p++])
            raw.push_back(a[i][j] + 1);
      int prev = -1;
      for (int i = 0; i < size(res); i++)
        if (res[i]) {
          int gap = i - prev - 1;
          while (gap >= 128) {
            raw.push_back((gap & 127) | 128);
            gap >>= 7;
          }
          raw.push_back(gap);
          prev = i;
        }
      Bytes z(ZSTD_compressBound(raw.size()));
      size_t sparse =
          ZSTD_compress(z.data(), z.size(), raw.data(), raw.size(), 3);
      require(!ZSTD_isError(sparse));
      if (sparse < len) {
        b.resize(m);
        b[12] |= 128;
        b.insert(b.end(), z.begin(), z.begin() + sparse);
      }
    }
  }
  require(decode(b) == a);
  std::cout << name << "," << method << "," << k << "," << g << "," << errors
            << "," << m << "," << size(b) - m << "," << size(b) << '\n';
}

int study(const std::string &name, const Table &a) {
  int n = a.size();
  Ints c = exact_classes(a);
  int k = 1 + *std::max_element(c.begin(), c.end());
  measure(name, "exact", a, c, k, fit(a, c, k, true));
  int found = -1;
  for (int h : {1, 4, 8, 16, 32, 64, 128, 256, 512}) {
    if (n < 3000 && h > 32)
      break;
    c = cluster(a, h);
    Bytes t = fit(a, c, h, false);
    measure(name, "fit", a, c, h, t);
    if (h == 16 || h == 32) {
      Ints labels = c;
      Bytes polynomial_terms;
      if (recover(t, h, labels, polynomial_terms)) {
        std::cerr << name << " polynomial";
        for (auto x : polynomial_terms)
          std::cerr << ' ' << int(x);
        std::cerr << '\n';
        measure(name, "polynomial", a, labels, h, polynomial_terms, polynomial);
      }
    }
    if (h == 16)
      for (int g = 0; g < 5; g++) {
        Ints labels = c;
        Bytes lut;
        if (discover(t, g, labels, lut)) {
          require(found == -1);
          found = g;
          measure(name, "group", a, labels, h, lut, g);
        }
      }
  }
  return found;
}

Table synthetic(int g, int rate) {
  std::mt19937 rng(137 + g);
  int n = 2048;
  Ints hidden(n);
  for (int i = 0; i < n; i++)
    hidden[i] = i % 16;
  std::array<int, 16> lut;
  std::iota(lut.begin(), lut.end(), 0);
  for (int i = n - 1; i > 0; i--)
    std::swap(hidden[i], hidden[rng() % (i + 1)]);
  for (int i = 15; i > 0; i--)
    std::swap(lut[i], lut[rng() % (i + 1)]);
  Table a(n, Bytes(n));
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      int z = lut[sum(hidden[i], hidden[j], g)];
      if (int(rng() % 100) < rate)
        z = (z + 1 + rng() % 15) % 16;
      a[i][j] = a[j][i] = z;
    }
  return a;
}

int main(int argc, char **argv) {
  require(argc == 7 || (argc == 3 && std::string(argv[1]) == "--single"));
  std::cout << "list,method,classes,group,errors,model_bytes,correction_bytes,"
               "total_bytes\n";
  if (argc == 3) {
    study("input", read(argv[2]));
    return 0;
  }
  for (int g = 0; g < 5; g++)
    for (int r : {0, 10})
      require(study("law" + std::to_string(g) + "-" + std::to_string(r),
                    synthetic(g, r)) == g);
  study("graph", read(argv[1]));
  study("vectors", read(argv[2]));
  study("addition", read(argv[3]));
  study("permuted", read(argv[4]));
  study("hierarchy", read(argv[5]));
  study("quartic", read(argv[6]));
}
