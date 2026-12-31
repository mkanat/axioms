#pragma once
// Each vote is local to a single visible suffix and its earlier witnesses.
// Keep the source number rather than replicating training paragraphs.
#include "sample.hpp"
#include <numeric>

using PoolView = std::span<const Site>;
using Votes = std::vector<Id>;
constexpr Id Horizon = 6;

// Perform a plurality vote on one token or a whole Collection. Sorting by
// source number last and choosing the earliest winner breaks ties in text
// order.
template <class Order> Id plurality(Votes group, Order order) {
  std::sort(group.begin(), group.end(), [&](Id a, Id b) {
    if (order(a, b))
      return true;
    if (order(b, a))
      return false;
    return a < b;
  });
  Id count = 0, best = 0;
  for (Id i = 0, j = 0; i < group.size(); i = j) {
    j = i + 1;
    while (j < group.size() && !order(group[i], group[j]))
      j++;
    if (j - i > count || (j - i == count && group[i] < best)) {
      count = j - i;
      best = group[i];
    }
  }
  return best;
}

Id column(PoolView sites, Votes group) {
  for (Id j = 0; j < Horizon && group.size() > 1; j++) {
    auto winner = plurality(
        group, [&](Id a, Id b) { return sites[a].next[j] < sites[b].next[j]; });
    auto token = sites[winner].next[j];
    std::erase_if(group, [&](Id i) { return sites[i].next[j] != token; });
    if (!token)
      break;
  }
  return group.front();
}

struct Choice {
  Id site = 0;  // vote for the proposed ending
  Id extra = 0; // continuation length within the estimated Collection
  Id votes = 0;
  Id same = 0;  // finish after restricting to the winning group
  Id words = 0; // finish after requiring just the chosen literal words
};

enum Method {
  Lead,
  Initial,
  Caps,
  Pooled,
  Rotated,
  Multi,
  ShiftedMulti,
  Total
};
struct Answers {
  Id direct = 0, whole = 0;
  std::array<Choice, Total> alternatives{};
};
static_assert(sizeof(Answers) == (2 + 5 * Total) * sizeof(Id));
