#pragma once
#include "history.hpp"
namespace history {
enum SourceIndex { Earlier, Within, Joint, Permuted, Outside, SourceCount };
constexpr std::array<const char *, SourceCount> source_names{"E", "P", "J", "S",
                                                             "U"};
struct Slot {
  Id number, source, position, donor, left, right, sites, votes, occurrences;
  Id left_only, right_only;
  Tail put(Tail proposal, View text, Id at) const {
    require(position < horizon - 1 && proposal[position + 1] &&
                at < text.size() && text[at] && proposal[position] != text[at],
            "Invalid slot witness");
    proposal[position] = text[at];
    return proposal;
  }
};
static_assert(sizeof(Slot) == 11 * sizeof(Id));
} // namespace history
