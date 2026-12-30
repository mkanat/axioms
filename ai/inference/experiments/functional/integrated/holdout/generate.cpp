// Produce 12 complete synthetic universes with two Entity numberings each.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

constexpr int n = 767;
constexpr int num_cases = 12;
using Matrix = vector<vector<uint8_t>>;
using Bytes = vector<uint8_t>;
const array<string, num_cases> names = {
    "quartic",   "nested",        "band",         "period",
    "grid",      "network",       "topics",       "votes",
    "hierarchy", "heterogeneous", "contaminated", "uniform"};
constexpr unsigned initial = 4113908;
struct Random {
  mt19937 engine;
  explicit Random(unsigned seed) : engine(seed) {}
  int operator()(int bound) {
    uint32_t stop = uint32_t(0u - unsigned(bound)) % unsigned(bound);
    for (;;) {
      uint32_t x = engine();
      if (x >= stop)
        return int(x % unsigned(bound));
    }
  }
  template <class Sequence> void permute(Sequence &p) {
    for (int i = int(p.size()) - 1; i > 0; --i)
      swap(p[i], p[(*this)(i + 1)]);
  }
};
void require(bool ok) {
  if (!ok)
    throw runtime_error("verification failed");
}
struct Features {
  int x, y, region, block;
  uint64_t topics;
  unsigned yes, known;
  int code;
};
Matrix build(int kind, unsigned seed) {
  Random r(seed);
  Matrix t(n, Bytes(n));
  vector<Features> p;
  vector<vector<int>> neighbors(n);
  auto link = [&](int a, int b) {
    neighbors[a].push_back(b);
    neighbors[b].push_back(a);
  };
  for (int i = 0; i < n; ++i) {
    int region = i / 128, block = i / 32;
    int x = region % 3 * 160 + r(120), y = region / 3 * 180 + r(130);
    uint64_t topics = 0;
    for (int k = 0; k < 15; ++k) {
      int bit = k < 8 ? region * 8 + r(8) : r(64);
      topics |= uint64_t(1) << bit;
    }
    unsigned yes = 0, known = 0;
    for (int k = 0; k < 24; ++k) {
      int bias = k % 3 == 0 ? (region < 3 ? 86 : 16)
                            : (k % 3 == 1 ? (region % 2 ? 72 : 31)
                                          : (region * 13 + k * 7) % 90 + 5);
      if (r(100) >= 7) {
        known |= 1u << k;
        if (r(100) < bias)
          yes |= 1u << k;
      }
    }
    p.push_back({x, y, region, block, topics, yes, known, r(16)});
    if (i)
      link(i, i - 1);
    if (i % 32 >= 2)
      link(i, block * 32 + r(i % 32));
    if (i % 128 >= 2 && r(4) == 0)
      link(i, region * 128 + r(i % 128));
    if (i >= 128 && r(35) == 0)
      link(i, r(i));
  }
  for (int a = 0; a < n; ++a) {
    vector<int> dist(n, -1);
    if (kind == 5) {
      vector<int> queue{a};
      dist[a] = 0;
      for (size_t front = 0; front < queue.size(); ++front) {
        int u = queue[front];
        for (int v : neighbors[u])
          if (dist[v] < 0) {
            dist[v] = dist[u] + 1;
            queue.push_back(v);
          }
      }
    }
    for (int b = a + 1; b < n; ++b) {
      auto u = p[a], v = p[b];
      int gap = b - a;
      int dx = u.x - v.x, dy = u.y - v.y;
      int grid = min(15, (abs(dx) + abs(dy)) / 33);
      int overlap = popcount(u.topics & v.topics),
          combined = popcount(u.topics | v.topics);
      int topics = 15 - (15 * overlap + combined / 2) / combined;
      unsigned common = u.known & v.known;
      int votes = min(
          15,
          (2 * popcount((u.yes ^ v.yes) & common) + 24 - popcount(common)) / 2);
      int value = -1;
      switch (kind) {
      case 0:
        value = (3LL * a * a * b * b + 5 * (a + b) + 7LL * gap * gap + 11) & 15;
        break;
      case 1:
        if (a < 289) {
          if (b < 289)
            value = (a + b) & 15;
          else if (b < 561)
            value = 12;
          else
            value = (gap + 4) & 15;
        } else if (a < 561) {
          if (b < 561)
            value = (a ^ b) & 15;
          else
            value = 9;
        } else
          value = gap & 15;
        break;
      case 2:
        if (gap <= 31)
          value = gap / 2;
        else if (gap <= 167)
          value = (a + b) & 15;
        else
          value = ((a / 17) + (b / 17)) & 15;
        break;
      case 3:
        value = (5 * a + 3 * b + 1) & 15;
        if ((a + 2 * b) % 31 == 4)
          value = (a ^ b) & 15;
        if ((3 * a + b) % 107 == 7)
          value = 15;
        if ((a + b) % 59 == 11)
          value = gap & 15;
        break;
      case 4:
        value = grid;
        break;
      case 5:
        value = min(15, dist[b] - 1);
        break;
      case 6:
        value = topics;
        break;
      case 7:
        value = votes;
        break;
      case 8:
        value = u.region != v.region ? 11 + abs(u.region - v.region) - 1
                : u.block != v.block ? 6 + abs(u.block - v.block)
                                     : int(bit_width(unsigned(a ^ b))) - 1;
        break;
      case 9:
        if (u.region != v.region)
          value = (2 * topics + votes) / 3;
        else if (u.region % 2 == 1)
          value = grid;
        else if (u.block == v.block)
          value = abs(u.code - v.code);
        else
          value = (u.code + v.code) & 15;
        break;
      case 10:
        value = (a < 427 && b >= 427) ? ((a + b) & 15) : (gap & 15);
        if (r(100) < 3)
          value = (value + 1 + r(15)) & 15;
        break;
      case 11:
        value = r(16);
        break;
      }
      require(value >= 0 && value < 16);
      t[a][b] = t[b][a] = uint8_t(value);
    }
  }
  return t;
}
void write(const filesystem::path &path, const Matrix &t,
           const vector<int> &order) {
  Bytes output{'S', 'R', '0', '1', uint8_t(n & 255), uint8_t(n >> 8),
               0,   0,   16,  4};
  int pos = 0;
  for (int a = 0; a < n; ++a)
    for (int b = a + 1; b < n; ++b, ++pos) {
      uint8_t value = t[order[a]][order[b]];
      if (pos % 2)
        output.back() |= value << 4;
      else
        output.push_back(value);
    }
  require(output.size() == 10 + (n * (n - 1) + 3) / 4 && output.back() < 16);
  ofstream f(path, ios::binary);
  f.write(reinterpret_cast<const char *>(output.data()), output.size());
  f.close();
  require(bool(f));
  ifstream in(path, ios::binary);
  Bytes data(istreambuf_iterator<char>(in), {});
  require(data == output);
  vector<int> inverse(n);
  for (int i = 0; i < n; ++i)
    inverse[order[i]] = i;
  for (int x = 0; x < n; ++x)
    for (int y = x + 1; y < n; ++y) {
      int a = min(inverse[x], inverse[y]), b = max(inverse[x], inverse[y]);
      int index = a * (2 * n - a - 1) / 2 + b - a - 1;
      require(((data.at(10 + index / 2) >> (4 * (index % 2))) & 15) == t[x][y]);
    }
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  filesystem::path target(argv[1]);
  filesystem::create_directories(target);
  array<int, num_cases * 2> jobs{};
  iota(jobs.begin(), jobs.end(), 0);
  Random(initial).permute(jobs);
  cout << "file,case,numbering,data_seed,permutation_seed,entities,pairs,"
          "bytes\n";
  for (int i = 0; i < int(jobs.size()); ++i) {
    int k = jobs[i] / 2;
    bool shuffle = jobs[i] % 2;
    unsigned seed = initial + unsigned(1603 * (k + 1));
    auto t = build(k, seed);
    vector<int> order(n);
    iota(order.begin(), order.end(), 0);
    if (shuffle)
      Random(seed + 1).permute(order);
    string file = "h" + to_string(i + 100) + ".bin";
    write(target / file, t, order);
    cout << file << ',' << names[k] << ','
         << (shuffle ? "shuffled" : "original") << ',' << seed << ','
         << (shuffle ? seed + 1 : 0) << ',' << n << ',' << n * (n - 1) / 2
         << ',' << filesystem::file_size(target / file) << '\n';
  }
}
