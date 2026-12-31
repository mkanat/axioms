// Policies for combining placements. Only the prefix writer's decisions
// and the existing literal ballot can be seen here.
#pragma once
#include "joint.hpp"
#include <string_view>

namespace joint_writer {
enum Policy {
  primary,
  reflect,
  repeated,
  majority,
  tied,
  backed,
  longer,
  match_more,
  anywhere,
  extension,
  agree,
  add,
  controls
};
constexpr std::array policies{"primary",  "reflect",   "repeated", "majority",
                              "tied",     "backed",    "longer",   "match_more",
                              "anywhere", "extension", "agree",    "add"};
static_assert(policies.size() == controls);
using Actions = std::array<Id, controls>;

inline bool main_rule(Winner w, Id width) {
  return w.rank / reach + 1 >= width + 2 && w.rank % reach;
}

inline Actions apply(const Row &r, const Literal &a) {
  auto w = r.options[priority], reverse = r.options[reversed];
  auto close = r.options[continuous], widest = r.options[present];
  Id k = w.rank / reach + 1, f = w.rank % reach;
  Id q = close.rank % reach + 1, p = widest.rank + 1;
  bool support = w.votes >= 2;
  bool strong = support && w.votes * 2 > w.total;
  bool competing = a.first_votes == 1 || (a.flags & 4);
  bool longer = k >= a.width + 2;
  Id g = k > a.width;
  bool use = g && f && (longer || support);
  return {main_rule(w, a.width) ? w.site : 0,
          main_rule(reverse, a.width) ? reverse.site : 0,
          f && g && support ? w.site : 0,
          f && g && strong ? w.site : 0,
          f && (a.flags & 4) ? w.site : 0,
          use ? w.site : 0,
          f && longer && competing ? w.site : 0,
          p >= a.width + 2 ? widest.site : 0,
          longer ? w.site : 0,
          q >= a.width + 2 ? close.site : 0,
          f && g && (strong || (longer && competing)) ? w.site : 0,
          f && g && (competing || support || longer) ? w.site : 0};
}

inline Id policy_index(std::string_view name) {
  for (Id i = 0; i < controls; ++i)
    if (policies[i] == name)
      return i;
  throw std::invalid_argument("Unknown policy");
}
} // namespace joint_writer
