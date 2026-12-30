// Rank-only experiment. All input pairs are off-diagonal, and tied ranks
// repeat.
#include <algorithm>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <immintrin.h>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
using Byte = uint8_t;
using Bytes = vector<Byte>;
using Clock = chrono::steady_clock;
constexpr int N = 6119, K = 16;
const int pairs = N * (N - 1) / 2;
constexpr int table = 17 * 17;

void require(bool ok) {
  if (!ok)
    throw runtime_error("inconsistent index");
}
template <class T> T unpack(const Byte *p) {
  T x;
  memcpy(&x, p, sizeof x);
  return x;
}
template <class T> void push(Bytes &data, T x) {
  auto pos = data.size();
  data.resize(pos + sizeof x);
  memcpy(data.data() + pos, &x, sizeof x);
}
int pair_index(int a, int b) {
  if (a > b)
    swap(a, b);
  return a * (2 * N - a - 1) / 2 + b - a - 1;
}
int nibble(const Byte *p, int i) {
  return 1 + ((p[i / 2] >> ((i % 2) * 4)) & 15);
}
void pack(Bytes &data, int i, int value) {
  if (i % 2)
    data.back() |= (value - 1) << 4;
  else
    data.push_back(value - 1);
}
Bytes load(const string &path) {
  ifstream f(path, ios::binary);
  require(bool(f));
  return Bytes(istreambuf_iterator<char>(f), {});
}
void save(const string &path, const Bytes &data) {
  ofstream out(path, ios::binary);
  out.write((const char *)data.data(), data.size());
  require(bool(out));
}

enum Mode { Raw = 0, Search, Pruned, Dense, Hybrid, Filter, TwoWay };
struct Edge {
  int hub, dist;
};
using Labels = vector<vector<Edge>>;
using Graph = vector<vector<int>>;
struct CSR {
  vector<uint32_t> off;
  Bytes data;
  void write(Bytes &out) const {
    for (auto x : off)
      push(out, x);
    out.insert(out.end(), data.begin(), data.end());
  }
};
struct Rows {
  const Byte *off;
  const Byte *data;
  uint32_t offset(int a) const { return unpack<uint32_t>(off + 4 * a); }
  static Rows parse(const Byte *&ptr) {
    Rows x{ptr, ptr + 4 * (N + 1)};
    ptr = x.data + (x.offset(N) & 0x7fffffff);
    return x;
  }
};
int bfs(const Rows &g, int a, int b, Byte *full = nullptr) {
  // Work arrays are per thread, independent of the serialized function.
  thread_local Byte d[N];
  thread_local int q[N];
  memset(d, K, N);
  d[a] = 0;
  q[0] = a;
  int count = 1;
  for (int i = 0; i < count; i++) {
    int x = q[i], step = d[x] + 1;
    if (step >= K)
      break;
    const Byte *end = g.data + g.offset(x + 1);
    for (auto p = g.data + g.offset(x); p != end; p += 2) {
      int y = unpack<uint16_t>(p);
      if (y == b)
        return step;
      if (d[y] == K) {
        d[y] = step;
        q[count++] = y;
      }
    }
  }
  if (full)
    memcpy(full, d, N);
  return K;
}
// The two BFS balls remain disjoint until an edge crosses them. Each
// expansion processes an entire layer on the side with fewer frontier nodes.
int two_way(const Rows &g, int a, int b) {
  thread_local Byte seen[N];
  thread_local int q[2][N];
  memset(seen, 0, N);
  seen[a] = 1;
  seen[b] = 2;
  q[0][0] = a;
  q[1][0] = b;
  int start[2] = {}, stop[2] = {1, 1};
  for (int step = 1; step < K; step++) {
    int side = stop[0] - start[0] > stop[1] - start[1];
    if (stop[side] == start[side])
      break;
    int end = stop[side];
    while (start[side] < end) {
      int x = q[side][start[side]++];
      auto last = g.data + g.offset(x + 1);
      for (auto p = g.data + g.offset(x); p != last; p += 2) {
        int y = unpack<uint16_t>(p);
        if (!seen[y]) {
          seen[y] = 1 + side;
          q[side][stop[side]++] = y;
        } else if (seen[y] != 1 + side)
          return step;
      }
    }
  }
  return K;
}
int query_labels(const Rows &g, int a, int b) {
  const Byte *x = g.data + g.offset(a), *y = g.data + g.offset(b);
  const Byte *xe = g.data + g.offset(a + 1), *ye = g.data + g.offset(b + 1);
  int best = K;
  while (x != xe && y != ye) {
    int u = unpack<uint16_t>(x), v = unpack<uint16_t>(y);
    if (u == v)
      best = min(best, x[2] + y[2]);
    if (u <= v)
      x += 3;
    if (v <= u)
      y += 3;
  }
  return best;
}
int bounds(const Byte *p, int k, int a, int b) {
  auto high = _mm256_setzero_si256(), low = _mm256_set1_epi8(K);
  for (int j = 0; j < k; j += 32) {
    auto x = _mm256_loadu_si256((const __m256i *)(p + a * k + j));
    auto y = _mm256_loadu_si256((const __m256i *)(p + b * k + j));
    high = _mm256_max_epu8(high, _mm256_abs_epi8(_mm256_sub_epi8(x, y)));
    low = _mm256_min_epu8(low, _mm256_add_epi8(x, y));
  }
  auto min16 = _mm_min_epu8(_mm256_castsi256_si128(low),
                            _mm256_extracti128_si256(low, 1));
  auto max16 = _mm_max_epu8(_mm256_castsi256_si128(high),
                            _mm256_extracti128_si256(high, 1));
  auto t = _mm_set1_epi8(K);
  auto reduce = [](__m128i z) {
    return _mm_extract_epi16(_mm_minpos_epu16(_mm_cvtepu8_epi16(
                                 _mm_min_epu8(z, _mm_srli_si128(z, 8)))),
                             0);
  };
  return reduce(min16) * 17 + K - reduce(_mm_sub_epi8(t, max16));
}

