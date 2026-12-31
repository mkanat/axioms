#pragma once
#include "../history/history.hpp"

namespace books {
constexpr std::array<prose::Id, 3> depths{1, 10, 100};

// At the maximum alignment width, the earliest and latest origins supporting
// the first column's winner determine if one or both local sources backed it.
struct Support {
  prose::Id first = 0, last = 0;
  bool operator==(const Support &) const = default;
};
struct Recent {
  std::array<prose::Literal, depths.size()> votes;
  Support backing;
};
} // namespace books
