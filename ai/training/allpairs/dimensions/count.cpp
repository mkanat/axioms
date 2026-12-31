// Keep every distance on the same target occurrence.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using namespace std;

template <size_t N> struct Observation {
  array<int, N> coordinates;
  int target, article;
};

struct Support {
  int first = -1, total = 0;
  bool repeated = false;

  void add(int article) {
    if (!total++)
      first = article;
    repeated |= article != first;
  }
};

template <size_t N>
void census(string name, vector<Observation<N>> &rows, size_t vocabulary,
            size_t initial) {
  sort(rows.begin(), rows.end(),
       [](auto &a, auto &b) { return a.coordinates < b.coordinates; });
  vector<Support> by_target(vocabulary);
  vector<int> targets;
  for (size_t width = initial; width <= N; ++width) {
    size_t placements = 0, links = 0, shared = 0, same = 0;
    size_t unique_keys = 0, unique_uses = 0;
    for (size_t i = 0; i < rows.size();) {
      const auto &key = rows[i].coordinates;
      ++placements;
      Support all;
      do {
        auto &r = rows[i++];
        all.add(r.article);
        auto &s = by_target[r.target];
        if (!s.total)
          targets.push_back(r.target);
        s.add(r.article);
      } while (i < rows.size() && equal(key.begin(), key.begin() + width,
                                        rows[i].coordinates.begin()));
      if (all.repeated)
        shared += all.total;
      links += targets.size();
      if (all.repeated && targets.size() == 1) {
        ++unique_keys;
        unique_uses += all.total;
      }
      for (int t : targets) {
        if (by_target[t].repeated)
          same += by_target[t].total;
        by_target[t] = {};
      }
      targets.clear();
    }
    cout << name << ' ' << width << ' ' << rows.size() << ' ' << placements
         << ' ' << links << ' ' << shared << ' ' << same << ' ' << unique_keys
         << ' ' << unique_uses << '\n';
  }
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw invalid_argument("expected text and article ID files");
  ifstream input(argv[1]), ids(argv[2]);
  if (!input || !ids)
    throw runtime_error("missing input");
  unordered_map<string, int> words, articles;
  vector<Observation<3>> general;
  general.reserve(100000000);
  vector<Observation<5>> repeated, triple;
  map<vector<int>, int> patterns;
  string line, label, word;
  size_t tokens = 0, runs = 0;
  // First few examples at fixed multiplicity certify affine rank.
  int examples = 0;
  while (getline(input, line)) {
    if (!getline(ids, label))
      throw runtime_error("missing article ID");
    int doc = articles.try_emplace(label, articles.size()).first->second;
    istringstream stream(line);
    vector<int> row, anchors;
    while (stream >> word) {
      ++tokens;
      if (word != ".") {
        if (word == "the")
          anchors.push_back(row.size());
        row.push_back(words.try_emplace(word, words.size()).first->second);
        continue;
      }
      ++runs;
      int n = row.size();
      for (int x = 3; x < n; ++x)
        general.push_back({{row[x - 3], x - n, x + 1}, row[x], doc});
      if (anchors.size() >= 2) {
        for (int d : {3, -3}) {
          int x = anchors.front() + d;
          if (x < 0 || x >= n || row[x] == row[anchors.front()])
            continue;
          vector<int> offsets;
          for (int a : anchors)
            offsets.push_back(x - a);
          int pattern =
              patterns.try_emplace(offsets, patterns.size()).first->second;
          repeated.push_back(
              {{d, x - n, x + 1, offsets.back(), pattern}, row[x], doc});
          if (anchors.size() == 3) {
            triple.push_back(repeated.back());
            if (examples++ < 10)
              cout << "point " << d << ' ' << x - n << ' ' << x + 1 << ' '
                   << offsets.back() << ' ' << offsets[1] << '\n';
          }
        }
      }
      row.clear();
      anchors.clear();
    }
  }
  if (getline(ids, label) || input.bad())
    throw runtime_error("inconsistent input");
  cout << "source " << tokens << ' ' << articles.size() << ' ' << runs << '\n';
  cout << "cohort width occurrences placements links shared same unique_keys "
          "unique_uses\n";
  census("general", general, words.size(), 1);
  census("repeated", repeated, words.size(), 0);
  census("triple", triple, words.size(), 0);
}
