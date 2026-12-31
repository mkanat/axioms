#pragma once
#include "../history/selection.hpp"
#include "evidence.hpp"

namespace books {
using namespace history;

// The choice of column or whole is part of the method. Score both choices
// through every horizon to see what a choice for +1 does to later positions.
enum Method {
  One,
  OneCol,
  Three,
  ThreeCol,
  Return,
  ReturnCol,
  Earlier,
  EarlierCol,
  Prefix,
  PrefixCol,
  Joint,
  JointCol,
  Shuffle,
  ShuffleCol,
  RFirst,
  RFirstCol,
  JFirst,
  JFirstCol,
  Last1,
  Last1Col,
  Last10,
  Last10Col,
  Last100,
  Last100Col,
  Methods
};
constexpr std::array<const char *, Methods> names{
    "one",         "one_col",         "three",        "three_col",
    "return",      "return_col",      "earlier",      "earlier_col",
    "prefix",      "prefix_col",      "joint",        "joint_col",
    "shuffle",     "shuffle_col",     "return_first", "return_first_col",
    "joint_first", "joint_first_col", "last1",        "last1_col",
    "last10",      "last10_col",      "last100",      "last100_col"};
constexpr Method fallback = three_whole ? Three : One;
constexpr Method fallback_col = three_pages ? ThreeCol : OneCol;
using Answers = std::array<Tail, Methods>;
bool six(const Tail &words) { return words.back() && words.back() != missing; }
bool query(const Answers &a, Method m) {
  return six(a[m]) && a[m] != a[m == Return ? One : OneCol];
}
} // namespace books
