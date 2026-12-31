// Additional comparisons motivated by calibration. Preserve the original
// choices and record every eligible change with its own literal donor.
#pragma once
#include "choose.hpp"
#include "signed.hpp"
namespace movement {
template <size_t N> struct Extra {
  Id at, literal_site, width;
  std::array<Id, N> origin{};
};
enum Narrow : Id {
  r2_first,
  r2_second,
  r2_third,
  r2_skip,
  initial,
  initial_0,
  initial_1,
  initial_2,
  final,
  final_0,
  final_1,
  final_2,
  narrow_rules
};
constexpr std::array narrow_names{
    "r2_first",  "r2_second", "r2_third", "r2_skip", "initial", "initial_0",
    "initial_1", "initial_2", "final",    "final_0", "final_1", "final_2"};
static_assert(narrow_names.size() == narrow_rules);
constexpr std::array tie_names{"first",   "second",  "third",   "reverse",
                               "farther", "permute", "skip",    "weak_first",
                               "weak",    "swapped", "outside", "unpaired",
                               "initial", "final"};
constexpr std::array fallback_names{"order", "after_Y", "shorter"};
constexpr Id tie_rules = tie_names.size(), forms = tie_rules + 1,
             tied_rules = forms * fallback_names.size();
using StrictResult = Extra<narrow_rules>;
using TieResult = Extra<tied_rules>;
static_assert(sizeof(StrictResult) == (narrow_rules + 3) * sizeof(Id));
static_assert(sizeof(TieResult) == (tied_rules + 3) * sizeof(Id));
} // namespace movement
