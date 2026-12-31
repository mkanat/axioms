// Each variant selects one previously counted ballot, or keeps the literal
// evidence. None requires the number of unseen positions.
#pragma once
#include "match.hpp"
#include <string_view>

namespace gap {
enum Policy {
  main,
  outside,
  inside,
  last_free,
  longest_first,
  deep,
  repeated,
  firm,
  wide,
  fragile,
  confirmed,
  strict,
  repair,
  carry,
  selective,
  policies
};
constexpr std::array labels{
    "main",      "outside",  "inside", "last_free", "longest_first",
    "deep",      "repeated", "firm",   "wide",      "fragile",
    "confirmed", "strict",   "repair", "carry",     "selective"};
static_assert(labels.size() == policies);
using Options = std::array<Id, policies>;
inline Id lookup(std::string_view name) {
  for (Id i = 0; i < policies; ++i)
    if (name == labels[i])
      return i;
  throw std::invalid_argument("Unknown writing rule");
}
inline Options choose(const Answer &x, const Literal &literal, bool whole) {
  auto origin = [&](Kind k) {
    auto &d = x.choices[k];
    return whole ? d.whole : d.column;
  };
  auto &a = x.choices[joint];
  auto &b = x.choices[final];
  Id w = literal.width;
  Id n = whole ? a.votes : a.first_votes;
  Id earlier = whole ? literal.votes : literal.first_votes;
  Id bit = whole ? 1 : 4;
  bool weak = earlier <= 1 || (literal.flags & bit);
  bool tie = a.flags & bit;
  bool strong = n >= 2 && n * 2 > a.n;
  bool more = a.depth() >= w + 2;
  bool extra = a.depth() >= w + 3;
  bool keep = n >= 2 || more;
  Id top = origin(joint);
  Id for_unknown = w ? 0 : origin(final);
  Id other = b.depth() >= w + 2 && b.depth() > a.depth() ? origin(final) : 0;
  return {top,
          origin(outer),
          origin(inner),
          origin(final),
          origin(nearest),
          more ? top : 0,
          n >= 2 ? top : 0,
          keep ? top : 0,
          extra ? top : 0,
          weak ? top : 0,
          (strong || (more && weak)) ? top : 0,
          (!tie && (strong || extra || (more && weak))) ? top : 0,
          keep ? top : for_unknown,
          keep ? top : other,
          (!tie && (strong || extra || (more && weak))) ? top : for_unknown};
}
} // namespace gap