// The first k hub columns are a dense table of four-bit offsets. A distance
// of zero arises only for self, handled by a direct column read.
int route(const Byte *body, int k, int a, int b) {
  auto u = unpack<uint16_t>(body + 2 * a), v = unpack<uint16_t>(body + 2 * b);
  auto row = body + 2 * N;
  auto x = row + a * k / 2, y = row + b * k / 2;
  if (u < k)
    return nibble(y, u);
  if (v < k)
    return nibble(x, v);
  auto z = _mm256_set1_epi8(K - 2), mask = _mm256_set1_epi8(15);
  for (int i = 0; i < k / 2; i += 32) {
    auto p = _mm256_loadu_si256((const __m256i *)(x + i));
    auto q = _mm256_loadu_si256((const __m256i *)(y + i));
    auto lo =
        _mm256_add_epi8(_mm256_and_si256(p, mask), _mm256_and_si256(q, mask));
    auto hi = _mm256_add_epi8(_mm256_and_si256(_mm256_srli_epi16(p, 4), mask),
                              _mm256_and_si256(_mm256_srli_epi16(q, 4), mask));
    z = _mm256_min_epu8(z, _mm256_min_epu8(lo, hi));
  }
  auto r =
      _mm_min_epu8(_mm256_castsi256_si128(z), _mm256_extracti128_si256(z, 1));
  auto w = _mm_cvtepu8_epi16(_mm_min_epu8(r, _mm_srli_si128(r, 8)));
  return 2 + _mm_extract_epi16(_mm_minpos_epu16(w), 0);
}

struct Index {
  Mode mode = Raw;
  int k = 0;
  const Byte *body = nullptr;
  const Byte *mask = nullptr;
  Rows g{}, errors{};
  explicit Index(const Bytes &bytes) {
    require(bytes.size() > 10);
    const Byte *b = bytes.data();
    if (memcmp(b, "SR01", 4) == 0) {
      require(bytes.size() == 10 + (pairs + 1) / 2 &&
              unpack<uint32_t>(b + 4) == N && b[8] == K && b[9] == 4);
      body = b + 10;
      return;
    }
    require(memcmp(b, "LM01", 4) == 0 && unpack<uint32_t>(b + 4) == N);
    mode = Mode(b[8]);
    k = unpack<uint16_t>(b + 9);
    b += 11;
    if (mode == Dense) {
      body = b;
      b += N * k + table;
    } else {
      if (mode == Hybrid || mode == Filter) {
        body = b;
        b += 2 * N + N * k / 2;
      }
      if (mode == Filter) {
        mask = b;
        b += 8 * N;
      }
      g = Rows::parse(b);
    }
    errors = Rows::parse(b);
    require(b == bytes.data() + bytes.size());
  }
  int rank(int a, int b, const Byte *full = nullptr) const {
    if (a > b)
      swap(a, b);
    if (mode == Raw)
      return nibble(body, pair_index(a, b));
    uint32_t start = errors.offset(a);
    if (start >> 31)
      return nibble(errors.data + (start & 0x7fffffff), b - a - 1);
    auto p = errors.data + start;
    auto end = errors.data + (errors.offset(a + 1) & 0x7fffffff);
    while (end - p > 24) {
      auto mid = p + 3 * ((end - p) / 6);
      if (unpack<uint16_t>(mid) < b)
        p = mid + 3;
      else
        end = mid + 3;
    }
    for (; p < end; p += 3)
      if (unpack<uint16_t>(p) == b)
        return p[2];
    if (mode == Dense)
      return body[N * k + bounds(body, k, a, b)];
    if (mode == TwoWay)
      return two_way(g, a, b);
    if (mode == Filter &&
        !(unpack<uint64_t>(mask + 8 * a) & unpack<uint64_t>(mask + 8 * b)))
      return route(body, k, a, b);
    if (mode == Search)
      return full ? full[b] : bfs(g, a, b);
    if (mode == Hybrid || mode == Filter)
      return min(route(body, k, a, b), query_labels(g, a, b));
    return query_labels(g, a, b);
  }
};

