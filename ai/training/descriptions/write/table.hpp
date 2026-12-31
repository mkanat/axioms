// Stored article and position numbers are zero-based. A Mass ID of zero
// ends a row, regardless of whether an observed pair follows it.
#pragma once
#include "../../prose/position.hpp"
#include <map>
#include <vector>

namespace descriptions {
using prose::File;
using prose::Id;
using prose::missing;
using prose::Path;
using prose::require;
using prose::Span;
using prose::Text;
using Seq = std::vector<Id>;
inline constexpr Id limit = 48;

struct Observation {
  Id source = 0, shorter = 0, both = 0;
};
static_assert(sizeof(Observation) == 3 * sizeof(Id));

inline Id end(Span text, Id a) {
  while (text[a])
    ++a;
  return a;
}

inline Span rest(Span text, Id a) { return text.subspan(a, end(text, a) - a); }
inline Seq copy(Span a) { return {a.begin(), a.end()}; }
inline bool same(Span a, Span b) { return std::ranges::equal(a, b); }
inline bool includes(Span a, Span b) {
  return !std::ranges::search(a, b).empty();
}

// The whole range previously agreed through offset k-1. In particular
// there is no earlier End between a returned site and the new position.
inline Span matching(Span posts, Span text, Id k, Id word) {
  auto range = std::ranges::equal_range(posts, word, {},
                                        [&](Id p) { return text[p + k]; });
  return Span(range);
}

struct Positions {
  Text rows;
  File<Id> counts, sites;
  Span text;
  Id longest;
  explicit Positions(const Path &dir, Id width)
      : rows(dir), counts(dir / "counts"), sites(dir / "sites"),
        text(rows.words.view()), longest(width) {
    require(counts.size() > 1 && counts[1] == 0 &&
                counts[counts.size() - 1] == sites.size() &&
                sites.size() == rows.tokens(),
            "Invalid site counts");
  }
  Span at(Id w) const {
    if (!w || w >= counts.size() - 1)
      return {};
    return sites.view().subspan(counts[w], counts[w + 1] - counts[w]);
  }
  struct Match {
    Id width;
    Span hits;
  };
  Match match(Span query) const {
    if (query.empty())
      return {};
    auto p = at(query[0]);
    if (p.empty())
      return {};
    Id k = 1;
    while (k < query.size() && k < longest) {
      auto narrower = matching(p, text, k, query[k]);
      if (narrower.empty())
        break;
      p = narrower;
      ++k;
    }
    return {k, p};
  }
};

// A site can be traced to the article containing it in a few comparisons.
// Empty rows are legal and never supply a site.
class Articles {
  static constexpr Id stride = 64;
  Span starts;
  Seq index;

public:
  explicit Articles(const Text &rows) : starts(rows.starts.view()) {
    Id j = 0;
    for (Id i = 0; i < rows.words.size(); i += stride) {
      while (j + 1 < starts.size() && starts[j + 1] <= i)
        ++j;
      index.push_back(j);
    }
  }
  Id at(Id p) const {
    Id j = index[p / stride];
    while (starts[j + 1] <= p)
      ++j;
    return j;
  }
};

struct Data {
  Positions long_row, short_row;
  Articles owners;
  File<Id> initial, frequency;
  File<Observation> observed;
  explicit Data(const Path &path)
      : long_row(path / "source", limit), short_row(path / "short", missing),
        owners(long_row.rows), initial(path / "initial"),
        frequency(path / "frequency"), observed(path / "observed") {
    require(long_row.rows.rows() == short_row.rows.rows() &&
                long_row.rows.rows() == frequency.size() &&
                observed.size() + 1 == long_row.counts.size() &&
                long_row.counts.size() == short_row.counts.size(),
            "Different article tables");
  }
  Observation know(Id w) const {
    return w < observed.size() ? observed[w] : Observation{};
  }
  Span prose(Id r) const { return long_row.rows.row(r); }
  Span description(Id r) const { return short_row.rows.row(r); }
};
} // namespace descriptions
