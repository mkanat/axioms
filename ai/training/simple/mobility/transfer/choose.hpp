// Continue a single visible opening. No page identity or reference
// continuation is supplied to this decision.
#pragma once
#include "positions.hpp"

namespace movement {
enum Method : Id {
  local,
  other,
  literal,
  first,
  second,
  third,
  any_first,
  any_second,
  any_third,
  gap,
  gap_backed,
  outside,
  swapped,
  weak,
  permute,
  end_only,
  one_after,
  two_after,
  contested,
  skip,
  weak_first,
  late_only,
  unpaired,
  methods
};
constexpr std::array names{
    "local",      "other",     "literal",    "first",     "second",
    "third",      "any_first", "any_second", "any_third", "gap",
    "gap_backed", "outside",   "swapped",    "weak",      "permute",
    "end_only",   "one_after", "two_after",  "contested", "skip",
    "weak_first", "late_only", "unpaired"};
static_assert(names.size() == methods);
struct Vote {
  Id site = 0, n = 0, support = 0, pages = 0;
  bool majority() const { return pages >= 2 && support * 2 > n; }
};
// Count each site, retaining the supporters of the winning Mass in the
// next column. No page contributes across a paragraph boundary.
struct Ballot {
  const Sources &data;
  Words points, count, order;
  std::map<std::pair<uint64_t, uint64_t>, Vote> cache;
  explicit Ballot(const Sources &d)
      : data(d), count(d.letters.size()), order(count.size()) {}
  Vote cast() {
    if (points.empty())
      return {};
    Vote result{0, Id(points.size())};
    for (Id col = 1; col <= limit; ++col) {
      Id best = 0, n = 0, at = no_word;
      for (Id p : points) {
        Id w = data.token(p, col);
        if (!count[w] || p < order[w])
          order[w] = p;
        if (++count[w] > n || (count[w] == n && order[w] < at)) {
          best = w;
          n = count[w];
          at = order[w];
        }
      }
      if (col == 1) {
        result.support = n;
        result.pages = 1;
      }
      Id stop = 0;
      for (Id p : points) {
        Id w = data.token(p, col);
        count[w] = 0;
        if (w != best)
          continue;
        // Only a threshold of two pages is required.
        if (col == 1 && stop && result.pages < 2 &&
            data.get(points[0]).page(points[0] & ~away) !=
                data.get(p).page(p & ~away))
          result.pages = 2;
        points[stop++] = p;
      }
      points.resize(stop);
      require(stop == n, "count mismatch");
      if (!best || n == 1 || col == limit) {
        result.site = at;
        return result;
      }
    }
    throw std::logic_error("no winner");
  }
  Vote read(Range a, Range b) {
    auto id = std::pair{key(a), key(b)};
    bool keep = a.size() + b.size() >= 32;
    if (keep) {
      auto i = cache.find(id);
      if (i != cache.end())
        return i->second;
    }
    points.clear();
    for (Id p : data.local.sites(a))
      points.push_back(p);
    for (Id p : data.other.sites(b))
      points.push_back(p | away);
    Vote v = cast();
    if (keep)
      cache.emplace(id, v);
    return v;
  }
};

struct Nomination {
  Range sites;
  Id pair = no_word, kept = 0, right = 0, support = 0;
  bool active() const { return pair != no_word; }
  auto rank() const {
    return std::tuple{kept, sites.size(), support, no_word - right,
                      no_word - pair};
  }
  void consider(const Nomination &v) {
    if (v.rank() > rank())
      *this = v;
  }
};
using Nominations = std::array<Nomination, methods>;

struct Receipt {
  std::array<Id, methods> origin{};
  Id width, base_count, base_support, link, kept, right, n, support, backed;
  Id gap_count, gap_support, other_pages, independent, first_link, second_link;
};
static_assert(sizeof(Receipt) == (methods + 15) * sizeof(Id));

struct Writer {
  const Sources &data;
  const Lexicon &map;
  Ballot votes;
  Writer(const Sources &d, const Lexicon &b) : data(d), map(b), votes(d) {}
  void offer(Nominations &all, Text before, Text tail, Range suffix, Id w,
             Id i) const {
    auto &e = map.links[i];
    auto r = suffix;
    auto x = trim(e.x);
    for (auto it = x.rbegin(); it != x.rend(); ++it)
      if (!data.other.extend(r, *it))
        return;
    for (auto it = before.rbegin();
         it != before.rend() && data.other.extend(r, *it); ++it) {
    }
    Id kept = r.width - x.size();
    if (kept <= tail.size() || kept < 2 || kept < w)
      return;
    Nomination trial{r, i, kept, Id(tail.size()), e.count};
    if (!e.table) {
      for (Id k = e.level; k <= 3; ++k)
        all[first + k - 1].consider(trial);
      all[end_only + tail.size()].consider(trial);
    } else if (e.table == 1)
      all[swapped].consider(trial);
    else if (e.table == 2) {
      all[weak].consider(trial);
      if (e.level == 1)
        all[weak_first].consider(trial);
    } else if (e.table == 3)
      all[permute].consider(trial);
    else
      all[skip].consider(trial);
  }
  Nominations nominate(Text prefix, Id width) const {
    Nominations result{};
    if (prefix.size() <= std::max(width, Id(2)))
      return result;
    auto r = data.other.empty();
    for (Id tail = 0; tail <= 2 && tail + 1 < prefix.size(); ++tail) {
      if (tail && !data.other.extend(r, prefix[prefix.size() - tail]))
        break;
      auto visible = prefix.first(prefix.size() - tail);
      for (Id n = 1; n <= 3 && n < visible.size() &&
                     n + std::max(width, Id(2)) <= prefix.size();
           ++n) {
        auto it = map.by_y.find(phrase(visible.last(n)));
        if (it == map.by_y.end())
          continue;
        auto left = visible.first(visible.size() - n);
        for (Id i : it->second)
          offer(result, left, prefix.last(tail), r, width, i);
      }
    }
    return result;
  }
  Vote across(Text prefix, const Nomination &n) {
    votes.points.clear();
    auto tail = prefix.last(n.right);
    auto &link = map.links[n.pair];
    Id x = trim(link.x).size(), y = trim(link.y).size();
    auto left =
        prefix.first(prefix.size() - n.right - y).last(n.kept - n.right);
    auto where = data.other.ending(left);
    require(where.width == left.size(), "lost alignment");
    auto &b = data.other;
    for (Id p : b.sites(where)) {
      if (p + x + n.right >= b.text.size())
        continue;
      bool valid = true;
      for (Id d = 1; d <= x; ++d)
        valid &= bool(data.letters[b.text[p + d]]);
      if (valid &&
          std::ranges::equal(tail, Text(b.text).subspan(p + x + 1, n.right)))
        votes.points.push_back((p + x + n.right) | away);
    }
    require(votes.points.size() >= n.sites.size(), "missing gap supporters");
    return votes.cast();
  }
  // Omit every page supporting the exchange. As a stronger intervention,
  // omit every page containing both phrases in the respective editions.
  Vote omit(const Nomination &n, bool anywhere) {
    votes.points.clear();
    auto y = trim(map.links[n.pair].y);
    for (Id p : data.other.sites(n.sites)) {
      Id page = data.other.page(p);
      if (map.witnessed(n.pair, page))
        continue;
      if (anywhere && !std::ranges::search(data.local.row(page), y).empty())
        continue;
      votes.points.push_back(p | away);
    }
    return votes.cast();
  }