struct Build {
  const Index &src;
  Graph graph;
  vector<int> order;
  Bytes hops;
  explicit Build(const Index &x) : src(x), graph(N), order(N), hops(N * N, K) {
    for (int a = 0; a < N; a++)
      for (int b = a + 1; b < N; b++)
        if (src.rank(a, b) == 1) {
          graph[a].push_back(b);
          graph[b].push_back(a);
        }
    iota(order.begin(), order.end(), 0);
    stable_sort(order.begin(), order.end(), [this](int a, int b) {
      return graph[a].size() > graph[b].size();
    });
    vector<int> q(N);
    for (int a = 0; a < N; a++) {
      auto d = hops.data() + N * a;
      d[a] = 0;
      q[0] = a;
      int count = 1;
      for (int i = 0; i < count; i++) {
        int s = q[i], step = d[s] + 1;
        if (step >= K)
          break;
        for (int y : graph[s])
          if (d[y] == K) {
            d[y] = step;
            q[count++] = y;
          }
      }
    }
  }
  CSR adjacency() {
    CSR x;
    for (auto &row : graph) {
      x.off.push_back(x.data.size());
      for (auto v : row)
        push<uint16_t>(x.data, v);
    }
    x.off.push_back(x.data.size());
    return x;
  }
  CSR pruned(int skip) {
    Labels labels(N);
    vector<int> q(N), d(N), via(N);
    for (int i = 0; i < N; i++) {
      int a = order[i];
      fill(d.begin(), d.end(), K);
      fill(via.begin(), via.end(), K);
      d[a] = 0;
      q[0] = a;
      int count = 1;
      for (auto e : labels[a])
        via[e.hub] = e.dist;
      for (int j = 0; j < count; j++) {
        int v = q[j];
        bool covered = false;
        for (auto e : labels[v])
          if (via[e.hub] + e.dist <= d[v]) {
            covered = true;
            break;
          }
        if (covered)
          continue;
        labels[v].push_back({i, d[v]});
        if (d[v] + 1 < K)
          for (int w : graph[v])
            if (d[w] == K) {
              d[w] = d[v] + 1;
              q[count++] = w;
            }
      }
    }
    CSR x;
    for (auto &row : labels) {
      x.off.push_back(x.data.size());
      for (auto e : row) {
        if (e.hub < skip)
          continue;
        push<uint16_t>(x.data, e.hub);
        x.data.push_back(e.dist);
      }
    }
    x.off.push_back(x.data.size());
    return x;
  }
  Bytes compress(Mode mode, int k) {
    Bytes out{'L', 'M', '0', '1'};
    push<uint32_t>(out, N);
    out.push_back(mode);
    push<uint16_t>(out, k);
    Bytes code;
    if (mode == Dense) {
      for (int a = 0; a < N; a++)
        for (int i = 0; i < k; i++)
          out.push_back(hops[N * a + order[i]]);
      int hist[table][K + 1] = {};
      for (int a = 0; a < N; a++)
        for (int b = a + 1; b < N; b++)
          hist[bounds(out.data() + 11, k, a, b)][src.rank(a, b)]++;
      for (auto &h : hist)
        code.push_back(max_element(h + 1, h + K + 1) - h);
      out.insert(out.end(), code.begin(), code.end());
    } else if (mode == Search || mode == TwoWay)
      adjacency().write(out);
    else {
      if (mode == Hybrid || mode == Filter) {
        vector<uint16_t> ids(N);
        for (int i = 0; i < N; i++)
          ids[order[i]] = i;
        for (auto x : ids)
          push(out, x);
        for (int a = 0; a < N; a++)
          for (int i = 0; i < k; i++)
            pack(out, i, max(1, int(hops[N * a + order[i]])));
      }
      auto rows = pruned(k);
      if (mode == Filter) {
        // The mask may give false positives but cannot miss a shared hub.
        for (int a = 0; a < N; a++) {
          uint64_t m = 0;
          for (auto j = rows.off[a]; j < rows.off[a + 1]; j += 3)
            m |= uint64_t{1} << (unpack<uint16_t>(rows.data.data() + j) % 64);
          push(out, m);
        }
      }
      rows.write(out);
    }
    int mismatches = 0, direct = 0, sparse = 0;
    CSR err;
    for (int a = 0; a < N; a++) {
      Bytes list;
      for (int b = a + 1; b < N; b++) {
        int x = src.rank(a, b);
        int y = mode == Dense ? code[bounds(out.data() + 11, k, a, b)]
                              : hops[a * N + b];
        if (x != y) {
          push<uint16_t>(list, b);
          list.push_back(x);
          mismatches++;
        }
      }
      if (int(list.size()) > (N - a) / 2) {
        direct += N - a - 1;
        err.off.push_back(err.data.size() | 0x80000000);
        for (int b = a + 1; b < N; b++)
          pack(err.data, b - a - 1, src.rank(a, b));
      } else {
        sparse += list.size() / 3;
        err.off.push_back(err.data.size());
        err.data.insert(err.data.end(), list.begin(), list.end());
      }
    }
    err.off.push_back(err.data.size());
    cerr << "mode " << mode << " k " << k << ": model " << out.size() << " bad "
         << mismatches << " direct " << direct << " sparse " << sparse << endl;
    err.write(out);
    return out;
  }
};

