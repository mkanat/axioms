// Selected on development. See the study protocol for every alternative.
#pragma once
#include "choices.hpp"
namespace history {
constexpr Rule chosen = AtLeast, collection = Near;
constexpr bool three_pages = false, three_whole = false;
bool applies(const Reply &local, const Reply &t, bool whole = false) {
  return use(whole ? collection : chosen, local.width, t.width, local);
}
} // namespace history
