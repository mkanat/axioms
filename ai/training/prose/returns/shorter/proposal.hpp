#pragma once
#include "carry.hpp"

namespace shorter {
// The original guard's published choices are kept independently.
// Only additions have a record here, in request order.
enum Origin : Id { longer_choice, shorter_choice, number_origins };
struct Addition {
  Pair d;
  Reply proposal;
  Origin origin;
  Id flags;
};
struct Exposure {
  Id number;
  Id first; // 0 for absent, missing if fewer than six real positions issued.
};
static_assert(sizeof(Addition) == 15 * sizeof(Id));
} // namespace shorter