struct Query {
  int a, b;
};
int main(int argc, char **argv) {
  require(argc == 3);
  auto data = load(argv[1]);
  Index src(data);
  auto start = Clock::now();
  Build build(src);
  cerr << "Graph and distances, ms "
       << chrono::duration<double, milli>(Clock::now() - start).count() << endl;
  vector<string> names{"direct",   "search",   "pruned",   "dense32",
                       "dense128", "dense512", "blend64",  "blend128",
                       "blend256", "blend512", "masks256", "masks512",
                       "twoWay"};
  vector<Bytes> files;
  files.push_back(data);
  for (size_t i = 1; i < names.size(); i++) {
    auto t = Clock::now();
    auto bytes =
        build.compress(i == 1   ? Search
                       : i == 2 ? Pruned
                       : i < 6  ? Dense
                       : i < 10 ? Hybrid
                       : i < 12 ? Filter
                                : TwoWay,
                       i < 3 || i == 12 ? 0 : stoi(names[i].substr(5)));
    string path = string(argv[2]) + "-" + names[i] + ".bin";
    save(path, bytes);
    files.push_back(load(path));
    require(files.back() == bytes);
    Index read(files.back());
    cerr << "size " << bytes.size() << " ms "
         << chrono::duration<double, milli>(Clock::now() - t).count() << endl;
    Byte row[N];
    for (int a = 0; a < N; a++) {
      if (read.mode == Search)
        bfs(read.g, a, -1, row);
      for (int b = a + 1; b < N; b++)
        require(read.rank(a, b, row) == src.rank(a, b));
    }
  }
  mt19937 rng(1821);
  vector<int> order(files.size());
  iota(order.begin(), order.end(), 0);
  cout << "trial,method,bytes,queries,ns_per_rank\n";
  for (int rep = -1; rep < 32; rep++) {
    shuffle(order.begin(), order.end(), rng);
    vector<Query> queries;
    vector<int> reference;
    for (int i = 0; i < 32768; i++) {
      int a = rng() % N, b = rng() % (N - 1);
      if (b >= a)
        b++;
      queries.push_back({a, b});
      reference.push_back(src.rank(a, b));
    }
    for (int id : order) {
      Index ix(files[id]);
      int n = ix.mode == Search ? 128 : queries.size();
      vector<int> answers(n);
      auto before = Clock::now();
      for (int j = 0; j < n; j++)
        answers[j] = ix.rank(queries[j].a, queries[j].b);
      double ns =
          chrono::duration<double, nano>(Clock::now() - before).count() / n;
      require(equal(answers.begin(), answers.end(), reference.begin()));
      if (rep >= 0)
        cout << rep << "," << names[id] << "," << files[id].size() << "," << n
             << "," << ns << "\n";
    }
  }
}
