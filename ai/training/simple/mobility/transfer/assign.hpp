// Eligibility of each of four placements. The actual assignment is hidden.
#pragma once
#include "signed.hpp"

namespace movement {
enum Rule : Id {
  one,
  two,
  three,
  reversed,
  farther,
  elsewhere,
  anywhere,
  y_reversed,
  y_farther,
  y_elsewhere,
  y_anywhere,
  rotated,
  displaced,
  swapped,
  weak_first,
  weak,
  discovery_removed,
  unpaired,
  one_reversed,
  two_reversed,
  final_strict,
  initial_strict,
  one_discovery,
  one_unpaired,
  rules
};
constexpr std::array rules_text{
    "first",        "second",         "third",         "reverse",
    "farther",      "elsewhere",      "any",           "Y_reverse",
    "Y_farther",    "Y_elsewhere",    "Y_any",         "permute",
    "skip",         "swapped",        "weak_first",    "weak",
    "outside",      "unpaired",       "first_reverse", "second_reverse",
    "final_strict", "initial_strict", "first_outside", "first_unpaired"};
static_assert(rules_text.size() == rules && rules <= 32);
struct Assignment {
  std::array<Pair, 2> flags{};
  // Bits for Y0, Y1 having one or more first-round partners, and any z in X.
  Id direct = 0, overlap = 0;
  int difference(Id method) const {
    auto a = bit(method);
    return int(bool(flags[0][0] & a)) + int(bool(flags[1][1] & a)) -
           int(bool(flags[0][1] & a)) - int(bool(flags[1][0] & a));
  }
};
static_assert(sizeof(Assignment) == sizeof(Id) * 6);
inline void alternative(Id &flags, Id methods, Id target, Id first_rule) {
  if (methods & bit(opposite(target)))
    flags |= bit(first_rule);
  if (methods & bit(target + 1))
    flags |= bit(first_rule + 1);
  if (methods & required & ~bit(target))
    flags |= bit(first_rule + 2);
  if (methods & required)
    flags |= bit(first_rule + 3);
}
} // namespace movement
