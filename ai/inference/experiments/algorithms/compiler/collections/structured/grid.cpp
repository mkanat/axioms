// A simple-Collection certificate for a square followed by parallelograms.
// Run only on the bounded synthetic cases below.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using Rows = std::vector<uint16_t>;
using V = std::vector<U>;
struct Coord {
  uint16_t x, y;
  auto operator<=>(const Coord &) const = default;
};
using Points = std::vector<Coord>;
using Program = std::vector<std::array<U, 4>>;
using Batch = std::vector<std::array<U, 3>>;
static_assert(sizeof(Coord) == 4 && sizeof(Program::value_type) == 16);
using Clock = std::chrono::steady_clock;

void require(bool ok) {
  if (!ok)
    throw std::runtime_error("failed check");
}
uint64_t squared(Coord a, Coord b) {
  int64_t x = a.x - b.x, y = a.y - b.y;
  return x * x + y * y;
}
int compare(auto x, auto y) { return (x > y) - (x < y); }

// Consume only the instruction stream. Every step declares one new Entity.
Points decode(const Program &ops) {
  U n = ops.size() + 3;
  Points p(n);
  V known(n);
  auto place = [&](U i, int x, int y) {
    require(i < n && !known[i] && x >= 0 && y >= 0 && x <= 65535 && y <= 65535);
    known[i] = 1;
    p[i] = {uint16_t(x), uint16_t(y)};
  };
  const auto &corner = ops.front();
  for (U i = 0; i < 4; ++i)
    place(corner[i], i % 2, i / 2);
  for (size_t i = 1; i < ops.size(); ++i) {
    auto [a, b, c, d] = ops[i];
    require(a < n && b < n && c < n && known[a] && known[b] && known[c] &&
            a != b && a != c);
    place(d, p[b].x + p[c].x - p[a].x, p[b].y + p[c].y - p[a].y);
  }
  auto check = p;
  std::sort(check.begin(), check.end());
  require(std::adjacent_find(check.begin(), check.end()) == check.end());
  return p;
}

// Shuffled full grid, or a subset with irregular row/column gaps.
auto generate(U width, U n, bool sparse, std::mt19937 &rng) {
  V ids(n);
  std::iota(ids.begin(), ids.end(), 0);
  std::shuffle(ids.begin(), ids.end(), rng);
  Points p(n);
  U next = 0;
  auto put = [&](U x, U y) {
    U id = ids.at(next++);
    p[id] = {uint16_t(x), uint16_t(y)};
    return id;
  };
  V x(width), y(width);
  U a = put(0, 0);
  x[0] = y[0] = a;
  x[1] = put(1, 0);
  y[1] = put(0, 1);
  Program ops{{a, x[1], y[1], put(1, 1)}};
  for (U i = 2; i < width; ++i) {
    U dx = (sparse && i > 2 && (rng() & 1)) ? 2 : 1;
    U dy = (sparse && i > 2 && (rng() & 1)) ? 2 : 1;
    x[i] = put(p[x[i - 1]].x + dx, 0);
    y[i] = put(0, p[y[i - 1]].y + dy);
    ops.push_back({a, x[i - 1], x[dx], x[i]});
    ops.push_back({a, y[i - 1], y[dy], y[i]});
  }
  V cells;
  for (U j = 1; j < width; ++j)
    for (U i = 1; i < width; ++i)
      if (i != 1 || j != 1)
        cells.push_back(j * width + i);
  if (sparse)
    std::shuffle(cells.begin(), cells.end(), rng);
  for (U cell : cells) {
    if (next == n)
      break;
    U b = x[cell % width], c = y[cell / width];
    ops.push_back({a, b, c, put(p[b].x, p[c].y)});
  }
  require(next == n && ops.size() == n - 3);
  return std::pair{p, ops};
}

// Dense subject-local ranks. The diagonal contains zero, nearest neighbors
// have rank 1 and the nonempty levels are consecutive.
Rows ranks(const Points &p) {
  U n = p.size();
  require(n <= 4096);
  Rows table(size_t(n) * n);
  for (U i = 0; i < n; ++i) {
    V buckets(4 * n + 1);
    for (auto q : p)
      buckets.at(squared(p[i], q)) = 1;
    std::partial_sum(buckets.begin(), buckets.end(), buckets.begin());
    for (U j = 0; j < n; ++j)
      table[n * i + j] = buckets[squared(p[i], p[j])] - 1;
  }
  return table;
}

