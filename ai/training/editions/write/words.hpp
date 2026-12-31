#pragma once
#include "target.hpp"
#include <set>

using Frame = std::pair<Id, Id>;
using Neighbors = std::map<Frame, std::set<Id>>;
using Readings = std::map<Id, std::map<Id, int>>;

inline void positions(Neighbors &observed, Line row) {
  for (int i = 0; i + 1 < int(row.size()); ++i) {
    Frame f{i ? row[i - 1] : START, row[i + 1]};
    observed[f].insert(row[i]);
  }
}

// Exclude any pairing information. Within each edition count a spelling
// once per distinct (-1,+1) pair. A match across editions is evidence
// whether or not the two occurrences are in corresponding verses.
inline Readings unpaired(const Corpus &rows) {
  Neighbors first, second;
  for (auto &r : rows) {
    positions(first, r.a);
    positions(second, r.b);
  }
  Readings result;
  for (auto &[frame, x] : first) {
    auto p = second.find(frame);
    if (p == second.end() || x.size() > 16 || p->second.size() > 16)
      continue;
    for (auto a : x)
      for (auto b : p->second)
        ++result[a][b];
  }
  return result;
}

inline Readings paired_words(const Corpus &rows, const Partition &table) {
  Readings result;
  for (int i = 0; i < int(rows.size()); ++i) {
    auto &cuts = table.at(i);
    for (int j = 1; j < int(cuts.size()); ++j) {
      Segment z{cuts[j - 1], cuts[j]};
      if (z.width() == 1 && z.height() == 1)
        ++result[rows[i].a[z.first.x]][rows[i].b[z.first.y]];
    }
  }
  return result;
}

struct Substitutions {
  std::map<Id, Id> terms;
  explicit Substitutions(const Readings &counts) {
    for (auto &[x, others] : counts) {
      High high;
      for (auto &[y, n] : others)
        high.add(n);
      if (high.n < 2 || !high.unique)
        continue;
      for (auto &[y, n] : others)
        if (high.wins(n) && x != y)
          terms.emplace(x, y);
    }
  }
  Text apply(Line a, int x, int cap) const {
    Text result;
    while (x < int(a.size()) && int(result.size()) < cap) {
      auto p = terms.find(a[x]);
      result.push_back(p == terms.end() ? a[x] : p->second);
      ++x;
    }
    return result;
  }
};
