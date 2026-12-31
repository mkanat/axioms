// Ballots at two fixed origins, optionally testing positions in the interval.
#pragma once
#include "pack.hpp"
#include <map>

namespace vary {
enum Lens : Id {
  Same,
  AllShifts,
  OtherShifts,
  Neighbors,
  LiteralGap,
  OtherGap,
  Aligned,
  Rotated,
  Bag,
  Edges,
  NL
};
constexpr std::array lenses{"same",      "any",     "other",   "near", "intact",
                            "different", "aligned", "rotated", "bag",  "edges"};
enum Gate : Id { Two, Single, Unique, Sites, Open, NG };
constexpr std::array gates{"two", "single", "unique", "sites", "open"};
static_assert(lenses.size() == NL && gates.size() == NG);
struct Leader {
  Part words{};
  Id votes{}, second{}, p{}, s{};
  void compare(Part reply, Id n, Id first, Id displacement) {
    if (n > votes ||
        (n == votes && std::pair(first, displacement) < std::pair(p, s))) {
      *this = {reply, n, votes, first, displacement};
    } else {
      second = std::max(second, n);
    }
  }
};
struct Choice {
  Leader pages{}, sites{};
  Id best{}, placements{}, replies{}, eligible{}, used{};
  void decide(Part whole, Part column) {
    if (!pages.votes)
      return;
    bool unique = pages.votes > pages.second;
    for (Id g = 0; g < NG; ++g) {
      if ((g == Two || g == Open) && (!unique || pages.votes < 2))
        continue;
      if (g == Unique && !unique)
        continue;
      eligible |= 1u << g;
      if (g == Open || whole[0])
        used |= 1u << (g * 2);
      if (g == Open || column[0])
        used |= 1u << (g * 2 + 1);
    }
  }
  bool active(Id g, Id column = 0) const {
    return used & (1u << (g * 2 + column));
  }
  const Leader &leader(Id g) const { return g == Sites ? sites : pages; }
  Part reply(Id g, Id column, Part ordinary) const {
    return active(g, column) ? leader(g).words : ordinary;
  }
};
static_assert(sizeof(Choice) == 19 * 4);

struct Decision {
  Id n{}, h{}, d{}, head{};
  Reply g{};
  Part repeated{}, ordinary[2]{}, parent[2]{};
  Choice choice[NL]{};
  // One bit per intervening position. Mask the position and re-elect.
  Id changed[2]{}, active_alternative[2]{};
  Id parent_used{};
};
static_assert(sizeof(Decision) == (4 + 6 + 15 + NL * 19 + 5) * 4);

inline bool applicable(const Placement &x, Id h) {
  return h == 3 || (x.g[3] == x.rest[0] && x.g[4] == x.rest[1]);
}
inline Part answer(const Placement &x, Id h) {
  return h == 3 ? x.rest : Part{x.rest[2], 0, 0};
}

struct Support {
  Id total{}, articles{}, last_page = missing, first{}, s{};
  void add(const Placement &x) {
    if (!total) {
      first = x.p;
      s = x.s;
    }
    ++total;
    if (last_page != x.page) {
      require(last_page == missing || last_page < x.page,
              "Invalid training page order");
      ++articles;
      last_page = x.page;
    }
  }
};
class Election {
  Id maximum{}, n{};
  std::map<Part, Support> votes;

public:
  void count(Id score, const Placement &x, Id h) {
    if (!score || score < maximum)
      return;
    if (score > maximum) {
      maximum = score;
      n = 0;
      votes.clear();
    }
    ++n;
    votes[answer(x, h)].add(x);
  }
  Choice winner() const {
    Choice result;
    for (auto &[reply, v] : votes) {
      result.pages.compare(reply, v.articles, v.first, v.s);
      result.sites.compare(reply, v.total, v.first, v.s);
    }
    result.best = maximum;
    result.placements = n;
    result.replies = votes.size();
    return result;
  }
};

// Match each occurrence at most once, including duplicates.
inline Id bag(Span a, Span b) {
  Id used = 0;
  for (Id w : a)
    for (size_t i = 0; i < b.size(); ++i)
      if (!(used & (1u << i)) && w == b[i]) {
        used |= 1u << i;
        break;
      }
  return std::popcount(used);
}
inline Id edges(Span a, Span b) {
  Id n = a.size(), left = 0, right = 0;
  while (left < n && a[left] == b[left])
    ++left;
  while (right < n - left && a[n - right - 1] == b[n - right - 1])
    ++right;
  return left + right;
}
inline Id alignment(Span a, Span b, Id rotate = 0) {
  Id bits = 0;
  for (size_t i = 0; i < a.size(); ++i)
    if (a[(i + rotate) % a.size()] == b[i])
      bits |= 1u << i;
  return bits;
}

struct AlignedSite {
  const Placement *x;
  Id mask;
};
inline void suppress(Decision &b, Span gap,
                     const std::vector<AlignedSite> &sites) {
  const auto &a = b.choice[Aligned];
  Id column = b.h == 5;
  auto ordinary = b.ordinary[column];
  auto initial = a.reply(Single, column, ordinary);
  if (initial == ordinary || initial == b.repeated)
    return;
  for (Id i = 0; i < gap.size(); ++i) {
    Election omit;
    for (auto &record : sites)
      omit.count(std::popcount(record.mask & ~(1u << i)), *record.x, b.h);
    auto c = omit.winner();
    c.decide(b.ordinary[0], b.ordinary[1]);
    for (Id g : {Id(Two), Id(Single)})
      if (a.active(g, column) && c.reply(g, column, ordinary) != initial) {
        b.changed[g] |= 1u << i;
        if (c.active(g, column))
          b.active_alternative[g] |= 1u << i;
      }
  }
}

// All placements that depend only on G, h and d can be retained once.
struct Fixed {
  std::array<Choice, 4> stable;
  std::vector<const Placement *> at;
  Fixed(Id h, Id d, const std::vector<const Placement *> &all) {
    std::array<Election, 4> e;
    for (auto x : all)
      if (applicable(*x, h)) {
        Id s = x->s;
        if (s <= 30) {
          e[AllShifts].count(1, *x, h);
          if (s != d)
            e[OtherShifts].count(1, *x, h);
        }
        if (d == s + 1 || s == d + 1)
          e[Neighbors].count(1, *x, h);
        if (s == d) {
          e[Same].count(1, *x, h);
          at.push_back(x);
        }
      }
    for (Id k = 0; k < 4; ++k)
      stable[k] = e[k].winner();
  }
};

inline Decision decide(const Trial &t, const Fixed &fixed, Span gap) {
  Decision b;
  b.n = t.n;
  b.h = t.h;
  b.d = t.proposal[Copy].distance;
  b.head = t.head;
  b.g = t.g;
  b.repeated = t.proposal[Copy].words;
  require(!t.overlap && gap.size() + 6 == b.d, "Bad interval");
  for (Id c = 0; c < 2; ++c) {
    Id k = c * NW + Combined;
    b.ordinary[c] = t.ordinary[k];
    auto &prior = t.proposal[Exact];
    if (prior.accepted & (1u << k))
      b.parent_used |= 1u << c;
    b.parent[c] = (prior.accepted & (1u << k)) ? prior.words : t.ordinary[k];
  }
  std::array<Election, NL> elect;
  std::vector<AlignedSite> aligned;
  bool asks = false, exact = false, intact = false, varied = false;
  Span witness;
  for (auto x : fixed.at) {
    Span other = Span(x->gap).first(gap.size());
    auto equal = std::ranges::equal(gap, other);
    auto actual = answer(*x, t.h);
    asks |= bool(actual[5 - t.h]);
    if (actual == b.repeated) {
      if (!exact)
        witness = other;
      else
        varied |= !std::ranges::equal(witness, other);
      exact = true;
      intact |= equal;
    }
    if (equal) {
      elect[LiteralGap].count(1, *x, t.h);
      continue;
    }
    elect[OtherGap].count(1, *x, t.h);
    auto match = alignment(gap, other);
    aligned.push_back({x, match});
    elect[Aligned].count(std::popcount(match), *x, t.h);
    elect[Rotated].count(std::popcount(alignment(gap, other, 1)), *x, t.h);
    elect[Bag].count(bag(gap, other), *x, t.h);
    elect[Edges].count(edges(gap, other), *x, t.h);
  }
  auto has = [&](Rule k) { return bool(t.proposal[k].distance); };
  require(asks == has(Visible) && exact == has(Exact) &&
              intact == has(Intact) && varied == has(Varied),
          "Training site and cache disagree");
  for (Id k = 0; k < NL; ++k) {
    b.choice[k] = k < 4 ? fixed.stable[k] : elect[k].winner();
    b.choice[k].decide(b.ordinary[0], b.ordinary[1]);
  }
  suppress(b, gap, aligned);
  return b;
}
} // namespace vary
