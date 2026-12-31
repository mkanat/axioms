#pragma once
#include "history.hpp"
namespace history::ties {
enum Method {
  Article,
  Allow,
  Initial,
  Later,
  Prior,
  Within,
  Shuffle,
  Other,
  Left,
  Right,
  Frame,
  Loose,
  Mass,
  Frequency,
  Clue,
  Extra,
  PriorFrame,
  WithinFrame,
  ShuffleFrame,
  OtherFrame,
  PriorCount,
  WithinCount,
  OtherCount,
  TrainCount,
  TrainAny,
  Backup,
  JointCount,
  PriorBoth,
  WithinBoth,
  ShuffleBoth,
  OtherBoth,
  Any,
  AllLocal,
  Global,
  Full,
  PriorFull,
  WithinFull,
  ShuffleFull,
  OtherFull,
  Methods
};
constexpr std::array<const char *, Methods> labels{
    "J.ballot", "J.allow",    "J.first", "J.later",  "E.ballot", "P.ballot",
    "S.ballot", "U.ballot",   "J.left",  "J.right",  "J.frame",  "J.loose",
    "J.mass",   "J.count",    "E.clue",  "J.extra",  "E.frame",  "P.frame",
    "S.frame",  "U.frame",    "E.count", "P.count",  "U.count",  "T.count",
    "T.any",    "J.fallback", "J.both",  "E.both",   "P.both",   "S.both",
    "U.both",   "J.any",      "J.all",   "J.global", "J.full",   "E.full",
    "P.full",   "S.full",     "U.full"};
static_assert(Methods < 64);
constexpr Wide all = (Wide{1} << Methods) - 1;
struct Pick {
  Id number, origin;
  Wide methods;
};
static_assert(sizeof(Pick) == 16);
} // namespace history::ties
