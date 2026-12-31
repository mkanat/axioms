#pragma once
#include "../sensitivity/format.hpp"

namespace meaning {
using namespace prose;
using probe::Original;
struct Interval {
  Id number, row, start, end, trim, slots;
};
struct Slot {
  Id position, word, n;
};
constexpr Id leader = 1, selected = 2;
struct Offer {
  Id site, at, flags, mass, forward, backward, near, near_back, any, distance;
};
static_assert(sizeof(Interval) == 24 && sizeof(Slot) == 12 &&
              sizeof(Offer) == 40);
} // namespace meaning
