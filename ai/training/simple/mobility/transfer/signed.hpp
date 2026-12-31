// Test observations at fixed signed distances from a Collection's edges.
#pragma once
#include "positions.hpp"

namespace movement {
using Pair = std::array<Id, 2>;
using Choice = std::array<Phrase, 2>;
struct Question {
  Choice y;
  Pair z;
  Id offset;
};
struct Solution {
  Pair position;
  Id exchange;
};
static_assert(sizeof(Question) == sizeof(Id) * 9 &&
              sizeof(Solution) == sizeof(Id) * 3);

// Indices 0,1,2,3 are +1,+2,+3,+4. Indices 4,5,6,7 are -1,-2,-3,-4.
constexpr Id opposite(Id offset) { return offset ^ 4; }
constexpr Id distance(Id offset) { return 1 + (offset & 3); }
constexpr Id required = 0b01110111;
constexpr Id all_offsets = 255;
constexpr Id bit(Id offset) { return 1U << offset; }
constexpr bool eligible(Id offset) { return required & bit(offset); }
constexpr int signed_distance(Id offset) {
  return offset < 4 ? int(distance(offset)) : -int(distance(offset));
}
template <typename Visitor>
void visit(const Rows &b, Id last, Id width, Id radius, Visitor f) {
  for (Id i = 0; i < radius; ++i) {
    Id next = b.text[last + i + 1];
    if (!next)
      break;
    f(i, next);
  }
  for (Id i = 0; i < radius; ++i) {
    Id prev = b.text[last - width - i];
    if (!prev)
      break;
    f(i + 4, prev);
  }
}
template <typename Visitor> void sites(const Book &b, Phrase y, Visitor f) {
  auto key = trim(y);
  auto result = b.ending(key);
  if (result.width == key.size())
    for (Id p : b.sites(result))
      f(p);
}
struct Presence {
  std::vector<uint8_t> observed;
  Words used;
  explicit Presence(Id n) : observed(n) {}
  void clear() {
    for (Id z : used)
      observed[z] = 0;
    used.clear();
  }
  void add(Id z, Id offset) {
    if (!observed.at(z))
      used.push_back(z);
    observed[z] |= bit(offset);
  }
  bool found(Id z, Id offset) const { return observed.at(z) & bit(offset); }
  void inspect(const Book &b, Phrase y, Id radius = 3) {
    sites(b, y, [&](Id p) {
      visit(b, p, trim(y).size(), radius,
            [&](Id offset, Id z) { add(z, offset); });
    });
  }
  void inspect(const Sources &data, Phrase y, Id radius = 3) {
    clear();
    inspect(data.local, y, radius);
    inspect(data.other, y, radius);
  }
};
inline bool contains(Phrase words, Id z) {
  return std::ranges::find(words, z) != words.end();
}
} // namespace movement
