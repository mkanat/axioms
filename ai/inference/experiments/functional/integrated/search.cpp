// Exact, bounded search. The encoder proposes models from a sample and
// compares complete byte strings. No generation-specific dispatch.
#include "common.hpp"
#include "functions.hpp"
#include "cuts.hpp"
#include "labels.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <span>
#include <stdexcept>
#include <string>
#include <zstd.h>

namespace {
using namespace fc;
using namespace std;
using Keys = vector<uint32_t>;
using Slice = span<const uint32_t>;
constexpr int maxDepth = 3;
void require(bool condition) {
  if (!condition)
    throw runtime_error("invalid rank file, description or round trip");
}
Bytes load(const string &path) {
  ifstream f(path, ios::binary);
  require(bool(f));
  return Bytes(istreambuf_iterator<char>(f), {});
}
void save(const string &path, const Bytes &data) {
  ofstream f(path, ios::binary);
  f.write(reinterpret_cast<const char *>(data.data()), data.size());
  f.close();
  require(bool(f));
}
void append(Bytes &to, const Bytes &from) {
  to.insert(to.end(), from.begin(), from.end());
}
void integer(Bytes &out, size_t v) {
  while (v >= 128) {
    out.push_back(128 | (v & 127));
    v >>= 7;
  }
  out.push_back(v);
}
struct Reader {
  const Bytes &bytes;
  size_t pos = 0;
  size_t number() {
    size_t v = 0;
    for (int i = 0; i < 35; i += 7) {
      unsigned x = bytes.at(pos++);
      v |= size_t(x & 127) << i;
      if (x < 128)
        return v;
    }
    throw runtime_error("bad length");
  }
  Bytes take(size_t count) {
    require(count <= bytes.size() - pos);
    pos += count;
    return Bytes(bytes.begin() + pos - count, bytes.begin() + pos);
  }
};
Bytes pack(const Bytes &values) {
  Bytes out((values.size() + 1) / 2);
  for (size_t i = 0; i < values.size(); ++i)
    out[i / 2] |= values[i] << ((i % 2) * 4);
  return out;
}
Bytes unpack(const Bytes &packed, size_t n) {
  require(packed.size() == (n + 1) / 2);
  if (n % 2)
    require(!(packed.back() >> 4));
  Bytes v(n);
  for (size_t i = 0; i < n; ++i)
    v[i] = (packed[i / 2] >> (4 * (i % 2))) & 15;
  return v;
}
Table parse(const Bytes &data) {
  require(data.size() >= 10 &&
          string(data.begin(), data.begin() + 4) == "SR01" && !data[6] &&
          !data[7] && data[8] == 16 && data[9] == 4);
  int n = data[4] + data[5] * 256;
  require(n >= 2 && n <= 6500);
  return {n, unpack(Bytes(data.begin() + 10, data.end()), n * (n - 1) / 2)};
}
Keys allPairs(int n) {
  Keys keys;
  keys.reserve(n * (n - 1) / 2);
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b)
      keys.push_back((a << 16) | b);
  return keys;
}
int indexOf(uint32_t k, int n) {
  int a = k >> 16, b = k & 65535;
  return a * (2 * n - a - 1) / 2 + b - a - 1;
}
Point point(uint32_t k, const vector<int> &mapping) {
  int a = k >> 16, b = k & 65535;
  return {a, b, mapping[a], mapping[b], 0};
}
void improve(Bytes &best, Bytes option) {
  if (best.empty() || option.size() < best.size())
    best = move(option);
}
Bytes zip(const Bytes &raw) {
  Bytes z(ZSTD_compressBound(raw.size()));
  size_t len = ZSTD_compress(z.data(), z.size(), raw.data(), raw.size(), 3);
  require(!ZSTD_isError(len));
  z.resize(len);
  return z;
}
Bytes expand(const Bytes &z, size_t limit) {
  size_t bytes = ZSTD_getFrameContentSize(z.data(), z.size());
  require(bytes <= limit);
  Bytes raw(bytes);
  require(ZSTD_decompress(raw.data(), bytes, z.data(), z.size()) == bytes);
  return raw;
}
// 0: exact, 1: four-bit values, 2: gaps and values, +2 if compressed.
Bytes errors(const Bytes &residuals) {
  auto count =
      residuals.size() - std::count(residuals.begin(), residuals.end(), 0);
  if (count == 0)
    return {0};
  Bytes best;
  auto trial = [&](int tag, const Bytes &payload) {
    Bytes candidate{uint8_t(tag)};
    integer(candidate, payload.size());
    append(candidate, payload);
    improve(best, move(candidate));
  };
  auto dense = pack(residuals);
  trial(1, dense);
  if (dense.size() >= 32)
    trial(3, zip(dense));
  if (count * 4 <= residuals.size()) {
    Bytes sparse;
    size_t prev = 0;
    for (size_t j = 0; j < residuals.size(); ++j)
      if (residuals[j]) {
        integer(sparse, (j - prev) * 16 + residuals[j]);
        prev = j + 1;
      }
    trial(2, sparse);
    if (sparse.size() >= 32)
      trial(4, zip(sparse));
  }
  return best;
}
Bytes readErrors(Reader &input, size_t n) {
  int tag = input.bytes.at(input.pos++);
  if (!tag)
    return Bytes(n);
  require(tag <= 4);
  auto data = input.take(input.number());
  if (tag > 2)
    data = expand(data, 4 * n);
  if (tag & 1)
    return unpack(data, n);
  Reader gaps{data};
  Bytes v(n);
  size_t p = 0;
  while (gaps.pos < data.size()) {
    size_t e = gaps.number();
    p += e >> 4;
    v.at(p++) = e & 15;
  }
  return v;
}
struct Plan {
  Bytes file;
  int leaves = 1;
  int splits = 0;
  int extras = 0;
};
void keep(Plan &best, Plan trial) {
  if (best.file.empty() || trial.file.size() < best.file.size())
    best = move(trial);
}
struct Fits {
  Plan base, full, plain, tree;
};
// Return single predictors without and with residual formulas, and their
// corresponding trees. All four variants can use the same proposed cut.
struct Search {
  const Table &table;
  const vector<int> &id;
  mt19937 rng{38113};
  vector<pair<Bytes, bool>> path;
  Point at(uint32_t k) const {
    auto p = point(k, id);
    p.v = table.values[indexOf(k, table.n)];
    return p;
  }
  vector<Point> neighborhoods(const vector<Point> &sample) const {
    vector<Point> grids;
    for (auto p : sample) {
      if (p.a + 2 >= p.b || p.b + 2 >= table.n)
        continue;
      size_t start = grids.size();
      bool valid = true;
      for (int i = 0; i < 3 && valid; ++i)
        for (int j = 0; j < 3 && valid; ++j) {
          auto z = at(((p.a + i) << 16) | (p.b + j));
          for (const auto &[t, side] : path)
            if (left(t, z) != side) {
              valid = false;
              break;
            }
          grids.push_back(z);
        }
      if (!valid)
        grids.resize(start);
      if (grids.size() >= 24 * 9)
        break;
    }
    return grids;
  }
  Plan terminal(Slice keys, const Bytes &formula, bool extra) const {
    Bytes vals(keys.size());
    size_t i = 0;
    for (uint32_t k : keys) {
      Point p = at(k);
      int v = p.v;
      p.v = 0;
      vals[i++] = (v - (formula.empty() ? 0 : predict(formula, p))) & 15;
    }
    Bytes file{0};
    integer(file, formula.size());
    append(file, formula);
    append(file, errors(vals));
    return {move(file), 1, 0, int(extra)};
  }
  static Plan join(const Bytes &test, const Plan &a, const Plan &b) {
    Bytes f{1};
    integer(f, test.size());
    append(f, test);
    int length = int(f.size());
    append(f, a.file);
    append(f, b.file);
    return {move(f), a.leaves + b.leaves, length + a.splits + b.splits,
            a.extras + b.extras};
  }
  Fits fit(Slice keys, int depth) {
    size_t size = min<size_t>(keys.size(), 98304);
    vector<Point> sample;
    sample.reserve(size);
    if (keys.size() == size) {
      for (auto k : keys)
        sample.push_back(at(k));
      shuffle(sample.begin(), sample.end(), rng);
    } else {
      for (size_t i = 0; i < size; ++i)
        sample.push_back(at(keys[rng() % keys.size()]));
    }
    vector<Point> train(sample.begin(),
                        sample.begin() + min<size_t>(4096, size));
    auto grids = neighborhoods(train);
    auto simple = formulas(train, false, grids),
         extended = formulas(train, true, grids);
    Fits result;
    result.base = terminal(keys, {}, false);
    vector<Bytes> used;
    auto refine = [&](Plan &best, const vector<Bytes> &rules, bool added) {
      int count = 0;
      for (auto &rule : rules) {
        if (rule.empty() || find(used.begin(), used.end(), rule) != used.end())
          continue;
        used.push_back(rule);
        keep(best, terminal(keys, rule, added));
        if (++count == 2)
          break;
      }
    };
    refine(result.base, simple, false);
    used = simple; // Only refinements qualify for the additional trials.
    result.full = result.base;
    refine(result.full, extended, true);
    result.plain = result.base;
    result.tree = result.full;
    if (depth == 0 || keys.size() < 128 || result.base.file.size() <= 8)
      return result;
    for (const auto &rule : simple)
      if (extended.size() < 12 &&
          find(extended.begin(), extended.end(), rule) == extended.end())
        extended.push_back(rule);
    auto test = cut(sample, extended);
    if (test.empty())
      return result;
    Keys first, second;
    for (auto k : keys)
      (left(test, point(k, id)) ? first : second).push_back(k);
    if (first.empty() || second.empty())
      return result;
    path.emplace_back(test, true);
    auto a = fit(first, depth - 1);
    path.back().second = false;
    auto b = fit(second, depth - 1);
    path.pop_back();
    keep(result.tree, join(test, a.tree, b.tree));
    keep(result.plain, join(test, a.plain, b.plain));
    keep(result.tree, result.plain);
    return result;
  }
};
void restore(Reader &reader, Slice keys, const vector<int> &id, Table &table,
             int depth) {
  unsigned tag = reader.bytes.at(reader.pos++);
  auto rule = reader.take(reader.number());
  if (tag == 0) {
    auto e = readErrors(reader, keys.size());
    size_t i = 0;
    for (auto k : keys) {
      int pred = rule.empty() ? 0 : predict(rule, point(k, id));
      table.values[indexOf(k, table.n)] = (pred + e[i++]) & 15;
    }
    return;
  }
  require(tag == 1 && depth > 0);
  Keys first, second;
  for (auto k : keys)
    (left(rule, point(k, id)) ? first : second).push_back(k);
  require(!first.empty() && !second.empty());
  restore(reader, first, id, table, depth - 1);
  restore(reader, second, id, table, depth - 1);
}
Bytes decode(const Bytes &file) {
  if (file.at(0) == 'S') {
    parse(file);
    return file;
  }
  Reader r{file};
  require(r.take(4) == Bytes({'R', 'F', '0', '1'}));
  int n = int(r.number());
  require(n >= 2 && n <= 6500);
  int width = file.at(r.pos++);
  require(width <= 13);
  vector<int> id(n);
  if (!width)
    iota(id.begin(), id.end(), 0);
  else {
    size_t offset = r.pos * 8;
    for (auto &x : id) {
      for (int j = 0; j < width; ++j, ++offset)
        x |= ((file.at(offset / 8) >> (offset % 8)) & 1) << j;
      require(x < n);
    }
    r.pos = (offset + 7) / 8;
  }
  Table t{n, Bytes(n * (n - 1) / 2)};
  restore(r, allPairs(n), id, t, maxDepth);
  require(r.pos == file.size());
  Bytes out = {'S', 'R', '0', '1', uint8_t(n), uint8_t(n >> 8), 0, 0, 16, 4};
  append(out, pack(t.values));
  return out;
}
Bytes header(int n, const vector<int> &id, bool direct) {
  Bytes result{'R', 'F', '0', '1'};
  integer(result, n);
  int w = direct ? 0
                 : max(1, int(bit_width(
                              unsigned(*max_element(id.begin(), id.end())))));
  result.push_back(w);
  if (w) {
    size_t bit = result.size() * 8;
    result.resize(result.size() + (w * n + 7) / 8);
    for (int x : id) {
      require(x >= 0 && x < n);
      for (int j = 0; j < w; ++j, ++bit)
        result[bit / 8] |= ((x >> j) & 1) << (bit % 8);
    }
  }
  return result;
}
void encode(const string &path, const string &target) {
  auto raw = load(path);
  Table table = parse(raw);
  auto pairs = allPairs(table.n);
  vector<vector<int>> maps(1, vector<int>(table.n));
  iota(maps.front().begin(), maps.front().end(), 0);
  if (table.n >= 32)
    for (auto &id : labels(table)) {
      require(id.size() == size_t(table.n));
      if (find(maps.begin(), maps.end(), id) == maps.end())
        maps.push_back(move(id));
    }
  Bytes best = raw;
  size_t chosen = 0;
  Plan structure;
  array<size_t, 6> sizes;
  sizes.fill(raw.size());
  for (size_t j = 0; j < maps.size(); ++j) {
    auto h = header(table.n, maps[j], j == 0);
    Search search{table, maps[j], mt19937{38113}, {}};
    auto fit = search.fit(pairs, maxDepth);
    auto inspect = [&](const Plan &plan, int slot) {
      Bytes file = h;
      append(file, plan.file);
      require(decode(file) == raw);
      sizes[slot] = min(sizes[slot], file.size());
      if (file.size() < best.size()) {
        best = move(file);
        structure = plan;
        chosen = j;
      }
    };
    if (!j) {
      inspect(fit.base, 0);
      inspect(fit.full, 1);
      inspect(fit.tree, 2);
    }
    inspect(fit.full, 3);
    inspect(fit.plain, 4);
    inspect(fit.tree, 5);
  }
  save(target, best);
  require(decode(load(target)) == raw);
  cout << path << ',' << raw.size();
  for (auto v : sizes)
    cout << ',' << v;
  cout << ',' << chosen << ',' << structure.leaves << ',' << structure.splits
       << ',' << structure.extras << endl;
}
} // namespace
int main(int argc, char **argv) {
  require(argc == 4);
  if (string(argv[1]) == "encode")
    encode(argv[2], argv[3]);
  else if (string(argv[1]) == "decode")
    save(argv[3], decode(load(argv[2])));
  else
    throw runtime_error("Expected encode or decode, input and output");
}
