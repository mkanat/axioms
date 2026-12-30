// Exact post-hoc search for formulas over two four-bit Entity coordinates.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Bytes = vector<uint8_t>;
constexpr int values = 256;
using Set = bitset<values>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("invalid input or round trip");
}

int eval(int code, int a, int b) {
  int x = a & 15, u = b & 15, y = a >> 4, v = b >> 4;
  int f = code & 4 ? x ^ u : (x + u) & 15;
  int g = code & 8 ? min(y, v) : abs(y - v);
  switch (code & 3) {
  case 0:
    return max(f, g);
  case 1:
    return (f + g) & 15;
  case 2:
    return f ^ g;
  default:
    return min(f, g);
  }
}
struct Table {
  int n;
  Bytes d;
  int get(int i, int j) const {
    if (i > j)
      swap(i, j);
    int pos = i * (2 * n - i - 1) / 2 + j - i - 1;
    return (d[pos / 2 + 10] >> (4 * (pos % 2))) & 15;
  }
};
Table readfile(string path) {
  ifstream f(path, ios::binary);
  check(f.good());
  Bytes data(istreambuf_iterator<char>(f), {});
  check(data.size() >= 10 && string(data.begin(), data.begin() + 4) == "SR01" &&
        data[6] == 0 && data[7] == 0 && data[8] == 16 && data[9] == 4);
  int n = data[4] + 256 * data[5];
  check(n >= 2 && n <= 8192 &&
        data.size() == 10 + size_t((n * (n - 1) / 2 + 1) / 2));
  return {n, move(data)};
}
Table generate(int n, int code, const Bytes &labels) {
  Bytes data{'S', 'R', '0', '1', uint8_t(n), uint8_t(n >> 8), 0, 0, 16, 4};
  int pos = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      int r = eval(code, labels.at(i), labels.at(j));
      if (pos++ % 2)
        data.back() |= r << 4;
      else
        data.push_back(r);
    }
  return {n, move(data)};
}
struct Undo {
  int entity;
  Set old;
};
struct Solver {
  const Table &t;
  array<array<Set, values>, 16> allow{};
  vector<Set> domain;
  Bytes answer;
  vector<int> remaining;
  vector<Undo> trail;
  long long work = 0;
  int attempts = 0;
  // Budget limits the number of candidate checks rather than the wall clock.
  static constexpr int budget = 3'000'000;
  int anchor;
  Solver(const Table &input, int code)
      : t(input), domain(input.n), answer(input.n) {
    array<int, 16> freq{};
    for (int a = 0; a < values; a++)
      for (int b = 0; b < values; b++) {
        int r = eval(code, a, b);
        allow[r][a].set(b);
        freq[r]++;
      }
    int best = values * values + 1;
    anchor = 1;
    for (int i = 0; i < t.n; i++)
      for (int j = i + 1; j < t.n; j++) {
        int count = freq[t.get(i, j)];
        if (count < best) {
          best = count;
          anchor = j;
          remaining = {i, j};
        }
      }
    for (int i = 0; i < t.n; i++) {
      domain[i].set();
      if (i != remaining[0] && i != anchor)
        remaining.push_back(i);
    }
  }
  bool solve(int depth = 0) {
    if (depth == t.n)
      return true;
    int choice = depth;
    if (depth >= 2) {
      for (int i = depth + 1; i < t.n; i++) {
        if (domain[remaining[choice]].count() == 1)
          break;
        if (domain[remaining[i]].count() < domain[remaining[choice]].count())
          choice = i;
      }
    }
    swap(remaining[choice], remaining[depth]);
    int u = remaining[depth];
    for (int label = 0; label < values; label++) {
      if (work >= budget)
        break;
      if (!domain[u].test(label))
        continue;
      if (depth == 0 && allow[t.get(u, anchor)][label].none())
        continue;
      ++attempts;
      answer[u] = label;
      size_t back = trail.size();
      bool ok = true;
      for (int j = depth + 1; j < t.n; j++) {
        int v = remaining[j];
        ++work;
        auto next = domain[v] & allow[t.get(u, v)][label];
        if (next.none()) {
          ok = false;
          break;
        }
        if (next != domain[v]) {
          trail.push_back({v, domain[v]});
          domain[v] = next;
        }
      }
      if (ok && solve(depth + 1))
        return true;
      while (trail.size() > back) {
        auto &row = trail.back();
        domain[row.entity] = row.old;
        trail.pop_back();
      }
    }
    swap(remaining[choice], remaining[depth]);
    return false;
  }
};

Table decode(const Bytes &a) {
  check(a.size() >= 7);
  if (a[0] == 'S')
    return {a[4] + 256 * a[5], a};
  check(string(a.begin(), a.begin() + 4) == "OF01" && a[6] < 16);
  int n = a[4] + 256 * a[5];
  check(a.size() >= size_t(n + 7) && (a.size() - n - 7) % 3 == 0);
  Table t = generate(n, a[6], Bytes(a.begin() + 7, a.begin() + 7 + n));
  for (size_t i = n + 7; i < a.size(); i += 3) {
    int word = a[i] + 256 * a[i + 1] + 65536 * a[i + 2];
    int pos = word >> 4, shift = (pos % 2) * 4;
    auto &v = t.d.at(10 + pos / 2);
    v = (v & ~(15 << shift)) | ((word & 15) << shift);
  }
  return t;
}
void run(const string &name, const Table &t) {
  Bytes archive = t.d;
  int chosen = -1, capped = 0, attempts = 0;
  long long work = 0;
  for (int code = 0; code < 16; code++) {
    Solver s(t, code);
    bool ok = s.solve();
    attempts += s.attempts;
    work += s.work;
    if (ok) {
      chosen = code;
      archive = {'O',          'F', '0', '1', uint8_t(t.n), uint8_t(t.n >> 8),
                 uint8_t(code)};
      archive.insert(archive.end(), s.answer.begin(), s.answer.end());
      break;
    }
    if (s.work >= Solver::budget)
      ++capped;
  }
  auto got = decode(archive);
  check(got.n == t.n && got.d == t.d);
  cout << name << ',' << t.n << ',' << chosen << ',' << capped << ','
       << attempts << ',' << work << ',' << t.d.size() << ',' << archive.size()
       << endl;
}

