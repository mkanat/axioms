// Displacements and decisions for a single received opening.
// Neither the remaining length nor any future position is available here.
#pragma once
#include "../../../position.hpp"
#include <vector>
namespace force {
using namespace prose;

enum Rule : Id {
  Copy,
  Seen,
  Any,
  Near,
  Halves,
  Visible,
  Exact,
  Intact,
  Varied,
  Elsewhere,
  Shift,
  Free,
  First,
  Last,
  Majority,
  NR
};
constexpr std::array names{"copy",    "seen",  "any",    "near",   "halves",
                           "visible", "exact", "intact", "varied", "elsewhere",
                           "shift",   "free",  "first",  "last",   "majority"};
static_assert(names.size() == NR);

enum Writer : Id { Combined, History, Strong, One, NW };
constexpr std::array sources{"combined", "history", "strong", "one"};
static_assert(sources.size() == NW);

struct Evidence {
  Id count, first, distances, left, right, exact, intact, three, five, varied;
  void check(Id d) const {
    require(1 <= d && d <= 30, "Bad distance");
    require(!(distances & (~left | ~right | 1u)) && (!distances || count >= 2),
            "Invalid set of training displacements");
    require(bool(exact) == bool(distances & (1u << d)) &&
                bool(first) == bool(count),
            "Inconsistent training sites");
    require(varied <= bool(exact) && bool(exact) <= five && five <= three &&
                three <= bool(first),
            "Inconsistent returning prefixes");
    require(bool(intact) <= bool(exact) &&
                (d > 6 || (!varied && bool(exact) == bool(intact))),
            "Inconsistent intervening Masses");
  }
};
static_assert(sizeof(Evidence) == 40);
using Part = std::array<Id, 3>;
Part take(Span g, Id h, Id from) {
  require((h == 3 || h == 5) && g.size() >= from + 6 - h,
          "Illegal continuation");
  Part result{};
  std::copy_n(g.begin() + from, 6 - h, result.begin());
  return result;
}

// The question builder and cache use separate address spaces. The proposal
// itself retains only the received span up to the last visible token.
struct Site {
  Id d, head;
  Reply g;
  Evidence t;
  bool matches(Id method, Id h) const {
    Id bit = 1u << d;
    switch (method) {
    case Copy:
      return true;
    case Seen:
      return t.count;
    case Any:
      return t.distances & 0x7ffffffeu;
    case Near:
      return t.distances & ((bit << 1) | (bit >> 1));
    case Halves:
      return t.left & t.right & bit;
    case Visible:
      return h == 3 ? t.three : t.five;
    case Exact:
    case Shift:
    case Free:
      return t.exact;
    case Intact:
      return t.intact;
    case Varied:
      return t.varied;
    case Elsewhere:
      return t.exact && (!t.intact || t.varied);
    default:
      throw std::runtime_error("Not a single-site policy");
    }
  }
};

struct Offer {
  Id distance{};
  Part words{};
  // Bit k indicates an accepted proposal over ordinary answer k. This
  // includes re-choosing an identical reply, which counts as unchanged.
  Id accepted{};
};
struct Trial {
  Id n, h, overlap, sites, distinct, head, frequency;
  Reply g;
  std::array<Part, 2 * NW> ordinary;
  std::array<Offer, NR> proposal{};
};
static_assert(sizeof(Trial) == 4 * (7 + 6 + 6 * NW + 5 * NR));

inline void nominate(Trial &t, Id rule, const Site &site) {
  auto &p = t.proposal[rule];
  p.distance = site.d;
  p.words = take(site.g, t.h, t.h - (rule == Shift));
  for (Id k = 0; k < t.ordinary.size(); ++k)
    if (rule == Free || t.ordinary[k][0])
      p.accepted |= 1u << k;
}
inline void decide(Trial &t, std::span<const Site> sites) {
  require(!sites.empty(), "Missing question");
  const auto &s = sites.front();
  t.overlap = s.d < 6;
  t.head = s.head;
  t.g = s.g;
  t.frequency = s.t.count;
  t.sites = sites.size();
  for (Id rule = 0; rule < First; ++rule)
    if (s.matches(rule, t.h))
      nominate(t, rule, s);
  Id exact = 0;
  for (size_t i = 0; i < sites.size(); ++i) {
    const auto &candidate = sites[i];
    require((candidate.d < 6) == t.overlap &&
                (!i || sites[i - 1].d < candidate.d),
            "Inconsistent order of sites");
    bool fresh = true;
    for (size_t j = 0; j < i; ++j)
      fresh &= sites[j].g != candidate.g;
    t.distinct += fresh;
    if (candidate.t.exact) {
      if (!exact)
        nominate(t, First, candidate);
      nominate(t, Last, candidate);
      ++exact;
    }
  }
  for (const auto &a : sites)
    if (a.t.exact) {
      Id votes = 0;
      for (const auto &b : sites)
        votes += (b.t.exact && a.g == b.g);
      if (votes * 2 > exact) {
        nominate(t, Majority, a);
        break;
      }
    }
}
} // namespace force
