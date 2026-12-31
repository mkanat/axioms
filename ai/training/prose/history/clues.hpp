#pragma once
#include "history.hpp"
namespace history::clues {
constexpr Id sources = 3;
enum Source { E, P, U };
struct Record {
  Id number, earlier, later;
  // For each source use six bits per answer, earlier first. A bit records
  // whether that proposed Mass is anywhere in the visible source.
  std::array<std::uint16_t, sources> mask;
  unsigned char position, methods;
  Id seen(Id source, bool last) const {
    return (mask[source] >> (last * horizon)) & 63;
  }
  bool known(Id source, bool last) const {
    return (seen(source, last) >> position) & 1;
  }
  bool distinguishes(Id source) const {
    return known(source, false) != known(source, true);
  }
};
static_assert(sizeof(Record) == 20);
bool matched(Id x, Id y) { return std::max(x, y) <= 2 * Wide(std::min(x, y)); }
} // namespace history::clues
