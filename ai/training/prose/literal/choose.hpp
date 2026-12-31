// These comparisons have only the sealed claims and controls as inputs.
#pragma once
#include "ties.hpp"
#include <string_view>

namespace literal::study {
using check::Extra;
enum Rule {
  one,
  one_col,
  three,
  three_col,
  two,
  two_col,
  sites,
  sites_col,
  one_tie,
  one_first,
  three_tie,
  three_first,
  fallback,
  fallback_col,
  extra,
  extra_col,
  majority,
  majority_col,
  short_one,
  short_one_col,
  short_three,
  short_three_col,
  priority_one,
  priority_three,
  extra_priority,
  extra_short_col,
  majority_priority,
  majority_short_col,
  leader,
  leader_col,
  distinct,
  distinct_col,
  rules
};
constexpr std::array<std::string_view, rules> names{"one",
                                                    "one_col",
                                                    "three",
                                                    "three_col",
                                                    "two",
                                                    "two_col",
                                                    "sites",
                                                    "sites_col",
                                                    "one_tie",
                                                    "one_first",
                                                    "three_tie",
                                                    "three_first",
                                                    "fallback",
                                                    "fallback_col",
                                                    "extra",
                                                    "extra_col",
                                                    "majority",
                                                    "majority_col",
                                                    "short_one",
                                                    "short_one_col",
                                                    "short_three",
                                                    "short_three_col",
                                                    "priority_one",
                                                    "priority_three",
                                                    "extra_priority",
                                                    "extra_short_col",
                                                    "majority_priority",
                                                    "majority_short_col",
                                                    "leader",
                                                    "leader_col",
                                                    "distinct",
                                                    "distinct_col"};

using Choices = std::array<Id, rules>;
inline Choices select(const Reply &a, const Reply &b, const Extra &e,
                      const ties::Both &t) {
  // Extra trusts the longer suffix if it contains at least two extra
  // positions, at least two votes for the winner, or the only evidence.
  bool more = !b.width || a.width - b.width >= 2;
  bool keep = more || a.votes >= 2;
  bool keep_col = more || a.first_votes >= 2;
  // Majority defers to Three only when Extra would and there is also
  // a strict majority for Three's reply.
  bool defer = !keep && b.votes > b.sites / 2;
  bool defer_col = !keep_col && b.first_votes > b.sites / 2;
  // Priority still uses the first count when the last Mass is the only
  // matched position, so there are no shorter counts to consult.
  Id high = a.width > 1 ? t.one.whole_first : e.one.whole_first;
  Id low = b.width > 1 ? t.three.whole_first : e.three.whole_first;
  // A narrower ending must have support and there must be at most one
  // vote at the wider one. Leader requires a strict majority. Distinct
  // additionally accepts a unique winner for a one-step gap or an upper tie.
  auto cede = [&](bool column, bool unique) {
    Id bit = column ? 4 : 1;
    Id delta = a.width - b.width;
    Id u = column ? a.first_votes : a.votes;
    Id v = column ? b.first_votes : b.votes;
    if (!b.width || !delta || u > 1)
      return false;
    bool contested = a.flags & bit;
    return ((delta <= 2 || contested) && v > b.sites / 2) ||
           (unique && (delta == 1 || contested) && !(b.flags & bit));
  };
  return {a.whole,
          a.column,
          b.whole,
          b.column,
          e.two.whole,
          e.two.column,
          e.sites.whole,
          e.sites.column,
          e.one.whole_first,
          e.one.first_whole,
          e.three.whole_first,
          e.three.first_whole,
          b.width ? b.whole : a.whole,
          b.width ? b.column : a.column,
          keep ? a.whole : b.whole,
          keep_col ? a.column : b.column,
          defer ? b.whole : a.whole,
          defer_col ? b.column : a.column,
          t.one.whole,
          t.one.column,
          t.three.whole,
          t.three.column,
          high,
          low,
          keep ? high : low,
          keep_col ? t.one.column : t.three.column,
          defer ? low : high,
          defer_col ? t.three.column : t.one.column,
          cede(false, false) ? low : high,
          cede(true, false) ? t.three.column : t.one.column,
          cede(false, true) ? low : high,
          cede(true, true) ? t.three.column : t.one.column};
}
} // namespace literal::study
