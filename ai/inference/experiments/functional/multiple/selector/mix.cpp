// Select between two supplied functions. Labels and original decisions are
// confined to target generation. Decoding reads only the saved description
// and the two expansions verified by the reproduction commands.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using Bytes = vector<uint8_t>;
constexpr int N = 6119, M = N * (N - 1) / 2, P = (M + 1) / 2, L = (N + 7) / 8;
void check(bool ok) {
  if (!ok)
    throw runtime_error("failed validation");
}
Bytes readfile(const string &s) {
  ifstream f(s, ios::binary);
  check(f.good());
  return Bytes(istreambuf_iterator<char>(f), {});
}
Bytes expand(const string &s) {
  auto b = readfile(s);
  check(b.size() == P + 10);
  Bytes v(M);
  for (int i = 0; i < M; ++i)
    v[i] = (b[10 + i / 2] >> (4 * (i % 2))) & 15;
  return v;
}
int idx(int a, int b) {
  if (a > b)
    swap(a, b);
  return a * (2 * N - a - 1) / 2 + b - a - 1;
}
struct Candidate {
  Bytes file, v;
  Candidate(const string &path, const string &expansion)
      : file(readfile(path)), v(expand(expansion)) {}
};
struct Test {
  Bytes hidden;
  vector<int> fixed;
  explicit Test(string path) : hidden(readfile(path)) {
    check(hidden.size() == N + 7 * 34691);
    for (int k = N; k < int(hidden.size()); k += 7) {
      fixed.push_back(idx(id(k), id(k + 2)));
      fixed.push_back(idx(id(k), id(k + 4)));
    }
    sort(fixed.begin(), fixed.end());
    fixed.erase(unique(fixed.begin(), fixed.end()), fixed.end());
    check(fixed.size() == 30206);
  }
  int id(int k) const { return hidden[k] + 256 * hidden[k + 1]; }
  Bytes generate(const Bytes &a, const Bytes &b, int per1000) const {
    mt19937 g(32451);
    Bytes t(M);
    int j = 0;
    for (int x = 0; x < N; ++x)
      for (int y = x + 1; y < N; ++y, ++j) {
        // XOR of two hidden flags. At 50% the chosen flag is independent.
        bool flag = hidden[x] != hidden[y];
        if (int(g() % 1000) < per1000)
          flag = !flag;
        t[j] = flag ? b[j] : a[j];
      }
    for (int k : fixed)
      t[k] = a[k];
    for (int k = N; k < int(hidden.size()); k += 7) {
      int first = t[idx(id(k), id(k + 2))], second = t[idx(id(k), id(k + 4))];
      check((first > second) - (first < second) == int8_t(hidden[k + 6]));
    }
    return t;
  }
};
Bytes zip(const Bytes &raw) {
  Bytes z(ZSTD_compressBound(raw.size()));
  size_t k = ZSTD_compress(z.data(), z.size(), raw.data(), raw.size(), 6);
  check(!ZSTD_isError(k));
  z.resize(k);
  return z;
}
void put(Bytes &out, const Bytes &b) {
  out.insert(out.end(), b.begin(), b.end());
}
Bytes header(int mode, const Candidate &a, const Candidate &b) {
  Bytes out = {'M', 'X', '0', '1', uint8_t(mode)};
  for (bool first : {true, false}) {
    const auto &f = first ? a.file : b.file;
    unsigned n = ((first && mode == 1) || (!first && mode == 0)) ? 0 : f.size();
    for (int j = 0; j < 4; ++j)
      out.push_back(n >> (8 * j));
    if (n)
      put(out, f);
  }
  return out;
}
// Modes 0 and 1 contain a single model, so the corrections include rank values.
Bytes single(int mode, const Candidate &a, const Candidate &b, const Bytes &t) {
  auto out = header(mode, a, b);
  auto &pred = mode ? b.v : a.v;
  Bytes e(P);
  for (int i = 0; i < M; ++i)
    e[i / 2] |= ((t[i] - pred[i]) & 15) << (4 * (i & 1));
  put(out, zip(e));
  return out;
}
// Missing edges are pairs on which either function is correct.
// Predict each flag relative to seven anchors, then update by majority.
Bytes infer(const Bytes &a, const Bytes &b, const Bytes &t) {
  vector<int8_t> matrix(size_t(N) * N, 0);
  int i = 0;
  for (int x = 0; x < N; ++x)
    for (int y = x + 1; y < N; ++y, ++i) {
      check(t[i] == a[i] || t[i] == b[i]);
      if (a[i] != b[i])
        matrix[x * N + y] = matrix[y * N + x] = t[i] == a[i] ? 1 : -1;
    }
  vector<int8_t> signs(N, 1);
  for (int x = 0; x < N; ++x) {
    int score = 0;
    for (int p = 0; p < 7; ++p) {
      int k = p * N / 7;
      score += matrix[k] * matrix[k * N + x];
    }
    signs[x] = score < 0 ? -1 : 1;
  }
  for (int step = 0; step < 10; ++step) {
    int changes = 0;
    for (int x = 0; x < N; ++x) {
      int score = 0;
      for (int y = 0; y < N; ++y)
        score += matrix[x * N + y] * signs[y];
      if (signs[x] * score < 0) {
        signs[x] = -signs[x];
        ++changes;
      }
    }
    if (!changes)
      break;
  }
  Bytes flags(L);
  for (int x = 0; x < N; ++x)
    flags[x / 8] |= (signs[x] < 0) << (x % 8);
  return flags;
}
bool flag(const Bytes &labels, int x) {
  return !labels.empty() && (labels[x / 8] >> (x % 8) & 1);
}
struct Result {
  Bytes out;
  int errors;
  int differing;
};
Result both(const Candidate &a, const Candidate &b, const Bytes &t,
            bool use_flags) {
  Bytes labels = use_flags ? infer(a.v, b.v, t) : Bytes{};
  int pos = 0, k = 0, errors = 0;
  Bytes e((M + 7) / 8);
  for (int x = 0; x < N; ++x)
    for (int y = x + 1; y < N; ++y, ++pos) {
      if (a.v[pos] == b.v[pos])
        continue;
      bool bit = (t[pos] == b.v[pos]) ^ (flag(labels, x) != flag(labels, y));
      errors += bit;
      e[k / 8] |= bit << (k % 8);
      ++k;
    }
  e.resize((k + 7) / 8);
  auto packed = zip(e);
  bool compressed = packed.size() < e.size();
  auto out = header(2 + use_flags + 2 * compressed, a, b);
  put(out, labels);
  put(out, compressed ? packed : e);
  return {out, errors, k};
}
Bytes decode(const Candidate &a, const Candidate &b, const Bytes &file) {
  int mode = file.at(4);
  size_t pos = 5;
  for (bool first : {true, false}) {
    unsigned n = 0;
    for (int j = 0; j < 4; ++j)
      n |= unsigned(file.at(pos++)) << (8 * j);
    if ((first && mode == 1) || (!first && mode == 0)) {
      check(!n);
      continue;
    }
    // Memoize the deterministic decoder result for identical base archives.
    const auto &raw = first ? a.file : b.file;
    check(n == raw.size() && pos + n <= file.size() &&
          equal(raw.begin(), raw.end(), file.begin() + pos));
    pos += n;
  }
  Bytes restored(M), labels;
  if (mode >= 2 && (mode & 1)) {
    labels.assign(file.begin() + pos, file.begin() + pos + L);
    pos += L;
  }
  Bytes e(file.begin() + pos, file.end());
  if (mode < 2 || mode >= 4) {
    Bytes raw(P);
    size_t n = ZSTD_decompress(raw.data(), raw.size(), e.data(), e.size());
    check(!ZSTD_isError(n));
    raw.resize(n);
    e.swap(raw);
  }
  if (mode < 2) {
    auto &base = mode ? b.v : a.v;
    for (int i = 0; i < M; ++i)
      restored[i] = (base[i] + (e.at(i / 2) >> (4 * (i % 2)))) & 15;
  } else {
    int k = 0, i = 0;
    for (int x = 0; x < N; ++x)
      for (int y = x + 1; y < N; ++y, ++i) {
        restored[i] = a.v[i];
        if (a.v[i] == b.v[i])
          continue;
        if (((e.at(k / 8) >> (k % 8)) & 1) ^
            (flag(labels, x) != flag(labels, y)))
          restored[i] = b.v[i];
        ++k;
      }
    check(e.size() == size_t((k + 7) / 8));
  }
  return restored;
}
int main(int argc, char **argv) {
  if (argc == 5 && string(argv[1]) == "decode") {
    string dir = argv[2];
    auto archive = readfile(argv[3]);
    check(archive.size() >= 13 &&
          string(archive.begin(), archive.begin() + 4) == "MX01" &&
          archive[4] >= 2 && archive[4] < 6);
    Candidate a(dir + "/graph", dir + "/left"),
        b(dir + "/ordinal", dir + "/right");
    auto v = decode(a, b, archive);
    Bytes ranks = {'S', 'R', '0', '1', N % 256, N / 256, 0, 0, 16, 4};
    for (int i = 0; i < M; ++i)
      if (i % 2)
        ranks.back() |= v[i] << 4;
      else
        ranks.push_back(v[i]);
    ofstream f(argv[4], ios::binary);
    f.write((char *)ranks.data(), ranks.size());
    f.close();
    check(f.good());
    return 0;
  }
  check(argc == 4);
  string dir = argv[1];
  Candidate a(argv[2], dir + "/left"), b(argv[3], dir + "/right");
  Test test(dir + "/generation");
  cout << "per1000,disagree,base_a,base_b,only_a,only_b,pair_bits_zstd,label_"
          "switch,label_bytes,exceptions,exception_bytes,best,label_errors\n";
  for (int rate : {0, 1, 10, 100, 500}) {
    auto target = test.generate(a.v, b.v, rate);
    auto left = single(0, a, b, target), right = single(1, a, b, target);
    auto plain = both(a, b, target, false), model = both(a, b, target, true);
    int errors = 0;
    for (int i = 0; i < N; ++i)
      errors += int((model.out.at(13 + a.file.size() + b.file.size() + i / 8) >>
                     (i % 8)) &
                    1) != test.hidden[i];
    auto *best = &left;
    for (auto *file : {&left, &right, &plain.out, &model.out}) {
      check(decode(a, b, *file) == target);
      if (file->size() < best->size())
        best = file;
    }
    string path = dir + "/mix" + to_string(rate);
    ofstream(path, ios::binary).write((char *)best->data(), best->size());
    check(decode(a, b, readfile(path)) == target);
    cout << rate << ',' << plain.differing << ',' << a.file.size() << ','
         << b.file.size() << ',' << left.size() << ',' << right.size() << ','
         << plain.out.size() << ',' << model.out.size() << ',' << L << ','
         << model.errors << ','
         << model.out.size() - L - 13 - a.file.size() - b.file.size() << ','
         << best->size() << ',' << min(errors, N - errors) << endl;
  }
}