  Receipt decide(Text prefix) {
    require(!prefix.empty(), "empty opening");
    auto a = data.local.ending(prefix), b = data.other.ending(prefix);
    auto l = votes.read(a, {}), r = votes.read({}, b);
    auto base = a.width > b.width   ? l
                : b.width > a.width ? r
                                    : votes.read(a, b);
    Receipt out{};
    out.origin.fill(base.site);
    out.origin[local] = l.site;
    out.origin[other] = r.site;
    out.width = std::max(a.width, b.width);
    out.base_count = base.n;
    out.base_support = base.support;
    auto proposals = nominate(prefix, out.width);
    auto &winner = proposals[third];
    out.link = winner.pair;
    out.first_link = proposals[first].pair;
    out.second_link = proposals[second].pair;
    out.kept = winner.kept;
    out.right = winner.right;
    for (Id i = first; i < methods; ++i)
      if (proposals[i].active()) {
        auto v = votes.read({}, proposals[i].sites);
        if (v.majority())
          out.origin[i] = v.site;
        if (i <= third)
          out.origin[any_first + i - first] = v.site;
        if (i != third)
          continue;
        out.n = v.n;
        out.support = v.support;
        out.backed = v.majority();
        if (!out.backed)
          continue;
        if (base.support * 2 <= base.n)
          out.origin[contested] = v.site;
        if (!proposals[first].active())
          out.origin[late_only] = v.site;
        auto loose = across(prefix, winner);
        out.gap_count = loose.n;
        out.gap_support = loose.support;
        out.origin[gap] = loose.site;
        if (loose.majority())
          out.origin[gap_backed] = loose.site;
        auto filtered = omit(winner, false), strict = omit(winner, true);
        out.other_pages = filtered.n;
        out.independent = strict.n;
        if (filtered.majority())
          out.origin[outside] = filtered.site;
        if (strict.majority())
          out.origin[unpaired] = strict.site;
      }
    return out;
  }
};
} // namespace movement
