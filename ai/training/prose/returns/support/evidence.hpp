// Are two or more articles placing *different* Collections in the same
// earlier and later positions? The first check needs the same whole vote.
// A second, looser question keeps only the two placements of X fixed.
#pragma once
#include "../vote.hpp"

namespace support {
using namespace returns;

struct Confirm {
  Id sites = 0, cross = 0;

  void add(bool other_page, bool other_y) {
    ++sites;
    cross |= other_page + 2 * other_y;
  }
  bool pages() const { return cross & 1; }
  // If the site on another page and the site with another Y are
  // different sites, either the first already has *both* differences,
  // the second has both, or the two differ from each other in both.
  bool exchanged() const { return cross == 3; }
};

struct Report {
  Id number;
  Confirm same, place;
  Id against;
};
static_assert(sizeof(Report) == 6 * sizeof(Id));

template <class Page>
Report confirm(Span text, const Result &a, std::span<const Ballot> sites,
               const Page &page) {
  require(a.moves(), "Expected a transfer");
  const Pair &p = a.pair;
  auto y = text.subspan(p.y, p.v);
  auto key = moved(text, p);
  auto article = page(p.p);
  Report report{p.number, {}, {}, 0};
  for (auto &b : sites) {
    if (!b.moves())
      continue;
    auto &d = b.pair;
    bool same = key == b.key;
    // Two equal sixes can disagree about how much of X lies beyond
    // the horizon. The complete proposed placement retains that width.
    bool compatible = d.x == p.x && d.w == p.w && d.h == p.h;
    report.against += (d.x == p.x && d.w == p.w && d.h != p.h);
    if (!same && !compatible)
      continue;
    bool other = !std::ranges::equal(y, text.subspan(d.y, d.v));
    bool external = page(d.p) != article;
    if (same)
      report.same.add(external, other);
    if (compatible)
      report.place.add(external, other);
  }
  require(report.same.sites == a.votes && report.place.sites,
          "Invalid support count");
  return report;
}
} // namespace support
