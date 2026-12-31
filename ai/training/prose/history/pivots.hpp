// Change the origin to a Collection internal to the proposed continuation.
#pragma once
#include "history.hpp"

namespace history {
enum Pass { TE, TP, TJ, TS, TU, ET, PT, JT, PassCount };
constexpr std::array<const char *, PassCount> names{"T-E", "T-P", "T-J", "T-S",
                                                    "T-U", "E-T", "P-T", "J-T"};
struct Pivot {
  Id number = 0, pass = 0;
  Id origin = 0, width = 0, j = 0;
  Id sites = 0, votes = 0, previous = 0;

  bool improves(Id w, Id offset) const {
    return w >= 2 && w < offset && (w > width || (w == width && offset > j));
  }
  void keep(const Reply &r, Id offset, Id earlier = 0) {
    origin = r.column;
    width = r.width;
    j = offset;
    sites = r.n;
    votes = r.first_votes;
    previous = earlier;
  }

  // Reconstruct a reply from the two independently recorded origins.
  Tail join(Tail opening, View source, bool shifted = false) const {
    Id p = shifted ? previous : origin;
    if (!p)
      return opening;
    require(j >= 3 && j <= 5 && width >= 2 && width < j && opening[j - 1],
            "Invalid change of origin");
    Tail tail = read(source, p, horizon - j);
    std::copy_n(tail.begin(), horizon - j, opening.begin() + j);
    return opening;
  }
};
static_assert(sizeof(Pivot) == 8 * sizeof(Id));
} // namespace history
