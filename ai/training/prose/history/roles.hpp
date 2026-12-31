// Measurements for choosing the movable position before the replacement.
#pragma once
#include "slot.hpp"
namespace history::roles {
enum Rule {
  Article,
  Prior,
  Same,
  Shuffled,
  Other,
  Repeated,
  Left,
  Reaches,
  Past,
  Future,
  Adjacent,
  Rotate,
  Elected,
  Rules
};
constexpr std::array<const char *, Rules> names{
    "J.mark",        "E.mark",   "P.mark",    "S.mark", "U.mark",
    "J.early-count", "J.left",   "J.reaches", "J.past", "J.future",
    "J.adjacent",    "J.rotate", "J.elected"};
struct Placement {
  Id number, rule, position, donor, left, right, displaced;
};
static_assert(sizeof(Placement) == 28);
} // namespace history::roles
