// One unpaired construction per eligible opening.
#pragma once
#include "refine.hpp"
namespace movement {
enum Trial : Id {
  copying,
  repeated,
  terminal,
  nearest,
  columns,
  reverse_sign,
  further,
  round1,
  round2,
  round3,
  wrong_sign,
  rotating,
  skipping,
  merged,
  trials
};
constexpr std::array trial_names{
    "literal", "repeat", "terminal", "nearest", "columns", "reverse", "farther",
    "first",   "second", "third",    "wrong",   "permute", "skip",    "merged"};
static_assert(trial_names.size() == trials);
struct Construction {
  Id at = 0, width = 0, eligible = 0, available = 0, literal_best = 0,
     joint_best = 0;
  std::array<Reply, trials> replies{};
};
static_assert(sizeof(Construction) == sizeof(Id) * (6 + trials * limit));
} // namespace movement
