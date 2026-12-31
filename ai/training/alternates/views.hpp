#pragma once
#include "units.hpp"

using Words = std::array<Id, 4>;
struct Observation {
  Id page, row, offset;
  Words near, far;
};
static_assert(sizeof(Observation) == 44);

// Treat X as one unit. Count from the left edge on the left, right edge on
// the right. Never wrap into an adjoining paragraph.
inline Words window(Line a, Id i, Id w, Id gap) {
  Id end = i + w + gap;
  return {i > gap + 1 ? a[i - gap - 2] : 0, i > gap ? a[i - gap - 1] : 0,
          end < a.size() ? a[end] : 0, end + 1 < a.size() ? a[end + 1] : 0};
}

using Examples = std::span<const Observation>;
struct Samples {
  std::vector<Observation> rows;
  Id size;
  Samples(const fs::path &p, size_t units)
      : rows(load<Observation>(p / "sample")) {
    if (rows.empty() || rows.size() % units)
      throw std::runtime_error("Wrong number of sampled pages");
    size = rows.size() / units;
  }
  Examples operator[](Id form) const {
    return Examples(rows).subspan(form * size, size);
  }
};
