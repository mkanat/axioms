// A missing paired answer falls back to the corresponding literal vote.
#pragma once
#include "vote.hpp"
#include <string_view>
namespace expand {
enum Method {
  plain,
  column,
  first,
  short_row,
  short_col,
  aligned,
  aligned_col,
  forward,
  forward_col,
  reciprocal,
  reciprocal_col,
  fixed_forward,
  fixed_reciprocal,
  late,
  confirmed,
  at_least,
  near,
  together,
  backed,
  at_least_col,
  near_col,
  methods
};
constexpr std::array<std::string_view, methods> names{"plain",
                                                      "column",
                                                      "first",
                                                      "description",
                                                      "description_col",
                                                      "aligned",
                                                      "aligned_col",
                                                      "forward",
                                                      "forward_col",
                                                      "reciprocal",
                                                      "reciprocal_col",
                                                      "fixed_forward",
                                                      "fixed_reciprocal",
                                                      "late",
                                                      "confirmed",
                                                      "at_least",
                                                      "near",
                                                      "together",
                                                      "backed",
                                                      "at_least_col",
                                                      "near_col"};

using Slate = std::array<Result, methods>;
inline Slate propose(const Texts &data, const Request &q, const Written &p,
                     const Tallies &a) {
  Slate r{};
  Result w{p.whole}, c{p.column};
  r[plain] = w;
  r[column] = c;
  auto use = [&](Result x, bool single = false) {
    return x.source.absent() ? (single ? c : w) : x;
  };
  r[first] = use(a.first);
  r[short_row] = use(a.description.whole);
  r[short_col] = use(a.description.column, true);
  r[aligned] = use(a.aligned.whole);
  r[aligned_col] = use(a.aligned.column, true);
  r[forward] = use(a.forward.whole);
  r[forward_col] = use(a.forward.column, true);
  r[reciprocal] = use(a.reciprocal.whole);
  r[reciprocal_col] = use(a.reciprocal.column, true);
  r[fixed_forward] = unchanged(data, q, r[forward]);
  r[fixed_reciprocal] = unchanged(data, q, r[reciprocal]);
  r[late] = r[aligned];
  if (r[late].source.plan.change.x)
    r[late].source.plan.mode = after;
  auto b = r[reciprocal], d = r[reciprocal_col];
  r[confirmed] = b.different ? b : r[aligned];
  Id j = b.source.suffix, k = p.whole.suffix;
  r[at_least] = j >= k ? b : w;
  r[near] = j + 1 >= k ? b : w;
  r[together] = j + a.agreement >= k ? b : w;
  r[backed] = j >= k || (j + 1 >= k && b.source.votes >= 2) ? b : w;
  r[at_least_col] = d.source.suffix >= k ? d : c;
  r[near_col] = d.source.suffix + 1 >= k ? d : c;
  return r;
}
} // namespace expand
