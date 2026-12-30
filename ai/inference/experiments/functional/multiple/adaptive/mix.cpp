// Experimental integer mixture codec for trusted SR01 inputs. Reads original
// ranks only in the encoder. Decoders rebuild predictors from their own bytes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Bytes = vector<uint8_t>;
using Matrix = vector<Bytes>;
using U = uint32_t;
using W = uint64_t;
constexpr int K = 6; // number of predictors
constexpr int modes = K + 3;
constexpr int scale = 32768;
void check(bool ok) {
  if (!ok)
    throw runtime_error("input or decoding error");
}

struct Order {
  vector<int> id, parent, shift, quality;
  explicit Order(int n) : id(n), parent(n), shift(n), quality(n) {
    iota(id.begin(), id.end(), 0);
    for (int i = 1; i < n; ++i)
      parent[i] = i - 1;
  }
  // Prim's algorithm, as in ../../reorder, retaining only one distance
  // per unvisited vertex. Compare shifts over at most 512 columns.
  void train(const Matrix &a) {
    int n = id.size(), k = min(n, 512);
    Matrix sketch(n, Bytes(k));
    for (int i = 0; i < n; ++i)
      for (int j = 0; j < k; ++j)
        sketch[i][j] = a[i][j * n / k];
    vector<int64_t> best(n, INT64_MAX);
    vector<int> from(n);
    int root = 0;
    for (int i = 0; i < n; ++i) {
      id[i] = root;
      parent[i] = from[root];
      best[root] = -1;
      int hist[31] = {};
      for (int j = 0; j < n; ++j)
        ++hist[15 + a[root][j] - a[id[parent[i]]][j]];
      int total = 0, m = 0;
      while ((total += hist[m]) <= n / 2)
        ++m;
      shift[i] = m - 15;
      quality[i] = hist[m] * 100 >= 99 * n ? 3
                   : hist[m] * 10 >= 8 * n ? 2
                                           : hist[m] * 2 >= n;
      int next = -1;
      for (int v = 0; v < n; ++v)
        if (best[v] >= 0) {
          int delta = 0, squares = 0;
          for (int t = 0; t < k; ++t) {
            int x = sketch[root][t] - sketch[v][t];
            delta += x;
            squares += x * x;
          }
          int64_t cost = int64_t(k) * squares - int64_t(delta) * delta;
          if (cost < best[v])
            best[v] = cost, from[v] = i;
          if (next < 0 || best[v] < best[next])
            next = v;
        }
      root = next;
    }
  }
  void write(Bytes &file) const {
    for (size_t i = 0; i < id.size(); ++i) {
      for (int v : {id[i], parent[i]}) {
        file.push_back(v & 255);
        file.push_back(v >> 8);
      }
      file.push_back(4 * (shift[i] + 15) + quality[i]);
    }
  }
  void read(const Bytes &file) {
    for (size_t i = 0; i < id.size(); ++i) {
      size_t p = 11 + 5 * i;
      id[i] = file.at(p) + 256 * file.at(p + 1);
      parent[i] = file.at(p + 2) + 256 * file.at(p + 3);
      shift[i] = file.at(p + 4) / 4 - 15;
      quality[i] = file.at(p + 4) % 4;
    }
  }
};

// 15-bit range ANS, as in ../../reorder.
struct Interval {
  uint16_t lo, freq;
};
constexpr unsigned lower = 1u << 23;
struct Stream {
  Bytes file;
  vector<Interval> intervals;
  size_t pos = 0, start = 0;
  U state = lower;
  void open(int offset) {
    start = offset;
    pos = file.size();
    for (int i = 0; i < 4; ++i)
      state = (state << 8) + file.at(--pos);
  }
  int slot() const { return state & (scale - 1); }
  void pop(Interval r) {
    check(slot() >= r.lo && slot() < r.lo + r.freq);
    state = (state >> 15) * r.freq + slot() - r.lo;
    while (state < lower)
      state = (state << 8) | file.at(--pos);
  }
  void flush() {
    for (auto it = intervals.rbegin(); it != intervals.rend(); ++it) {
      U f = it->freq;
      while (state >= 65536u * f) {
        file.push_back(state & 255);
        state >>= 8;
      }
      state = ((state / f) << 15) + state % f + it->lo;
    }
    for (int i = 0; i < 4; ++i) {
      file.push_back(state & 255);
      state >>= 8;
    }
    vector<Interval>().swap(intervals);
  }
};

