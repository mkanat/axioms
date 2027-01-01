// Compute exact row intersections for every alphabetic training word.
// Input IDs are signed only to mark eligibility. Every Mass may be an origin.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Key = uint64_t;
struct Cell {
  Key key;
  int word;
  bool operator<(const Cell &c) const {
    return key == c.key ? word < c.word : key < c.key;
  }
  bool operator==(const Cell &) const = default;
};
struct Slice {
  int start, end;
};
struct Best {
  int id = 0, shared = 0, denom = 1;
  void add(int b, int common, int total) {
    auto diff = int64_t(common) * denom - int64_t(shared) * total;
    if (diff > 0 || (diff == 0 && b < id))
      *this = {b, common, total};
  }
};
int bin(int both, int left) {
  int r = 0;
  for (int cutoff : {5, 10, 25, 50, 100, 500})
    r += both > cutoff;
  int c = both * 100LL >= 95LL * left ? 10 : int(10LL * both / left);
  return r * 11 + c;
}
// Independent of text and scores. Only used for the within-cell representative.
Key mix(Key x) {
  x += 0x9e3779b97f4a7c15ULL;
  x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
  x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
  return x ^ (x >> 31);
}
struct Slot {
  Key order = UINT64_MAX;
  int b = 0, n = 0;
};
void compute(vector<Cell> &v, const vector<int> &counts, const string &name,
             const string &dir) {
  sort(v.begin(), v.end());
  v.erase(unique(v.begin(), v.end()), v.end());
  int limit = counts.size();
  vector<vector<Slice>> rows(limit);
  for (int i = 0, j; i < int(v.size()); i = j) {
    for (j = i + 1; j < int(v.size()) && v[j].key == v[i].key; j++) {
    }
    for (int k = i; k < j; k++)
      rows[v[k].word].push_back({i, j});
  }
  ofstream out(dir + "/" + name + ".tsv"), grid(dir + "/" + name + "-grid.tsv");
  out << "a\tb\tmethod\tleft\tright\tshared\n";
  grid << "a\tb\tcell\tleft\tright\tshared\tn\n";
  vector<int> overlap(limit), seen;
  for (int a = 1; a < limit; a++) {
    if (counts[a] == 0)
      continue;
    for (auto [lo, hi] : rows[a])
      for (int k = lo; k < hi; k++) {
        int b = v[k].word;
        if (!overlap[b]++)
          seen.push_back(b);
      }
    int left = rows[a].size();
    array<Best, 3> best{};
    array<Slot, 77> slots{};
    for (int b : seen)
      if (a != b) {
        int right = rows[b].size(), both = overlap[b];
        best[0].add(b, both, left);
        best[1].add(b, both, left + right - both);
        if (max(counts[a], counts[b]) <= 2 * min(counts[a], counts[b]))
          best[2].add(b, both, left);
        auto &s = slots[bin(both, left)];
        s.n++;
        auto order = mix((Key(a) << 32) | b);
        if (order < s.order) {
          s.order = order;
          s.b = b;
        }
      }
    for (int i = 0; i < 3; i++) {
      auto &r = best[i];
      out << a << '\t' << r.id << '\t' << i << '\t' << left << '\t'
          << rows[r.id].size() << '\t' << r.shared << '\n';
    }
    for (int i = 0; i < 77; i++) {
      auto &s = slots[i];
      if (s.n)
        grid << a << '\t' << s.b << '\t' << i << '\t' << left << '\t'
             << rows[s.b].size() << '\t' << overlap[s.b] << '\t' << s.n << '\n';
    }
    for (int b : seen)
      overlap[b] = 0;
    seen.clear();
  }
  cerr << name << " " << v.size() << " cells\n";
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  string dir = argv[1];
  ifstream input(dir + "/train.ids");
  vector<int> counts(1, 0);
  vector<Cell> full, near, joint;
  string line;
  while (getline(input, line)) {
    istringstream s(line);
    vector<int> w;
    for (int t; s >> t;)
      w.push_back(t);
    int n = w.size();
    for (int i = 0; i < n; i++) {
      int a = w[i];
      if (a <= 0)
        continue;
      if (a >= int(counts.size()))
        counts.resize(a + 1);
      counts[a]++;
      if (i && i + 1 < n)
        joint.push_back({(Key(abs(w[i - 1])) << 32) | abs(w[i + 1]), a});
      for (int j = 0; j < n; j++)
        if (i != j) {
          Cell c{(Key(abs(w[j])) << 32) | uint32_t(i - j), a};
          full.push_back(c);
          if (abs(i - j) == 1)
            near.push_back(c);
        }
    }
  }
  if (counts.size() < 2)
    return 1;
  compute(near, counts, "near", dir);
  compute(joint, counts, "joint", dir);
  compute(full, counts, "full", dir);
}
