#pragma once
#include "../placements.hpp"
#include <tuple>
namespace movement {
using namespace vary;
enum Anchor : Id { FixedShift, Left, Right, Both, NA };
enum Support : Id { Several, Pages, Once, NS };
constexpr std::array anchors{"fixed", "left", "right", "both"};
constexpr std::array thresholds{"several", "pages", "one"};
static_assert(anchors.size() == NA && thresholds.size() == NS);

struct Entry {
  Id i{}, j{}, previous{}, p{}, s{}, pages{}, runner{}, varied{}, allow{},
      used{};
  Part changed{}, kept{}, shifted{};
};
struct Written {
  Id n, h;
  std::array<Entry, NA> entries;
};
static_assert(sizeof(Written) == 4 * (2 + NA * 19));

// A placement can recur more than once in a document. Count the document
// only once whenever its proposal, including both coordinates, is the same.
struct Candidate {
  Id i, j;
  Part proposal;
  auto operator<=>(const Candidate &) const = default;
};
struct Votes {
  Id pages{}, recent = missing, first{}, source{}, y{}, varied{}, s{};
  void offer(Id from, const Placement &x, Id donor) {
    if (!pages) {
      first = x.p;
      source = from;
      s = x.s;
      y = donor;
    }
    varied |= y != donor;
    if (x.page != recent) {
      require(recent == missing || x.page > recent, "Non-contiguous article");
      ++pages;
      recent = x.page;
    }
  }
};

struct Vote {
  std::map<Candidate, Votes> sites;
  void add(Candidate key, Id from, const Placement &x, Id donor) {
    sites[key].offer(from, x, donor);
  }
  Entry winner(Span gap, Part ordinary) const {
    Entry a{};
    for (auto &[key, v] : sites) {
      if (v.pages > a.pages ||
          (v.pages == a.pages && std::tie(v.first, v.s, key.i, key.j) <
                                     std::tie(a.p, a.s, a.i, a.j))) {
        a.runner = a.pages;
        a.pages = v.pages;
        a.varied = v.varied;
        a.i = key.i;
        a.j = key.j;
        a.previous = v.source;
        a.p = v.first;
        a.s = v.s;
        a.changed = key.proposal;
        a.kept = a.shifted = key.proposal;
        a.kept[key.j] = v.y;
        a.shifted[key.j] = gap[(key.i + 1) % gap.size()];
      } else
        a.runner = std::max(a.runner, v.pages);
    }
    if (a.pages) {
      a.allow = 1u << Once;
      if (a.pages >= 2 && a.pages > a.runner) {
        a.allow |= 1u << Pages;
        if (a.varied)
          a.allow |= 1u << Several;
      }
      if (ordinary[0])
        a.used = a.allow;
    }
    return a;
  }
};

struct Origin {
  const Placement *x;
  Id position, slot;
};
using Occurrences = std::vector<Origin>;

void collect(const Placement &x, Occurrences &origins) {
  if (x.s <= 6 || x.s > 30)
    return;
  auto earlier = Span(x.gap).first(x.s - 6);
  for (Id j = 0; j < 3 && x.rest[j]; ++j) {
    Id y = x.rest[j];
    if (std::ranges::find(x.g, y) != x.g.end())
      continue;
    auto start = std::ranges::find(earlier, y);
    if (start == earlier.end() ||
        std::find(start + 1, earlier.end(), y) != earlier.end())
      continue;
    origins.push_back({&x, Id(start - earlier.begin()), j});
  }
}

Written construct(const Trial &t, Span gap, const Occurrences &origins) {
  Written out{t.n, t.h, {}};
  if (gap.empty() || origins.empty())
    return out;
  std::array<Vote, NA> votes;
  std::array<bool, 24> distinct{};
  require(gap.size() <= 24 && gap.size() + 6 == t.proposal[Copy].distance,
          "Invalid interval");
  for (size_t i = 0; i < gap.size(); ++i) {
    distinct[i] = std::ranges::find(t.g, gap[i]) == t.g.end() &&
                  std::ranges::count(gap, gap[i]) == 1;
  }
  for (auto [p, from, j] : origins) {
    if (!applicable(*p, t.h) || j < t.h - 3)
      continue;
    auto words = answer(*p, t.h);
    Id target = j + 3 - t.h;
    auto add = [&](Id i, Id rule) {
      if (i >= gap.size() || !distinct[i] || gap[i] == words[target])
        return;
      Candidate revised{i, target, words};
      revised.proposal[target] = gap[i];
      for (Id which : {rule, Id(Both)})
        votes[which].add(revised, from, *p, words[target]);
    };
    Id d = gap.size() + 6;
    if (p->s == d)
      add(from, FixedShift);
    else {
      add(from, Left);
      if (from + d >= p->s)
        add(from + d - p->s, Right);
    }
  }
  auto ordinary = t.ordinary[t.h == 3 ? Combined : NW + Combined];
  for (Id a = 0; a < NA; ++a)
    out.entries[a] = votes[a].winner(gap, ordinary);
  return out;
}
} // namespace movement
