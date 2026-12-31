// Classify the entire author's continuation after writing. An unknown spelling
// can be available exactly when its first occurrence precedes this cut.
#pragma once
#include "chain.hpp"
#include <unordered_set>
namespace chains {
constexpr std::array flags{"alphabetic",   "punctuation",  "decimal",
                           "new_spelling", "supplied_new", "unavailable"};
struct ChangesAhead {
  Id other = missing, punctuation = missing, digits = missing,
     unknown = missing, first = missing;
  Id mask(Id end) const {
    bool fresh = unknown <= end, unavailable = first <= end;
    return (other > end) + 2 * (punctuation <= end) + 4 * (digits <= end) +
           8 * fresh + 16 * (fresh && !unavailable) + 32 * unavailable;
  }
};
struct WordStudy {
  std::unordered_set<Id> earlier;
  std::vector<ChangesAhead> next;
  std::vector<Id> letters;
  void mark(Span row, Id known, std::span<const uint8_t> classes,
            bool first_row) {
    if (first_row)
      earlier.clear();
    next.assign(row.size(), {});
    letters.assign(row.size() + 1, 0);
    for (Id i = 0; i < row.size(); ++i)
      if (row[i] >= known && earlier.insert(row[i]).second)
        next[i].first = i;
    ChangesAhead right;
    for (Id i = row.size(); i-- > 0;) {
      auto fresh = next[i].first;
      next[i] = right;
      auto w = row[i];
      if (w >= classes.size())
        throw std::runtime_error("Missing spelling");
      letters[i] = letters[i + 1] + (classes[w] == 0);
      if (classes[w] != 0)
        right.other = i;
      if (classes[w] == 1)
        right.punctuation = i;
      if (classes[w] == 2)
        right.digits = i;
      if (w >= known)
        right.unknown = i;
      if (fresh != missing)
        right.first = i;
    }
  }
};
constexpr std::array bands{0u, 50u, 80u, 90u};
struct Band {
  Id count = 0, clear = 0, absent = 0, both = 0;
  void record(bool screened, bool fresh) {
    ++count;
    clear += screened;
    absent += fresh;
    both += screened && fresh;
  }
};
struct Properties {
  std::array<Band, bands.size()> mix{};
  std::array<Id, flags.size()> all{}, absent{};
  void record(Id mask, bool new_run) {
    while (mask) {
      auto i = std::countr_zero(mask);
      ++all[i];
      absent[i] += new_run;
      mask &= mask - 1;
    }
  }
};
} // namespace chains
