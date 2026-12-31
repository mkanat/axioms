// Start with the first position. What occupies the second position when
// some other Z is observed at the first? Count each article once per cell.
#pragma once
#include "shorter.hpp"

namespace shorter {
enum Cell {
  opportunity, // A Z B ... C3
  ready,       // A Z B ... C3 D
  back,        // ... D Z
  left_y,      // ... D Y
  both_ways,   // A page with both a return and a fixed Y.
  left_x,      // ... D X
  nearby,      // After D agrees, Z one earlier or one later.
  elsewhere,   // After D agrees, another Z at a different offset in the six.
  tied_gap,    // Equal gap to the proposed return.
  tied_back,   // Equal gap, and Z returns.
  tied_y,      // Equal gap, and Y stays.
  cells
};

using Amounts = std::array<Id, cells>;
struct Reverse {
  Id number;
  Amounts visible, shifted;
};
static_assert(sizeof(Reverse) == (1 + 2 * cells) * sizeof(Id));
} // namespace shorter
