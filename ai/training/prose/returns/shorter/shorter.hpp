// Compare signed positions after reducing the ending to three Masses.
#pragma once
#include "../../literal/tables.hpp"
#include "../support/decide.hpp"

namespace shorter {
using namespace support;

// Read a prompt in request order. No length to the right of the cut and
// no word to its right is returned to either search.
struct Open {
  Text target;
  File<Literal> one;
  File<Id> sites;
  Id row = 0, i = 0;
  Wide cursor = 0;
  explicit Open(Source s)
      : target(s.target()), one(s.table("literal", "one")),
        sites(s.table("literal", "one.witnesses")) {
    require(one.size() == target.tokens(), "Missing One openings");
  }

  Span full(Id number) {
    require(i <= number, "Requests out of order");
    while (i < number)
      cursor += one[i++].count();
    auto n = one[i].count();
    require(n && cursor + n <= sites.size(), "Missing full sources");
    return sites.view().subspan(cursor, n);
  }
  Prompt prompt(Id number) {
    while (target.starts[row + 1] - row - 3 <= number)
      ++row;
    Id start = target.starts[row], end = number + row + 3;
    require(end > start && end < target.starts[row + 1], "Invalid opening");
    return {number, row, end - start,
            target.words.view().subspan(start, end - start)};
  }
  std::vector<Id> exclude(Id number, const literal::Pages &pages) {
    std::vector<Id> out;
    for (Id p : full(number)) {
      Id page = pages.at(p);
      if (out.empty() || out.back() != page)
        out.push_back(page);
    }
    require(out.size() == one[number].pages && std::ranges::is_sorted(out),
            "Original articles inconsistent");
    return out;
  }
};

// Mark stores both placements. The first Z starts at z. Its recurrence
// starts h positions after p+1. The whole of Z has width v.
struct Mark {
  Id p = 0, z = 0, v = 0, h = 0;
  bool operator==(const Mark &) const = default;
  Id second() const { return p + 1 + h; }
};
struct Evidence {
  Id pages = 0;
  Mark first{}, second{};
  bool varied() const { return second.p; }
  bool operator==(const Evidence &) const = default;
};
// Ordered by physical position within the three-position posting list.
// If two Zs occur on the first page, retain both until a second page
// offers one that differs from at least one of them.
struct Count {
  Id last = missing;
  Mark alternative;
  void add(Span text, Id page, const Mark &m, Evidence &a) {
    if (last != page) {
      if (last != missing && page < last)
        throw std::runtime_error("Unsorted articles");
      last = page;
      ++a.pages;
    }
    if (!a.first.p)
      a.first = m;
    else if (!a.second.p) {
      bool different = m.v != a.first.v ||
                       !std::ranges::equal(text.subspan(m.z, m.v),
                                           text.subspan(a.first.z, a.first.v));
      if (a.pages == 1) {
        if (different && !alternative.p)
          alternative = m;
      } else if (different || alternative.p) {
        if (!different)
          a.first = alternative;
        a.second = m;
      }
    }
  }
};

enum Test {
  place,    // Both first neighbors correct and offset correct.
  lead,     // Also require D, where present.
  frame,    // Also require E within the remaining horizon.
  gap,      // Lead plus the distance from the first use's end.
  edge,     // Lead plus the Mass just after Z, including End.
  longer,   // Lead plus a fourth position of the origin.
  fit,      // Edge plus the fourth Mass or the same gap.
  original, // Lead but Z = Y.
  original_frame,
  recipient,   // Lead but Z = X.
  adjacent,    // One earlier or, if at zero, one later.
  reversed,    // Exchange the earlier left and right neighbors.
  loose_edge,  // Match D and next Mass, miss at least one earlier neighbor.
  loose_frame, // Also match E out to six.
  tests
};
struct Facts {
  Id sites = 0;
  std::array<Evidence, tests> evidence{};
  const Evidence &operator[](Test t) const { return evidence[t]; }
  bool has(Test t) const { return evidence[t].pages > 0; }
  bool operator==(const Facts &) const = default;
};
struct Record {
  Id number = missing;
  Facts visible, shifted;
  bool operator==(const Record &) const = default;
};
static_assert(sizeof(Record) == (3 + tests * 18) * sizeof(Id));

struct Request {
  Pair d;
  Span prefix;
  std::vector<Id> excluded;
  Span x() const { return prefix.subspan(d.x, d.w); }
  bool blocked(Id page) const {
    return std::ranges::binary_search(excluded, page);
  }
};
struct Anchor {
  const Request &q;
  Span text;
  Id p, h, end;
  // For the second comparison allow the original reply to supply D,
  // then rotate the three-position origin through D. Both comparisons
  // see exactly the same prompt and the same proposed replacement.
  Anchor(const Request &a, Span t, bool shifted)
      : q(a), text(t), p(q.d.p + (shifted ? q.d.h : 0)), h(shifted ? 0 : q.d.h),
        end(p + 1 + h + q.d.v) {}
  Id left() const { return q.d.x ? q.prefix[q.d.x - 1] : 0; }
  Id right() const { return q.prefix[q.d.x + q.d.w]; }
  Id after() const { return text[end]; }
  Id alternate() const { return h ? h - 1 : 1; }
  Id distance() const { return q.prefix.size() + q.d.h - (q.d.x + q.d.w); }
};
} // namespace shorter
