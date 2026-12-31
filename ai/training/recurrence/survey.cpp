// Locate every reuse at which the spelling of a nonoverlapping Collection
// continues. Its first occurrence supplies the origin.
#include "corpus.hpp"
#include <algorithm>
#include <iostream>

constexpr Id start_count = 17;
constexpr Id size_count = 7;
constexpr Id size_last = size_count - 1;
constexpr Id bands = 4;
constexpr Id gaps = 8;
struct Survey {
  Count seen = 0;
  Count repeated = 0;
  Count length[size_count] = {};
  Count separation[gaps] = {};
};

Id band(Id count) {
  if (count < 10)
    return 0;
  if (count < 1000)
    return 1;
  if (count < 100000)
    return 2;
  return 3;
}
Id range(Id d) {
  constexpr Id limits[] = {1, 2, 4, 8, 16, 32, 64};
  return std::upper_bound(limits, limits + 7, d) - limits;
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected corpus and work folders");
  Corpus c(argv[1], argv[2]);
  Survey counts[start_count][bands] = {};
  Text first(c.characters.size(), 0);
  for (Id r = 0; r < c.rows(); r++) {
    auto row = c.line(r);
    Id start = c.starts[r];
    for (Id i = 0; i < row.size(); i++) {
      Id w = row[i];
      if (!c.letters(w))
        continue;
      auto &p = first[w];
      if (p < start) {
        p = start + i;
        counts[std::min(i, start_count - 1)][band(c.count(w))].seen++;
        continue;
      }
      Id a = p - start;
      Id gap = i - a;
      Survey &z = counts[std::min(a, start_count - 1)][band(c.count(w))];
      z.repeated++;
      z.separation[range(gap)]++;
      Id k = 1;
      while (k < size_last && k < gap && i + k < row.size() &&
             row[a + k] == row[i + k])
        ++k;
      ++z.length[k];
    }
  }
  std::cout << "first band distinct_in_row reuses w1 w2 w3 w4 w5 w6plus d0 d1 "
               "d2 d4 d8 d16 d32 d64\n";
  for (Id i = 0; i < start_count; i++) {
    for (Id j = 0; j < bands; j++) {
      Survey &v = counts[i][j];
      std::cout << i << ' ' << j << ' ' << v.seen << ' ' << v.repeated;
      for (Id k = 1; k <= size_last; k++)
        std::cout << ' ' << v.length[k];
      for (Count n : v.separation)
        std::cout << ' ' << n;
      std::cout << '\n';
    }
  }
}