// A separate noisy-data test fixes the formula (code 3). It never supplies
// the original labels or the locations of the changes to the search.
Bytes repair(const Table &t, int &tried) {
  constexpr int k = 24;
  mt19937 rng(7303);
  vector<int> idx(t.n);
  for (int i = 0; i < t.n; ++i)
    idx[i] = i;
  Bytes archive = t.d;
  int fits = 0;
  for (tried = 0; tried < 128 && fits < 8; ++tried) {
    for (int i = 0; i < k; i++)
      swap(idx[i], idx[i + rng() % (t.n - i)]);
    Table sub{k, Bytes(10 + (k * (k - 1) / 2 + 1) / 2)};
    int num = 0;
    for (int i = 0; i < k; i++)
      for (int j = i + 1; j < k; j++) {
        sub.d[10 + num / 2] |= t.get(idx[i], idx[j]) << (4 * (num % 2));
        ++num;
      }
    Solver solver(sub, 3);
    if (!solver.solve())
      continue;
    ++fits;
    Bytes labels(t.n);
    for (int i = 0; i < k; i++)
      labels[idx[i]] = solver.answer[i];
    // Fit all remaining labels using the anchors. Then reconsider every
    // label against the whole table, retaining the old label on ties.
    for (int round = 0; round < 4; round++) {
      bool changed = false;
      for (int i = round ? 0 : k; i < t.n; i++) {
        int a = idx[i], best = t.n + 1, current = labels[a];
        for (int d = 0; d < 256; d++) {
          int u = (current + d) & 255, loss = 0;
          for (int j = 0; j < (round ? t.n : k) && loss < best; j++) {
            if (i == j)
              continue;
            int b = idx[j];
            loss += eval(3, u, labels[b]) != t.get(a, b);
          }
          if (loss < best) {
            best = loss;
            labels[a] = u;
          }
        }
        changed |= labels[a] != current;
      }
      if (!changed && round)
        break;
    }
    Bytes out = {'O', 'F', '0', '1', uint8_t(t.n), uint8_t(t.n >> 8), 3};
    out.insert(out.end(), labels.begin(), labels.end());
    int pos = 0;

    for (int a = 0; a < t.n; a++)
      for (int b = a + 1; b < t.n; b++, pos++) {
        int v = t.get(a, b);
        if (eval(3, labels[a], labels[b]) == v)
          continue;

        int word = 16 * pos + v;
        check(word < (1 << 24));
        for (int j = 0; j < 3; j++)
          out.push_back(word >> (8 * j));
      }
    if (out.size() < archive.size())
      archive = move(out);
  }
  check(decode(archive).d == t.d);
  return archive;
}
void measure(const Table &t, const Table &original, int rep, int edits) {
  int tried = 0;
  auto archive = repair(t, tried);
  int errors = -1, restored = 0;
  if (archive[0] == 'O') {
    errors = (archive.size() - 7 - t.n) / 3;
    archive.resize(7 + t.n);
    restored = decode(archive).d == original.d;
  }
  cout << rep << ',' << edits << ',' << tried << ',' << errors << ','
       << (errors < 0 ? t.d.size() : archive.size() + 3 * errors) << ','
       << restored << endl;
}
int main(int argc, char **argv) {
  if (argc == 2 && string(argv[1]) == "--noise") {
    cout << "rep,edits,attempts,errors,bytes,clean_restored\n";
    for (int rep = 0; rep < 20; rep++) {
      mt19937 rng(21007 + rep);
      Bytes labels(768);
      for (auto &x : labels)
        x = rng() & 255;
      auto t = generate(768, 3, labels);
      auto changed = t;
      changed.d[10] ^= 1;
      measure(changed, t, rep, 1);
      for (int permille : {1, 10, 100}) {
        auto noisy = t;
        int edits = 0;
        for (int i = 0; i < 768 * 767 / 2; ++i) {
          if (int(rng() % 1000) < permille) {
            ++edits;
            noisy.d[10 + i / 2] ^= (1 + rng() % 15) << (4 * (i % 2));
          }
        }
        measure(noisy, t, rep, edits);
      }
    }
    return 0;
  }

  cout << "file,n,chosen,unfinished,attempts,checks,packed,bytes\n";
  for (int i = 1; i < argc; i++)
    run(argv[i], readfile(argv[i]));
  for (int rep = 0; rep < 20; rep++) {
    mt19937 rng(21007 + rep);
    Bytes labels(768);
    for (auto &v : labels)
      v = rng() & 255;
    auto t = generate(768, 3, labels);
    run("fresh-" + to_string(rep), t);
    if (rep == 0) {
      t.d[10] ^= 1;
      run("one-change", t);
    }
  }
}
