// Can the shorter match supply only a choice of X and its offset, with
// every other position still supplied by a longer origin?
#pragma once
#include "reopen.hpp"

namespace shorter {
struct AtOne {
  Pair earlier{}, other{};
  // A shape comparison can identify a possible interval even when its
  // contents have no earlier occurrence. This candidate asserts no prior Y.
  Id width = 0, widths = 0;
  Pair shape(const Pair &shorter, Id origin) const {
    require(widths == 1, "Ambiguous interval");
    return {shorter.number,
            origin,
            shorter.x,
            origin + 1 + shorter.h,
            0,
            0,
            shorter.w,
            uint8_t(width),
            shorter.h,
            0};
  }
};
struct Carried {
  Id number;
  AtOne place, reply;
};
static_assert(sizeof(Carried) == 33 * sizeof(Id));
} // namespace shorter
