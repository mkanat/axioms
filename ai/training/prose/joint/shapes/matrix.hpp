// Records for each proposed Mass, read separately by the writers and audits.
#pragma once
#include "frames.hpp"

namespace shapes {
struct Evidence {
  Support seen;
  Support moved;
  std::array<Wide, length> all_pairs;
  std::array<Wide, pairs> all_triples;
};
static_assert(sizeof(Evidence) == 240);

struct Reading {
  Requests requests;
  File<Evidence> evidence;
  explicit Reading(const Path &work)
      : requests(work), evidence(work / "evidence") {
    require(requests.options.size() == evidence.size(), "Missing alternatives");
  }
};
} // namespace shapes
