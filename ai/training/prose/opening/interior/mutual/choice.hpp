// Align the candidate replies themselves, without further corpus access.
#pragma once
#include "offer.hpp"

namespace mutual {
inline Id prefix(const Reply &a, const Reply &b) {
  Id k = 0;
  while (k < horizon && a[k] == b[k])
    ++k;
  return k;
}

inline Reply reverse(Reply r) {
  std::reverse(r.begin(), std::find(r.begin(), r.end(), 0u));
  return r;
}

struct Bag {
  Reply words;
  Id n = 0;
  explicit Bag(Reply r) : words(r) {
    // Count End once, regardless of how many padding zeros follow it.
    for (Id word : r) {
      ++n;
      if (!word)
        break;
    }
    for (Id i = 1; i < n; ++i)
      for (Id j = i; j && words[j - 1] > words[j]; --j)
        std::swap(words[j - 1], words[j]);
  }
  Id overlap(const Bag &b) const {
    Id i = 0, j = 0, count = 0;
    while (i < n && j < b.n) {
      if (words[i] < b.words[j])
        ++i;
      else if (words[i] > b.words[j])
        ++j;
      else {
        ++i;
        ++j;
        ++count;
      }
    }
    return count == n && count == b.n ? horizon : count;
  }
};

struct Match {
  Id score = 0, literal = missing, earlier = missing, selected = missing,
     first = missing;
  void add(const Collection &c, Id v, Id address, Id a, Id g) {
    if (!v || v < score)
      return;
    if (v > score) {
      score = v;
      literal = earlier = selected = first = missing;
    }
    if (address < first) {
      first = address;
      literal = a;
    }
    earlier = std::min(earlier, g);
    if (selected == missing || c.g[g].support.better(c.g[selected].support))
      selected = g;
  }
};

constexpr Id methods = 21;
struct Decision {
  Header h;
  Id any, external, mass, reversed;
  std::array<Id, methods> labels;
};
static_assert(sizeof(Decision) == 4 * (12 + methods));

inline Decision choose(const Collection &c) {
  Id tie = 0, outside = missing, d = 0;
  std::vector<Bag> bags;
  for (Id j = 0; j < c.g.size(); ++j) {
    if (c.g[j].support.better(c.g[tie].support))
      tie = j;
    bags.emplace_back(c.g[j].words);
  }
  Match any, foreign, masses, backwards;
  for (Id i = 0; i < c.a.size(); ++i) {
    auto &a = c.a[i];
    bool available = a.outside != missing;
    if (available) {
      ++d;
      if (outside == missing || a.outside < c.a[outside].outside)
        outside = i;
    }
    auto reflected = reverse(a.words);
    Bag bag(a.words);
    for (Id j = 0; j < c.g.size(); ++j) {
      auto &g = c.g[j];
      Id same = prefix(a.words, g.words);
      any.add(c, same, a.first, i, j);
      if (available) {
        foreign.add(c, same, a.outside, i, j);
        masses.add(c, bag.overlap(bags[j]), a.outside, i, j);
        backwards.add(c, prefix(reflected, g.words), a.outside, i, j);
      }
    }
  }
  require(d == c.h.d && foreign.score <= any.score, "Wrong external set");
  Id first = c.h.a;
  // Label G after all literal choices. Ineligible secondary comparisons
  // preserve the original decision on the corresponding side.
  auto via_g = [&](const Match &m, Id need) {
    return first + (m.score >= need ? m.selected : tie);
  };
  auto via_a = [&](const Match &m, Id need) {
    return m.score >= need ? m.literal : 0u;
  };
  auto edge = [&](const Match &m, Id need) {
    return first + (m.score >= need ? m.earlier : 0u);
  };
  return {c.h,
          any.score,
          foreign.score,
          masses.score,
          backwards.score,
          {0,
           first,
           first + tie,
           outside == missing ? 0 : outside,
           via_g(foreign, 6),
           via_a(foreign, 6),
           via_g(any, 6),
           via_a(any, 6),
           edge(foreign, 6),
           via_g(foreign, 1),
           via_a(foreign, 1),
           edge(foreign, 1),
           via_g(masses, 1),
           via_a(masses, 1),
           edge(masses, 1),
           via_g(backwards, 1),
           via_a(backwards, 1),
           edge(backwards, 1),
           via_g(any, 1),
           via_a(any, 1),
           edge(any, 1)}};
}

inline const Reply &reply(const Collection &c, Id label) {
  return label < c.h.a ? c.a.at(label).words : c.g.at(label - c.h.a).words;
}
} // namespace mutual
