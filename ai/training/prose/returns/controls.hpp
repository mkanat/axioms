// Alternative writings on the identical selected donor, opening and switch.
// A placement comparison moves X past one real neighbor in the donor.
#pragma once
#include "vote.hpp"
namespace returns {

struct Alternatives {
  Reply donor, shifted, first, adjacent;
  bool movable;
  Alternatives(Span text, Span prompt, const Result &a) {
    const auto &p = a.pair;
    require(a.moves() && p.h < horizon && p.w > 0 && p.v > 0 &&
                p.x + p.w < prompt.size(),
            "Invalid marked choice");
    donor = after(text, p.p);
    auto key = moved(text, p);
    require(spell(key, prompt) == a.chosen, "Different chosen donor");
    Pair change = p;
    ++change.x;
    shifted = spell(moved(text, change), prompt);
    change.x = 0;
    first = spell(moved(text, change), prompt);
    adjacent = a.chosen;
    movable = true;
    if (p.h > 0) {
      // D ends with a, so replace D' a X E by D' X a E.
      for (Id j = p.h - 1; j < horizon && j + 1 < p.h + p.w; ++j)
        adjacent[j] = prompt[p.x + j + 1 - p.h];
      if (p.h + p.w <= horizon)
        adjacent[p.h + p.w - 1] = a.chosen[p.h - 1];
    } else if (a.chosen[p.w]) {
      // X a E becomes a X E. The first non-X position is always visible
      // in a six-position reply when h is zero because X has width ≤ 5.
      adjacent[0] = a.chosen[p.w];
      for (Id j = 0; j < p.w; ++j)
        adjacent[j + 1] = prompt[p.x + j];
    } else
      movable = false;
  }
};
} // namespace returns
