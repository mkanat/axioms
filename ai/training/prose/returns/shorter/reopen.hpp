// The first occurrence can even fall in the positions ceded when we
// switch from the One ending to the shorter Three ending.
#pragma once
#include "shorter.hpp"
namespace shorter {
struct Proposal {
  Pair d;
  Evidence placement, whole;
  Id at_place, on_reply;
};
struct Reopened {
  Proposal by_place, by_reply;
  Id sites, articles, places, replies;
};
static_assert(sizeof(Reopened) == 58 * sizeof(Id));

inline bool aligned(const Pair &a, const Pair &b) {
  return a.x == b.x && a.w == b.w && a.h == b.h;
}
inline bool same(const Proposal &a, const Proposal &b) {
  return a.d.p == b.d.p;
}
} // namespace shorter