// Discover a rectangular grid candidate from the rank-one edges, then check
// every rank. The compiler cannot use a candidate that only fits the edges.
Points recognize(U n, const Rows &table) {
  std::vector<V> adj(n);
  V corners;
  for (U i = 0; i < n; i++) {
    for (U j = 0; j < n; j++)
      if (table[n * i + j] == 1)
        adj[i].push_back(j);
    if (adj[i].size() == 2)
      corners.push_back(i);
    else if (adj[i].size() != 3 && adj[i].size() != 4)
      return {};
  }
  if (corners.size() != 4)
    return {};
  auto bfs = [&](U start) {
    V dist(n, n), queue{start};
    dist[start] = 0;
    for (size_t i = 0; i < queue.size(); ++i)
      for (U v : adj[queue[i]])
        if (dist[v] == n) {
          dist[v] = dist[queue[i]] + 1;
          queue.push_back(v);
        }
    return dist;
  };
  auto from = bfs(corners[0]);
  if (*std::max_element(from.begin(), from.end()) == n)
    return {};
  auto near = *std::min_element(corners.begin() + 1, corners.end(),
                                [&](U a, U b) { return from[a] < from[b]; });
  auto to = bfs(near);
  U w = from[near] + 1, h = n / w;
  if (w < 3 || h < 3 || w * h != n)
    return {};
  V used(n);
  Points p;
  for (U i = 0; i < n; ++i) {
    int twice = int(from[i] + w - 1) - int(to[i]);
    if (twice < 0 || twice % 2)
      return {};
    U x = twice / 2, y = from[i] - x;
    if (x >= w || y >= h || used[w * y + x]++)
      return {};
    p.push_back({uint16_t(x), uint16_t(y)});
  }
  // Check consecutive ranks without constructing a second dense table.
  V dist(n);
  for (U i = 0; i < n; ++i) {
    std::fill(dist.begin(), dist.end(), UINT32_MAX);
    U last = 0;
    for (U j = 0; j < n; ++j) {
      U r = table[n * i + j], d = squared(p[i], p[j]);
      if (r >= n || (dist[r] != UINT32_MAX && dist[r] != d))
        return {};
      dist[r] = d;
      last = std::max(last, r);
    }
    if (dist[0] != 0)
      return {};
    for (U k = 1; k <= last; ++k)
      if (dist[k] == UINT32_MAX || dist[k] <= dist[k - 1])
        return {};
  }
  return p;
}

using Answers = std::vector<int8_t>;
template <class F> uint64_t timed(F f) {
  auto before = Clock::now();
  f();
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() -
                                                              before)
      .count();
}
void test(U width, U n, bool sparse, std::mt19937 &rng) {
  auto [points, ops] = generate(width, n, sparse, rng);
  Rows table;
  if (!sparse) {
    table = ranks(points);
    auto known = recognize(n, table);
    require(known.size() == n && ranks(known) == table);
    // Exchange two non-minimal distance levels globally. All mutual
    // nearest-neighbor sets survive. The sheet is still realizable via
    // near-equilateral global scores, but no longer describes this grid.
    Rows perturbed = table;
    for (auto &rank : perturbed)
      if (rank == 2 || rank == 3)
        rank = 5 - rank;
    require(recognize(n, perturbed).empty());
    Rows uniform(table.size(), 1);
    for (U i = 0; i < n; ++i)
      uniform[i * n + i] = 0;
    require(recognize(n, uniform).empty());
  }
  for (int block = -1; block < 32; ++block) {
    Batch queries;
    Answers expected;
    while (queries.size() < 65536) {
      U s = rng() % n, a = rng() % n, b = rng() % n;
      if (s == a || a == b || b == s)
        continue;
      queries.push_back({s, a, b});
      expected.push_back(compare(squared(points[s], points[a]),
                                 squared(points[s], points[b])));
    }
    Points decoded, found;
    auto decode_ns = timed([&] { decoded = decode(ops); });
    require(decoded == points);
    uint64_t detect_ns = 0;
    if (!sparse) {
      detect_ns = timed([&] { found = recognize(n, table); });
      require(found.size() == n);
    }
    Answers result(queries.size());
    auto query = [&](auto distance) {
      auto ns = timed([&] {
        size_t i = 0;
        for (auto [s, a, b] : queries)
          result[i++] = compare(distance(s, a), distance(s, b));
      });
      require(result == expected);
      return ns;
    };
    auto geometry = [&](U i, U j) { return squared(decoded[i], decoded[j]); };
    auto direct = [&](U i, U j) { return table[i * n + j]; };
    uint64_t rank_ns = 0;
    bool first = rng() & 1;
    if (!sparse && first)
      rank_ns = query(direct);
    auto query_ns = query(geometry);
    if (!sparse && !first)
      rank_ns = query(direct);
    if (block >= 0)
      std::cout << n << ',' << block << ',' << first << ',' << decode_ns << ','
                << detect_ns << ',' << query_ns << ',' << rank_ns << '\n';
  }
}
int main() {
  std::mt19937 rng(431993);
  std::cout << "entities,block,rank_first,decode_ns,recognize_ns,coordinates_"
               "ns,rank_ns\n";
  test(32, 1024, false, rng);
  test(64, 4096, false, rng);
  test(1448, 1048576, true, rng);
  rusage info{};
  getrusage(RUSAGE_SELF, &info);
  std::cerr << "peak KiB " << info.ru_maxrss << '\n';
}
