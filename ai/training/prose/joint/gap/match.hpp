// Exact search for a Collection around one free position, including an
// exhaustive election among all Masses at the open right end.
#pragma once
#include "positions.hpp"
#include <vector>

namespace gap {
constexpr Id capacity = 1024;

struct Plan {
  Id lower;
  Bound projection;
};

inline Plan plan(const Recent &recent, Id width, Id cut) {
  for (Id m = width + 2; m <= std::min(cut, longest); ++m) {
    auto cand = recent.project(m);
    if (cand.cost() <= capacity)
      return {m, cand};
  }
  return {0, {}};
}

struct Site {
  Id p;      // absolute address of last aligned training Mass
  Id length; // including the one free position
  Id d;      // distance of that position from the first proposed Mass
};

struct Decision {
  Id length, d, column, whole;
  uint16_t n, first_votes, votes, flags;
  bool empty() const { return !n; }
  Id depth() const { return length ? length - 1 : 0; }
};

enum Kind { outer, inner, final, joint, nearest, kinds };
constexpr std::array names{"outer", "inner", "final", "joint", "nearest"};
static_assert(names.size() == kinds);
struct Answer {
  Id request;
  Id lower;
  std::array<Decision, kinds> choices{};
};
static_assert(sizeof(Decision) == 24 && sizeof(Answer) == 8 + kinds * 24);

struct Election {
  std::vector<Site> sites;
  void clear() { sites.clear(); }
  void consider(Site s, bool prefer_d) {
    if (!sites.empty()) {
      auto lead = sites.front();
      if (s.length < lead.length)
        return;
      if (s.length > lead.length)
        clear();
      else if (prefer_d) {
        if (s.d < lead.d)
          return;
        if (s.d > lead.d)
          clear();
      }
    }
    sites.push_back(s);
  }
};

class Voter {
  struct Proposal {
    Id p;
    Reply words;
  };
  std::vector<Proposal> words;
  struct Tally {
    Id begin, count;
    bool tied;
  };
  // Sorting by the continuation puts every surviving column in contiguous
  // groups. Ties at each column use the earliest contributing training site.
  Tally best(Id start, Id size, Id column, bool whole) const {
    Tally lead{0, 0, false};
    auto same = [&](Id i, Id j) {
      return whole ? words[i].words == words[j].words
                   : words[i].words[column] == words[j].words[column];
    };
    Id first = missing;
    for (Id i = start; i < start + size;) {
      Id stop = i + 1, low = words[i].p;
      while (stop < start + size && same(i, stop)) {
        low = std::min(low, words[stop].p);
        ++stop;
      }
      Id n = stop - i;
      if (n > lead.count) {
        lead = {i, n, false};
        first = low;
      } else if (n == lead.count) {
        lead.tied = true;
        if (low < first) {
          first = low;
          lead.begin = i;
        }
      }
      i = stop;
    }
    return lead;
  }

public:
  Decision count(Span source, const Election &e) {
    if (e.sites.empty())
      return {};
    auto current = e.sites.front();
    if (e.sites.size() == 1)
      return {current.length, current.d, current.p, current.p, 1, 1, 1, 0};
    words.clear();
    Id d = current.d;
    for (auto s : e.sites) {
      words.push_back({s.p, after(source, s.p)});
      if (d != s.d)
        d = 0;
    }
    std::sort(words.begin(), words.end(),
              [](const Proposal &a, const Proposal &b) {
                return a.words == b.words ? a.p < b.p : a.words < b.words;
              });
    Id n = words.size();
    Tally whole = best(0, n, 0, true);
    Tally col = best(0, n, 0, false);
    Id votes = col.count;
    Id flags = whole.tied + 2u * col.tied + 4u * col.tied;
    for (Id j = 1; j < horizon && col.count > 1; ++j) {
      col = best(col.begin, col.count, j, false);
      if (col.tied)
        flags |= 2;
    }
    return {current.length,        d,
            words[col.begin].p,    words[whole.begin].p,
            uint16_t(n),           uint16_t(votes),
            uint16_t(whole.count), uint16_t(flags)};
  }
};

class Search {
  Span text;
  std::array<Election, kinds> votes;
  Voter ballot;

  template <class Visit>
  void from(Interval anchor, Interval exclude, Span prefix, Id lower, Id width,
            Visit visit) const {
    for (Id origin : anchor.positions) {
      if (Wide(origin) + anchor.offset >= text.size())
        continue;
      Id p = origin + anchor.offset - 1;
      Id mismatch = 0, n = 0;
      while (n < prefix.size() && text[p - n]) {
        if (text[p - n] != prefix[prefix.size() - n - 1]) {
          if (mismatch)
            break;
          mismatch = n + 1;
        }
        ++n;
      }
      if (n < lower)
        continue;
      if (!mismatch || mismatch > width + 1)
        throw std::runtime_error("Literal width is not maximal");
      // An occurrence agreeing with BOTH disjoint intervals already voted
      // via the first list. Count a second-list occurrence only if the
      // first interval contains the unique mismatch.
      if (exclude.width && (mismatch < exclude.offset ||
                            mismatch >= exclude.offset + exclude.width))
        continue;
      visit(Site{p, n, mismatch});
    }
  }

public:
  explicit Search(Span data) : text(data) {}
  template <class Visit>
  void each(Span prefix, Id width, Plan work, Visit visit) const {
    if (!work.lower)
      return;
    auto a = work.projection.near, b = work.projection.far;
    from(a, {}, prefix, work.lower, width, visit);
    from(b, a, prefix, work.lower, width, visit);
  }
  Answer write(Id number, Span prefix, Id width, Plan work) {
    for (auto &e : votes)
      e.clear();
    each(prefix, width, work, [&](Site s) {
      if (s.d == 1) {
        votes[final].consider(s, false);
        return;
      }
      auto k = s.d == width + 1 ? outer : inner;
      votes[k].consider(s, false);
      votes[joint].consider(s, false);
      votes[nearest].consider(s, true);
    });
    Answer a{number, work.lower};
    for (Id j = 0; j < kinds; ++j)
      a.choices[j] = ballot.count(text, votes[j]);
    return a;
  }
};
} // namespace gap
