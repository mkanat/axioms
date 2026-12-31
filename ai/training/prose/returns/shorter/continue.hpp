#pragma once
#include "proposal.hpp"
namespace shorter {
constexpr Id length = 24;
using Continuation = std::array<Id, length>;
struct Trace {
  Id number, common, repeated, more;
  Mark first, second;
  Continuation copy, substitute;
};
static_assert(sizeof(Trace) == 60 * sizeof(Id));
} // namespace shorter
