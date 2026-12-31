// A paired role has a source interval X and a different target Y;
// the observed Y can be its own origin for relocating other positions.
#pragma once
#include "../rows.hpp"
namespace describe {
using namespace roles;
constexpr Id flank = 8;
constexpr Id ceiling = 32;
constexpr Id marker = 1u << 31;
constexpr Id widest = 128;
using Margin = std::array<Id, flank>;
using Answer = std::array<Id, ceiling>;
struct Around {
  Margin left{}, right{};
  Around() = default;
  Around(Cells row, Id start, Id length) {
    for (Id d = 0; d < flank; ++d) {
      if (d < start)
        left[d] = row[start - 1 - d];
      if (start + length + d < row.size())
        right[d] = row[start + length + d];
    }
  }
  Id at(int delta) const {
    if (!delta || std::abs(delta) > int(flank))
      return 0;
    return delta < 0 ? left[-1 - delta] : right[delta - 1];
  }
};
struct Example {
  Link role{};
  Id page = none, p = 0, q = 0, n = 0;
  Around sites;
  Answer words{};
  std::array<int8_t, ceiling> marks{};
};
struct Entry {
  Link role;
  Id flag, phase, n, origins, maximum, shape, pages_at_shape, x, y, joint;
};
static_assert(sizeof(Example) == 264 && sizeof(Entry) == 64);
inline bool holds(Cells s, Id p, const Phrase &w) {
  return p + width(w) <= s.size() &&
         std::equal(w.begin(), w.begin() + width(w), s.begin() + p);
}
inline Id unique(Cells s, const Phrase &w) {
  Id observed = none;
  for (Id i = 0; i < s.size(); ++i)
    if (s[i] == w[0] && holds(s, i, w)) {
      if (observed != none)
        return none;
      observed = i;
    }
  return observed;
}
inline bool absent(Cells s, const Phrase &w) {
  for (Id i : w)
    if (i && std::find(s.begin(), s.end(), i) != s.end())
      return false;
  return true;
}
inline Id length(const Answer &a) {
  return std::find(a.begin(), a.end(), 0) - a.begin();
}
inline bool prefix(const Answer &a, Cells known) {
  return known.size() <= ceiling &&
         std::equal(known.begin(), known.end(), a.begin());
}
struct Candidate {
  std::vector<Entry> choices;
  std::vector<Example> donors;
};
using Table = Dictionary<std::vector<Candidate>>;
} // namespace describe
