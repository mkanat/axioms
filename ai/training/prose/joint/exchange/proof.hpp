// Every nonzero support address points to the start of an actual observation.
#pragma once
#include "transfer.hpp"

namespace placement {
struct Proof {
  Id number;
  Id six;
  Reply repeated; // position of earlier X for each required distance, else 0
  bool unseen(const Record &a) const {
    for (Id j = 0; j < horizon; ++j)
      if ((a.mask & (1u << j)) && !repeated[j])
        return true;
    return false;
  }
};
static_assert(sizeof(Proof) == 8 * sizeof(Id));
} // namespace placement
