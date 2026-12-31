// Build the same witness and signed-column projections as uses/matrix.py.
// Work with one spelling at a time. A zero in the input ends an abstract.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <vector>

using namespace std;
using Word = uint32_t;
using Hits = vector<pair<Word, Word>>;
constexpr int radius = 16;
struct Column {
  vector<Word> slots, values;
};

struct Counts {
  vector<Word> sizes;
  vector<vector<Word>> shared;
  Counts(Hits &hits, size_t k) : sizes(k), shared(k, vector<Word>(k)) {
    sort(hits.begin(), hits.end());
    hits.erase(unique(hits.begin(), hits.end()), hits.end());
    for (size_t i = 0; i < hits.size(); i++) {
      auto [origin, x] = hits[i];
      sizes[x]++;
      for (size_t j = i + 1; j < hits.size() && hits[j].first == origin; j++)
        shared[x][hits[j].second]++;
    }
  }
};

template <class T> vector<T> load(const char *path) {
  ifstream file(path, ios::binary | ios::ate);
  if (!file)
    throw runtime_error("missing file");
  auto bytes = file.tellg();
  vector<T> result(bytes / sizeof(T));
  file.seekg(0);
  if (!file.read(reinterpret_cast<char *>(result.data()), bytes))
    throw runtime_error("short read");
  return result;
}

int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  const auto text = load<Word>(argv[1]);
  const auto mask = load<char>(argv[2]);
  vector<vector<Word>> groups;
  vector<int> query(mask.size(), -1);
  string line;
  while (getline(cin, line)) {
    auto &g = groups.emplace_back();
    istringstream stream(line);
    for (Word x; stream >> x;)
      g.push_back(x);
    if (g.empty())
      return 1;
    if (g.front())
      query.at(g.front()) = groups.size() - 1;
  }
  // A real origin ID is a token index in the training text.
  vector<vector<Word>> ids(groups.size());
  Word start = 0;
  for (Word i = 0; i < text.size(); i++) {
    Word w = text[i];
    if (!w) {
      start = i + 1;
      continue;
    }
    if (query.at(w) < 0)
      continue;
    auto &positions = ids[query[w]];
    if (positions.empty() || positions.back() < start)
      positions.push_back(i);
  }

  vector<Word> local(mask.size());
  for (size_t q = 0; q < groups.size(); q++) {
    const auto &g = groups[q];
    for (size_t i = 1; i < g.size(); i++)
      local[g[i]] = i;
    vector<Word> offsets(g.size());
    array<Column, 2 * radius> columns;
    Hits original, shuffled;
    for (Word pos : ids[q]) {
      for (int side : {-1, 1}) {
        for (int d = 1; d <= radius; d++) {
          Word w = text[pos + side * d];
          if (!w)
            break;
          if (!mask[w] || w == g.front())
            continue;
          int j = d - 1 + (side == 1 ? radius : 0);
          columns[j].slots.push_back(pos);
          if (Word i = local[w]) {
            columns[j].values.push_back(i);
            offsets[i] |= Word(1) << j;
            original.emplace_back(pos, i);
          }
        }
      }
    }
    // Permute occupied slots then distribute the requested values in
    // original row order. All other words need no materialized assignment.
    mt19937 rng(1949);
    for (auto &col : columns) {
      shuffle(col.slots.begin(), col.slots.end(), rng);
      for (size_t i = 0; i < col.values.size(); i++)
        shuffled.emplace_back(col.slots[i], col.values[i]);
    }
    Counts real(original, g.size()), null(shuffled, g.size());
    cout << q << ' ' << ids[q].size() << '\n';
    for (size_t i = 1; i < g.size(); i++) {
      local[g[i]] = 0;
      cout << g[i] << ' ' << offsets[i] << ' ' << real.sizes[i] << ' '
           << null.sizes[i] << '\n';
      for (size_t j = i + 1; j < g.size(); j++) {
        Word n = real.shared[i][j], m = null.shared[i][j];
        if (n || m)
          cout << g[i] << ' ' << g[j] << ' ' << n << ' ' << m << " 0\n";
      }
    }
    cout << "\n";
  }
}
