// Exact recovery in the supplied two-group family. Input values are rank - 1.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Bytes = vector<uint8_t>;

struct Model {
  Bytes group, x, y;
  explicit Model(int n) : group(n), x(n), y(n) {}
  int operator()(int i, int j) const {
    return group[i] == group[j] ? (x[i] + x[j]) % 16 : abs(y[i] - y[j]);
  }
};

void check(bool ok) {
  if (!ok)
    throw runtime_error("bad format or reconstruction");
}

Bytes render(const Model &m) {
  unsigned n = m.group.size();
  Bytes out = {'S', 'R', '0', '1', uint8_t(n), uint8_t(n >> 8), 0, 0, 16, 4};
  int k = 0;
  for (unsigned i = 0; i < n; ++i)
    for (unsigned j = i + 1; j < n; ++j) {
      if (k++ % 2)
        out.back() |= m(i, j) << 4;
      else
        out.push_back(m(i, j));
    }
  return out;
}

Bytes encode(const Model &m) {
  unsigned n = m.group.size();
  Bytes code = {'I', 'X', '0', '1', uint8_t(n), uint8_t(n >> 8), 0, 0};
  code.resize(8 + (n + 7) / 8);
  for (unsigned i = 0; i < n; ++i)
    code.at(8 + i / 8) |= m.group[i] << (i % 8);
  for (unsigned i = 0; i < n; ++i)
    code.push_back(m.x[i] + 16 * m.y[i]);
  return code;
}

Bytes decode(const Bytes &code) {
  if (code.at(0) == 'S')
    return code; // Packed fallback
  check(string(code.begin(), code.begin() + 4) == "IX01");
  int n = code.at(4) + 256 * code.at(5);
  Model m(n);
  for (int i = 0; i < n; ++i) {
    m.group[i] = (code.at(8 + i / 8) >> (i % 8)) & 1;
    auto b = code.at(8 + (n + 7) / 8 + i);
    m.x[i] = b & 15;
    m.y[i] = b >> 4;
  }
  return render(m);
}

struct Table {
  int n;
  Bytes rows;
  explicit Table(const Bytes &packed) : n(packed.at(4) + 256 * packed.at(5)) {
    check(n >= 4 && n <= 8192 &&
          packed.size() == 10 + (size_t(n) * (n - 1) + 3) / 4);
    check(string(packed.begin(), packed.begin() + 4) == "SR01" &&
          packed[6] == 0 && packed[7] == 0 && packed[8] == 16 &&
          packed[9] == 4);
    rows.resize(size_t(n) * n);
    int k = 0;
    for (int i = 0; i < n; ++i)
      for (int j = i + 1; j < n; ++j, ++k) {
        rows[i * n + j] = rows[j * n + i] =
            (packed[k / 2 + 10] >> (4 * (k % 2))) & 15;
      }
  }
  int operator()(int i, int j) const { return rows[i * n + j]; }
};

// Group parity rows modulo complementation, stopping at the fifth pattern.
pair<Bytes, int> normalize(const Table &r) {
  Bytes types(r.n);
  vector<Bytes> rows;
  for (int i = 0; i < r.n; ++i) {
    Bytes row(r.n);
    for (int j = 0; j < r.n; ++j)
      row[j] = (r(i, j) ^ r(i, 0)) & 1;
    auto pos = find(rows.begin(), rows.end(), row);
    types[i] = pos - rows.begin();
    if (pos == rows.end())
      rows.push_back(row);
    if (rows.size() > 4)
      break;
  }
  return {types, int(rows.size())};
}

optional<Model> solve(const Table &r, const Bytes &types, int partner) {
  Model m(r.n);
  vector<int> side[2];
  for (int i = 0; i < r.n; ++i) {
    m.group[i] = types[i] != 0 && types[i] != partner;
    side[m.group[i]].push_back(i);
  }
  for (const auto &g : side) {
    if (g.size() < 3)
      return nullopt;
    int a = g[0], b = g[1], c = g[2];
    int twice = (r(a, b) + r(a, c) + 16 - r(b, c)) % 16;
    if (twice % 2)
      return nullopt;
    m.x[a] = twice / 2;
    for (int i : g)
      if (i != a)
        m.x[i] = (r(a, i) + 16 - m.x[a]) % 16;
    for (int i : g)
      for (int j : g)
        if (i < j && m(i, j) != r(i, j))
          return nullopt;
  }
  // A maximum cross-group difference fixes both endpoints up to reflection.
  for (int a : side[0])
    for (int b : side[1])
      if (r(a, b) == 15) {
        for (int i : side[0])
          m.y[i] = 15 - r(i, b);
        for (int j : side[1])
          m.y[j] = r(j, a);
        for (int i : side[0])
          for (int j : side[1])
            if (m(i, j) != r(i, j))
              return nullopt;
        return m;
      }
  return nullopt;
}

bool trial(const string &name, const Bytes &input) {
  Bytes result = input;
  Table r(input);
  auto [types, patterns] = normalize(r);
  int valid = 0;
  if (patterns == 4) {
    for (int partner = 1; partner <= 3; ++partner) {
      auto m = solve(r, types, partner);
      if (!m)
        continue;
      ++valid;
      auto code = encode(*m);
      check(decode(code) == input);
      if (code.size() < result.size())
        result = code;
    }
  }
  check(decode(result) == input);
  cout << name << ',' << r.n << ',' << (r.n * (r.n - 1) / 2) << ',' << patterns
       << ',' << valid << ',' << input.size() << ',' << result.size() << '\n';
  return result.size() < input.size();
}

int main(int argc, char **argv) {
  cout << "file,n,pairs,patterns_capped_at_5,valid_partitions,packed,chosen\n";
  for (int i = 1; i < argc; ++i) {
    ifstream f(argv[i], ios::binary);
    check(bool(f));
    trial(argv[i], Bytes(istreambuf_iterator<char>(f), {}));
  }
  for (int seed = 34001; seed <= 34100; ++seed) {
    mt19937 gen(seed);
    Model m(768);
    for (int i = 0; i < 768; ++i) {
      m.group[i] = gen() % 2;
      m.x[i] = gen() % 16;
      m.y[i] = gen() % 16;
    }
    auto target = render(m);
    check(trial("fresh-" + to_string(seed), target));
    if (seed == 34001) {
      target[10] ^= 1;
      check(!trial("one-altered-entry", target));
      auto short_range = m;
      for (auto &y : short_range.y)
        y %= 15;
      check(!trial("no-diameter", render(short_range)));
      for (int i = 0; i < 768; ++i)
        m.y[i] = m.x[i];
      check(!trial("same-coordinates", render(m)));
    }
  }
}
