// Explicit post-hoc search for periodic exceptions on a triangular array.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Bytes = vector<uint8_t>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("bad input or reconstruction");
}
int f(int k, int a, int b) {
  if (k < 16)
    return k;
  if (k == 16)
    return (a + b) & 15;
  if (k == 17)
    return (b - a) & 15;
  if (k == 18)
    return (a ^ b) & 15;
  if (k == 19)
    return (a * b) & 15;
  throw runtime_error("invalid function");
}
struct Table {
  int n;
  Bytes data;
  explicit Table(int n) : n(n), data(n * (n - 1) / 2) {}
  int index(int a, int b) const { return a * (2 * n - a - 1) / 2 + b - a - 1; }
  void overlay(int k, int m = 1, int t = 0, int c = 0) {
    for (int a = 0; a < n; ++a) {
      int start = a + 1 + (c + m - ((a * t + a + 1) % m)) % m;
      for (int b = start; b < n; b += m)
        data[index(a, b)] = f(k, a, b);
    }
  }
};
Table read(const char *file) {
  ifstream in(file, ios::binary);
  Bytes raw(istreambuf_iterator<char>(in), {});
  check(raw.size() > 10 && string(raw.begin(), raw.begin() + 4) == "SR01" &&
        raw[9] == 4 && raw[6] == 0 && raw[7] == 0);
  int n = raw[4] + 256 * raw[5];
  check(n > 1 && n <= 2048);
  Table t(n);
  check(raw.size() == 10 + (t.data.size() + 1) / 2);
  for (size_t i = 0; i < t.data.size(); ++i)
    t.data[i] = raw[10 + i / 2] >> (4 * (i % 2)) & 15;
  return t;
}
int base(const Table &t) {
  array<int, 20> votes{};
  for (int a = 0; a < t.n; ++a)
    for (int b = a + 1; b < t.n; ++b) {
      int v = t.data[t.index(a, b)];
      votes[v]++;
      for (int k = 16; k < 20; ++k)
        votes[k] += v == f(k, a, b);
    }
  return int(max_element(votes.begin(), votes.end()) - votes.begin());
}
struct Rule {
  int gain = 0, m = 0, t = 0, c = 0, k = 0;
};
Rule fit(const Table &target, const Table &pred) {
  int n = target.n;
  vector<pair<int, int>> bad;
  array<int, 256> gaps{};
  for (int a = 0; a < n; ++a) {
    int last = -1;
    for (int b = a + 1; b < n; ++b) {
      int j = target.index(a, b);
      if (pred.data[j] == target.data[j])
        continue;
      bad.emplace_back(a, b);
      if (last >= 0 && b - last <= 255)
        ++gaps[b - last];
      last = b;
    }
  }
  Rule best;
  // Bounds for this experiment. A dense error set calls for another model.
  if (bad.size() < 4 || bad.size() * 5 > target.data.size())
    return best;
  vector<int> periods(254);
  iota(periods.begin(), periods.end(), 2);
  stable_sort(periods.begin(), periods.end(),
              [&](int x, int y) { return gaps[x] > gaps[y]; });
  periods.resize(8);
  for (int m : periods) {
    if (!gaps[m])
      break;
    for (int slope = 0; slope < m; ++slope) {
      array<int, 256> count{};
      for (auto [a, b] : bad)
        count[(slope * a + b) % m]++;
      int c =
          int(max_element(count.begin(), count.begin() + m) - count.begin());
      if (count[c] <= best.gain)
        continue;
      int covered = 0, correct = 0;
      array<int, 20> hits{};
      for (int a = 0; a < n; ++a) {
        int start = a + 1 + (c + m - ((slope * a + a + 1) % m)) % m;
        for (int b = start; b < n; b += m) {
          int j = target.index(a, b), v = target.data[j];
          ++covered;
          correct += pred.data[j] == v;
          ++hits[v];
          for (int k = 16; k < 20; ++k)
            hits[k] += v == f(k, a, b);
        }
      }
      check(covered - correct == count[c]);
      for (int k = 0; k < 20; ++k)
        if (hits[k] - correct > best.gain)
          best = {hits[k] - correct, m, slope, c, k};
    }
  }
  return best;
}
// Only the final uncovered errors cost four bytes apiece, 28+4 bits.
Bytes encode(const Table &target, int limit) {
  Table pred(target.n);
  int k = base(target);
  pred.overlay(k);
  Bytes b{'P', 'R', uint8_t(target.n), uint8_t(target.n >> 8), uint8_t(k), 0};
  while (b[5] < limit) {
    Rule r = fit(target, pred);
    if (r.gain <= 1)
      break;
    pred.overlay(r.k, r.m, r.t, r.c);
    b[5]++;
    for (int x : {r.k, r.m, r.t, r.c})
      b.push_back(x);
  }
  for (size_t i = 0; i < target.data.size(); ++i)
    if (target.data[i] != pred.data[i]) {
      unsigned v = (i << 4) | target.data[i];
      for (int j = 0; j < 4; ++j)
        b.push_back(v >> (8 * j));
    }
  return b;
}
Table decode(const Bytes &b) {
  Table pred(b.at(2) + 256 * b.at(3));
  pred.overlay(b.at(4));
  size_t pos = 6;
  for (int k = 0; k < b[5]; ++k, pos += 4)
    pred.overlay(b.at(pos), b.at(pos + 1), b.at(pos + 2), b.at(pos + 3));
  for (; pos < b.size(); pos += 4) {
    unsigned v = 0;
    for (int j = 0; j < 4; ++j)
      v |= unsigned(b.at(pos + j)) << (8 * j);
    pred.data.at(v >> 4) = v & 15;
  }
  return pred;
}
void run(const string &name, const Table &t) {
  auto a = encode(t, 0), b = encode(t, 6);
  check(decode(a).data == t.data && decode(b).data == t.data);
  int end = 6 + 4 * b[5];
  size_t packed = 10 + (t.data.size() + 1) / 2;
  cout << name << ',' << packed << ',' << a.size() << ',' << b.size() << ','
       << min(packed, b.size()) << ',' << (b.size() - end) / 4 << ','
       << int(b[4]);
  for (int i = 6; i < end; i += 4)
    cout << ' ' << int(b[i]) << ':' << int(b[i + 1]) << ':' << int(b[i + 2])
         << ':' << int(b[i + 3]);
  cout << endl;
}
int main(int argc, char **argv) {
  cout << "input,packed,single,multiple,chosen,errors,rules\n";
  for (int i = 1; i < argc; ++i)
    run(argv[i], read(argv[i]));
  mt19937 g(3827);
  for (int i = 0; i < 30; ++i) {
    Table t(768);
    t.overlay(16 + g() % 4);
    for (auto [m, k] : {pair{int(g() % 37 + 12), int(g() % 16)},
                        pair{int(g() % 173 + 70), int(16 + g() % 4)}}) {
      int c = g() % m;
      int slope = g() % m;
      t.overlay(k, m, slope, c);
    }
    run("control" + to_string(i), t);
  }
}