struct Hist {
  array<uint16_t, 16> count{};
  U total = 0;
  void add(int v) {
    ++count[v];
    if (++total >= 65500) {
      total = 0;
      for (auto &a : count)
        total += (a = (a + 1) >> 1);
    }
  }
  U cdf(U partial, int v) const {
    // pseudocount 1/8 plus one mandatory slot per symbol
    return v + (W(8 * partial + v) * (scale - 16)) / (8 * total + 16);
  }
};
struct Expert {
  Hist *h;
  int guess;
  Interval get(int rank) {
    int v = (rank - guess) & 15;
    U partial = 0;
    for (int i = 0; i < v; ++i)
      partial += h->count[i];
    U begin = h->cdf(partial, v);
    U end = h->cdf(partial + h->count[v], v + 1);
    // Convert circular error order to ascending rank order.
    int zero = (-guess) & 15;
    U base = 0;
    for (int i = 0; i < zero; ++i)
      base += h->count[i];
    U origin = h->cdf(base, zero);
    return {uint16_t((begin + scale - origin) & (scale - 1)),
            uint16_t(end - begin)};
  }
  void add(int rank) { h->add((rank - guess) & 15); }
};
struct Portfolio {
  // Unnormalized weights. Give each predictor about 1/4096 of the
  // posterior sum as a new prior. Sum stays below 65536.
  array<U, K> weight{1, 1, 1, 1, 1, 1};
  int leader() const {
    return max_element(weight.begin(), weight.end()) - weight.begin();
  }
  Interval mix(const array<Interval, K> &f) const {
    U total = 0, lo = 0, width = 0;
    for (int j = 0; j < K; ++j) {
      U w = weight[j];
      total += w;
      lo += w * f[j].lo;
      width += w * f[j].freq;
    }
    return {uint16_t(lo / total), uint16_t((lo + width) / total - lo / total)};
  }
  void update(const array<Interval, K> &f) {
    U total = 0;
    for (int j = 0; j < K; ++j)
      total += (weight[j] *= f[j].freq);
    // Renormalize by a power of two to keep the update cheap.
    int bits = 31 - __builtin_clz(total);
    U share = max(1u, total >> min(bits, 12));
    int shift = max(0, bits - 14);
    for (U &w : weight)
      w = (w + share) >> shift;
  }
};
struct Model {
  Hist global;
  array<Hist, 256> run, parents;
  array<Hist, 17> difference;
  vector<Hist> cross = vector<Hist>(1 + 16 * 7 * 5 * 16);
  vector<Hist> trend = vector<Hist>(16 * 3 * 3 * 4);
  Portfolio all;
  array<Portfolio, 32> local;
  vector<int> last;
  Matrix a;
  Model(int n) : last(n), a(n, Bytes(n)) {}
  template <bool decode>
  void process(const Order &o, const Matrix &original,
               array<Stream, modes> &streams, int one = -1) {
    int n = a.size();
    for (int i = 0; i < n; ++i)
      for (int j = i + 1; j < n; ++j) {
        int p = o.parent[i], q = o.parent[j];
        int x = i ? clamp(a[p][j] + o.shift[i], 0, 15) : 0;
        int y = q == i ? x : clamp(a[i][q] + o.shift[j], 0, 15);
        int qi = o.quality[i], qj = o.quality[j];
        if (!i)
          x = y;
        if (q == i)
          qj = qi;
        if (qi < qj || (qi == qj && x < y)) {
          swap(x, y);
          swap(qi, qj);
        }
        int guess = qi > qj ? x : (x + y + 1) / 2;
        int z = a[p][q] + o.shift[i] + o.shift[j];
        int corr = clamp(guess - z, -2, 2) + 2;
        int diff = clamp(y - x, -3, 3) + 3;
        int quality = qi * 4 + qj;
        int ctx = i && q != i
                      ? 1 + ((quality * 7 + diff) * 5 + corr) * 16 + guess
                      : 0;
        int history = (last[i] + 1) * 3 + last[j] + 1;
        int prev = j > i + 1 ? a[i][j - 1] : 0;
        int prev2 = j > i + 2 ? a[i][j - 2] : 0;
        array<Expert, K> experts{
            {{&global, 0},
             {&run[prev * 16 + prev2], 0},
             {&parents[x * 16 + y], 0},
             {&difference[qi * 4 + qj], guess},
             {&cross[ctx], guess},
             {&trend[(quality * 9 + history) * 4 + guess / 4], guess}}};
        Portfolio &region = local[quality * 2 + (x != y)];
        int lead = region.leader();
        array<Interval, K> f;
        array<Interval, modes> r;
        auto calc = [&](int v) {
          for (int m = 0; m < K; ++m)
            r[m] = f[m] = experts[m].get(v);
          r[K] = f[lead];
          r[K + 1] = region.mix(f);
          r[K + 2] = all.mix(f);
        };
        int val = 0;
        if constexpr (decode) {
          if (one >= 0) {
            // Independent single-archive decode by binary search.
            int top = 16;
            U slot = streams[one].slot();
            while (top - val > 1) {
              int middle = (val + top) / 2;
              calc(middle);
              if (r[one].lo > slot)
                top = middle;
              else
                val = middle;
            }
            calc(val);
            streams[one].pop(r[one]);
          } else {
            // Decode each stream in lockstep. They have identical histories
            // iff every stream independently chooses the same next symbol.
            U partial = 0;
            U slot = streams[0].slot();
            while (val < 15 &&
                   global.cdf(partial + global.count[val], val + 1) <= slot)
              partial += global.count[val++];
            calc(val);
            for (int m = 0; m < modes; ++m)
              streams[m].pop(r[m]);
          }
        } else {
          val = original[o.id[i]][o.id[j]];
          calc(val);
          for (int m = 0; m < modes; ++m)
            streams[m].intervals.push_back(r[m]);
        }
        all.update(f);
        region.update(f);
        for (auto &e : experts)
          e.add(val);
        a[i][j] = a[j][i] = val;
        last[i] = last[j] = (val > guess) - (val < guess);
      }
  }
};
void save(const string &path, const Bytes &file) {
  ofstream f(path, ios::binary);
  f.write(reinterpret_cast<const char *>(file.data()), file.size());
  check(f.good());
}
void unpack(const string &path, const string &out) {
  ifstream in(path, ios::binary);
  Bytes data(istreambuf_iterator<char>(in), {});
  check(data.size() >= 11 && data[9] == 4 && !data[6] && !data[7]);
  int n = data[4] + 256 * data[5];
  check(n >= 2 && n <= 6500);
  if (data.size() == 10 + (size_t(n) * (n - 1) / 2 + 1) / 2) {
    save(out, data);
    return;
  }
  int one = data[10] / 2;
  bool tree = data[10] & 1;
  check(one < modes);
  Order restored(n);
  if (tree)
    restored.read(data);
  array<Stream, modes> streams;
  Bytes packed(data.begin(), data.begin() + 10);
  auto &s = streams[one];
  s.file = move(data);
  s.open(11 + (tree ? 5 * n : 0));
  Model decoder(n);
  decoder.process<true>(restored, {}, streams, one);
  check(s.pos == s.start && s.state == lower);
  vector<int> inverse(n);
  for (int i = 0; i < n; ++i)
    inverse[restored.id[i]] = i;
  int k = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++k) {
      int value = decoder.a[inverse[i]][inverse[j]];
      if (k % 2)
        packed.back() |= value << 4;
      else
        packed.push_back(value);
    }
  save(out, packed);
}
void run(string path, bool tree, Bytes &best) {
  ifstream in(path, ios::binary);
  Bytes data(istreambuf_iterator<char>(in), {});
  check(data.size() >= 10 && string(data.begin(), data.begin() + 4) == "SR01" &&
        data[9] == 4 && !data[6] && !data[7]);
  int n = data[4] + 256 * data[5];
  size_t m = size_t(n) * (n - 1) / 2;
  check(n >= 2 && n <= 6500 && data.size() == 10 + (m + 1) / 2);
  Matrix a(n, Bytes(n));
  int k = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++k)
      a[i][j] = a[j][i] = (data[10 + k / 2] >> (4 * (k % 2))) & 15;
  Order o(n);
  if (tree)
    o.train(a);
  array<Stream, modes> streams;
  for (int i = 0; i < modes; ++i) {
    auto &s = streams[i];
    s.file.assign(data.begin(), data.begin() + 10);
    s.file.push_back(2 * i + tree);
    if (tree)
      o.write(s.file);
    s.intervals.reserve(m);
  }
  Model(n).process<false>(o, a, streams);
  cout << path << ',' << tree << ',' << data.size();
  for (auto &s : streams) {
    s.flush();
    cout << ',' << s.file.size();
  }
  Order restored(n);
  if (tree)
    restored.read(streams[0].file);
  for (auto &s : streams) {
    Bytes expected(data.begin(), data.begin() + 10);
    expected.push_back(2 * (&s - &streams[0]) + tree);
    if (tree)
      restored.write(expected);
    check(equal(expected.begin(), expected.end(), s.file.begin()));
    s.open(expected.size());
  }
  Model decoder(n);
  decoder.process<true>(restored, {}, streams);
  for (auto &s : streams)
    check(s.pos == s.start && s.state == lower);
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j)
      check(decoder.a[i][j] == a[restored.id[i]][restored.id[j]]);
  if (m % 2)
    check(!(data.back() >> 4));
  if (best.empty())
    best = move(data);
  for (auto &s : streams)
    if (s.file.size() < best.size())
      best = move(s.file);
  cout << endl;
}
int main(int argc, char **argv) {
  if (argc == 4 && string(argv[1]) == "--decode") {
    unpack(argv[2], argv[3]);
    return 0;
  }
  cout << "path,tree,packed,global,previous,parents,offset,crossing,trend,hard,"
          "local,all"
       << endl;
  bool encode = argc == 4 && string(argv[1]) == "--encode";
  for (int i = encode ? 2 : 1; i < (encode ? 3 : argc); ++i) {
    Bytes best;
    for (bool t : {true, false})
      run(argv[i], t, best);
    if (encode)
      save(argv[3], best);
  }
}
