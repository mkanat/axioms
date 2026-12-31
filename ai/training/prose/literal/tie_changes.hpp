// One record per contrast and changed reply. Both origins refer to training.
#pragma once
#include "tables.hpp"

namespace literal::change {
// Contrast 0/1 is Column/Whole for One, 2/3 the same for Three.
// Article counts are capped at three. Prior is the number of votes for
// each answer at the last width where they were still equal.
struct Change {
  Id number, contrast, before, after;
  Id width, decisive, votes, prior;
  Id old_count, new_count, old_final, new_final;
  Id pages, at_pages;
};
static_assert(sizeof(Change) == 14 * sizeof(Id));
} // namespace literal::change
