// Optional fast path for global_pairs.distances. Each input line lists the
// vocabulary IDs to compare for one spelling. Zero ends an abstract.
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using namespace std;
constexpr unsigned width = 32;
struct Pair {
  unsigned x, y;
  uint64_t n = 0;
  uint64_t positions = 0;
};

int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  ifstream file(argv[1], ios::binary);
  if (!file)
    return 1;
  vector<unsigned> code(1), mass(1);
  vector<vector<unsigned>> groups;
  string line;
  while (getline(cin, line)) {
    istringstream stream(line);
    auto &group = groups.emplace_back();
    for (unsigned x; stream >> x;) {
      if (!x)
        return 1;
      if (x >= code.size())
        code.resize(x + 1);
      if (!code[x]) {
        code[x] = mass.size();
        mass.push_back(x);
      }
      group.push_back(code[x]);
    }
  }
  auto stride = mass.size();
  vector<unsigned> lookup(stride * stride);
  vector<Pair> pairs(1);
  for (auto &group : groups) {
    for (unsigned x : group)
      for (unsigned y : group) {
        if (x >= y || lookup[x * stride + y])
          continue;
        lookup[x * stride + y] = lookup[y * stride + x] = pairs.size();
        pairs.push_back({x, y});
      }
  }
  vector<uint32_t> data(1 << 20);
  array<pair<unsigned, unsigned>, width> active{};
  unsigned pos = 0, n = 0;
  while (file.read(reinterpret_cast<char *>(data.data()), data.size() * 4) ||
         file.gcount()) {
    for (auto it = data.begin(); it != data.begin() + file.gcount() / 4; ++it) {
      ++pos;
      if (*it == 0)
        n = 0;
      if (*it >= code.size() || !code[*it])
        continue;
      unsigned y = code[*it];
      auto *row = &lookup[y * stride];
      unsigned keep = 0;
      for (unsigned j = 0; j < n; ++j) {
        auto [i, x] = active[j];
        unsigned d = pos - i;
        if (d > width)
          continue;
        if (d < width)
          active[keep++] = active[j];
        if (!row[x])
          continue;
        auto &p = pairs[row[x]];
        p.n++;
        p.positions |= uint64_t(1) << (d - 1 + (y == p.x ? 0 : width));
      }
      active[keep++] = {pos, y};
      n = keep;
    }
  }
  if (!file.eof())
    return 1;
  for (const auto &p : pairs) {
    if (p.n)
      cout << mass[p.x] << ' ' << mass[p.y] << ' ' << p.n << ' ' << p.positions
           << '\n';
  }
}
