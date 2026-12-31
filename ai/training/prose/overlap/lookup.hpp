// Exact queries for ordered Masses with arbitrary intervening positions.
// Borrow the shared training text, counts and postings for the object's life.
#pragma once
#include "../position.hpp"
#include <algorithm>
#include <cstddef>
#include <ranges>
#include <stdexcept>

namespace joint {
using prose::Id;
using prose::Span;

struct Projection {
  Span postings;
  std::size_t anchor = 0;
};

class Lookup {
  Span text, counts, positions;

  Span narrow(Span group, Id mass, Id distance) const {
    return Span(std::ranges::equal_range(
        group, mass, {}, [&](Id p) { return text[p - distance]; }));
  }

public:
  Lookup(Span text, Span counts, Span positions)
      : text(text), counts(counts), positions(positions) {
    if (counts.size() < 2 || counts.back() != positions.size() ||
        text.size() < 2 || text[0] || text[1] || text.size() >= prose::missing)
      throw std::invalid_argument("Inconsistent positional index");
  }

  // Determine the smallest posting list for any contiguous run of up to
  // three known Masses. No excluded start could witness the whole pattern.
  Projection project(Span pattern) const {
    if (!pattern.empty() && std::ranges::find(pattern.first(pattern.size() - 1),
                                              0u) != pattern.end() - 1)
      throw std::invalid_argument("End must be final");
    Projection best;
    std::size_t run = 0;
    for (std::size_t i = 0; i < pattern.size(); ++i) {
      Id x = pattern[i];
      if (x == prose::missing || x == 0) {
        run = 0;
        continue;
      }
      if (x >= counts.size() - 1)
        return {};
      ++run;
      if (run < 3 && i + 1 < pattern.size() && pattern[i + 1] &&
          pattern[i + 1] != prose::missing)
        continue;
      Span group = positions.subspan(counts[x], counts[x + 1] - counts[x]);
      if (run >= 2)
        group = narrow(group, pattern[i - 1], 1);
      if (run >= 3)
        group = narrow(group, pattern[i - 2], 2);
      if (group.empty())
        return {};
      if (best.postings.empty() || group.size() < best.postings.size())
        best = {group, i};
    }
    if (best.postings.empty())
      throw std::invalid_argument("Need one fixed positive Mass");
    return best;
  }

  // A wildcard is prose::missing. It stands for one real position, with an
  // optional exception for the last position. A literal final zero requests
  // End specifically. Invoke visitor(start) once per exact match, in posting
  // order. Returning false stops enumeration. The result counts visits.
  template <class Visitor>
  std::size_t each(Span pattern, Visitor visitor, bool allowEnd = false) const {
    auto [group, anchor] = project(pattern);
    if (group.empty() || pattern.size() > text.size())
      return 0;
    const bool finalEnd =
        !pattern.back() || (allowEnd && pattern.back() == prose::missing);
    std::size_t hits = 0;
    for (std::size_t i = 0; i < group.size(); ++i) {
      if (i + 24 < group.size())
        __builtin_prefetch(&text[group[i + 24]]);
      if (group[i] < anchor + 2)
        continue;
      std::size_t start = group[i] - anchor;
      if (start > text.size() - pattern.size())
        continue;
      bool match = true;
      for (std::size_t j = 0; j < pattern.size(); ++j) {
        Id x = text[start + j];
        if ((!x && !(finalEnd && j + 1 == pattern.size())) ||
            (pattern[j] != prose::missing && pattern[j] != x)) {
          match = false;
          break;
        }
      }
      if (match) {
        ++hits;
        if (!visitor(static_cast<Id>(start)))
          break;
      }
    }
    return hits;
  }

  bool contains(Span pattern, bool allowEnd = false) const {
    if (!pattern.empty() && pattern.size() <= 3 &&
        std::ranges::all_of(pattern,
                            [](Id x) { return x && x != prose::missing; }))
      return !project(pattern).postings.empty();
    return each(pattern, [](Id) { return false; }, allowEnd) != 0;
  }
};
} // namespace joint
