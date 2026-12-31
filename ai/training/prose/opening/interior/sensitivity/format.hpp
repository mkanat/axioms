// Fixed-size records are unsigned four-byte fields in native little-endian
// order.
#pragma once
#include "../../ballots.hpp"

namespace probe {
using namespace prose;
using Flags = std::uint8_t;
constexpr Flags shared = 1, mass = 2, forward = 4, left = 8, right = 16,
                backward = 32, from_left = 64, from_right = 128;
constexpr Id selected = 256, alphabetic = 512, uncommon = 1024, distant = 2048,
             repeated = 4096;
constexpr Id n_arms = 4;
using Picks = std::array<Id, n_arms>;
constexpr std::array<Id, n_arms> arm{1, 2, 3, 16};
struct Original {
  Id number, row, cut, width, a, z, n, top, step, best, left, right;
  std::array<Id, 19> winners;
  std::array<Reply, 19> replies;
};
static_assert(sizeof(Original) == 580);

struct Header {
  Id number, frame, start, n, proposals, leaders;
  Picks original;
};
struct Record {
  Id flags;
  Picks choices;
};
static_assert(sizeof(Header) == 40 && sizeof(Record) == 20);

} // namespace probe
