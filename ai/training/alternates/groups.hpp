#pragma once
#include "views.hpp"

// x and y are two distinct alphabetic neighbours of one aligned spelling.
// Keep their exact positions separately from their identities. A change from
// one to three words at the origin does not move its two neighbours.
struct Pair {
  Id x, y;
  auto operator<=>(const Pair &) const = default;
};
struct Member {
  Id unit, mask;
};
struct Header {
  Pair words;
  Id n;
};

template <class F>
void paired(Form unit, const std::vector<uint8_t> &flags, Words d, F visit) {
  for (Id &w : d)
    if (!flags[w] || std::find(unit.begin(), unit.end(), w) != unit.end())
      w = 0;
  for (Id i = 0; i < 4; i++)
    if (d[i])
      for (Id j = 0; j < 4; j++)
        if (d[j] > d[i])
          visit(Pair{d[i], d[j]}, 1u << (i * 4 + j));
}

inline bool disjoint(Examples a, Examples b) {
  for (size_t i = 0, j = 0; i < a.size() && j < b.size();) {
    if (a[i].page == b[j].page)
      return false;
    if (a[i].page < b[j].page)
      i++;
    else
      j++;
  }
  return true;
}
