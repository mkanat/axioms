#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Words = std::vector<Id>;
using Pair = std::array<Id, 2>;
constexpr Id radius = 6;
struct Interval {
  // The high 28 bits identify a pair starting at 1. Bit 3 indicates the
  // descending spelling order. The bottom 3 bits give endpoint distance.
  Id tag, book, position;
  Id left = 0, further_left = 0, right = 0, further_right = 0;
  Id between[radius - 1]{};
};
static_assert(sizeof(Interval) == 12 * sizeof(Id));
