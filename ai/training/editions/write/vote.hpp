#pragma once
#include "align.hpp"
#include <array>

using Columns = std::array<Id, 3 * WIDE>;

enum class Origin { Target, Source, Joint };
enum class Choice { Frequent, Single, Consistent };

struct Site {
  int row;
  Segment z;
  int number;
};

struct Offer {
  int take = 1;
  Text words;
  auto operator<=>(const Offer &) const = default;
};

struct Vote {
  Offer proposal;
  int n = 0, sites = 0, depth = 0;
  int witness = -1;
  bool tied = false;
  bool valid() const { return n > 0; }
};

inline Id before(Line a, int i) { return i >= 0 ? a[i] : i == -1 ? START : -1; }

inline Columns columns(Line a, Line b, At p, Origin use) {
  // Alternate the forward source positions with the preceding positions
  // of the target, the source, or both. Padding permits one side to end.
  Columns k{};
  int c = 0;
  for (int u = 0; u < WIDE; ++u) {
    k[c++] = p.x + u < int(a.size()) ? a[p.x + u] : -1;
    if (use != Origin::Source)
      k[c++] = before(b, p.y - u - 1);
    if (use != Origin::Target)
      k[c++] = before(a, p.x - u - 1);
  }
  return k;
}

struct Observation {
  Columns key;
  Site site;
};

struct Entry {
  int n = 0, first = -1;
  void add(int i, int count) {
    if (!n || i < first)
      first = i;
    n += count;
  }
};

struct Tallies {
  std::map<Offer, Entry> offered;
  int n = 0;
  void enter(int i, Offer answer, int count = 1) {
    offered[std::move(answer)].add(i, count);
    n += count;
  }

  Vote best(int d, Choice rule) const {
    Vote winner{};
    winner.sites = n;
    winner.depth = d;
    for (auto &[proposal, record] : offered) {
      if (record.n < winner.n)
        continue;
      winner.tied = winner.n == record.n;
      if (winner.tied && winner.witness < record.first)
        continue;
      winner.proposal = proposal;
      winner.n = record.n;
      winner.witness = record.first;
    }
    if (rule == Choice::Consistent && (winner.tied || winner.n < 2))
      return {};
    return winner;
  }
};

// Large ranges may contain thousands of identical substitutions. Keep
// one set of counts per source Collection. A query can match at most six
// such Collections. The offer width makes the corresponding votes disjoint.
struct Repeated {
  struct Same {
    Vote best;
    std::map<Id, std::vector<std::pair<Offer, Entry>>> by_first;
  };
  std::map<Text, Same> joined;
  Repeated(const Corpus &rows, std::span<const Observation> range) {
    std::map<Text, Tallies> all;
    for (auto &o : range) {
      auto s = o.site;
      auto &r = rows[s.row];
      all[copy_part(s.z.left(r.a))].enter(
          s.number, {s.z.width(), copy_part(s.z.right(r.b))});
    }
    for (auto &[x, counts] : all) {
      auto &group = joined[x];
      group.best = counts.best(0, Choice::Frequent);
      for (auto &[offer, record] : counts.offered)
        group.by_first[offer.words.front()].emplace_back(offer, record);
    }
  }
  Vote best(Line right, Line seen, int depth, Choice rule) const {
    Text x;
    Tallies smaller;
    Vote top;
    int sites = 0;
    for (int j = 0; j < WIDE && j < int(right.size()); ++j) {
      x.push_back(right[j]);
      auto p = joined.find(x);
      if (p == joined.end())
        continue;
      if (!seen.empty()) {
        auto f = p->second.by_first.find(seen.front());
        if (f == p->second.by_first.end())
          continue;
        for (auto &[offer, e] : f->second) {
          auto k = std::min(offer.words.size(), seen.size());
          if (std::equal(offer.words.begin(), offer.words.begin() + k,
                         seen.begin()))
            smaller.enter(e.first, offer, e.n);
        }
      } else {
        auto &v = p->second.best;
        sites += v.sites;
        if (v.n > top.n)
          top = v;
        else if (v.n == top.n) {
          if (v.witness < top.witness)
            top = v;
          top.tied = true;
        }
      }
    }
    if (!seen.empty())
      return smaller.best(depth, rule);
    if (rule == Choice::Consistent && (top.tied || top.n < 2))
      return {};
    top.sites = sites;
    top.depth = depth;
    return top;
  }
};

struct PositionTable {
  const Corpus &rows;
  Origin use;
  std::vector<Observation> records;
  std::vector<Site> sites;

  PositionTable(const Corpus &train, const Partition &table, Origin origin)
      : rows(train), use(origin) {
    for (int r = 0; r < int(train.size()); ++r) {
      auto &a = train[r].a;
      auto &b = train[r].b;
      auto &parts = table.at(r);
      for (int m = 1; m < int(parts.size()); ++m) {
        Segment z{parts[m - 1], parts[m]};
        if (!z.both())
          throw std::runtime_error("A pair must advance both sides");
        if (z.width() > WIDE || z.height() > WIDE)
          continue;
        sites.push_back({r, z, int(sites.size())});
        records.push_back({columns(a, b, z.first, use), sites.back()});
      }
    }
    std::ranges::sort(records, {}, [](const Observation &x) {
      return std::tuple(x.key, x.site.row, x.site.z.first);
    });
  }

  using Bounds = std::pair<int, int>;
  mutable std::map<Bounds, Repeated> shared;
  Bounds restrict_to(Bounds r, int d, Id w) const {
    auto first = records.begin() + r.first;
    auto stop = records.begin() + r.second;
    auto found = std::ranges::equal_range(first, stop, w, {},
                                          [d](auto &e) { return e.key[d]; });
    return {int(found.begin() - records.begin()),
            int(found.end() - records.begin())};
  }

  Vote decide(Line a, Line b, At p, Choice rule) const {
    if (p.x >= int(a.size()) || p.y > int(b.size()))
      throw std::runtime_error("Position outside an observed row");
    const auto wanted = columns(a, b, p, use);
    const int minimum = rule == Choice::Single ? 1 : 2;
    std::array<Bounds, 3 * WIDE + 1> ranges;
    ranges[0] = {0, int(records.size())};
    int d = 0;
    while (d < (use == Origin::Joint ? 3 : 2) * WIDE) {
      auto smaller = restrict_to(ranges[d], d, wanted[d]);
      if (smaller.second - smaller.first < minimum)
        break;
      ranges[++d] = smaller;
    }
    const int limit = d;
    const auto right = a.subspan(p.x);
    const auto seen = b.subspan(p.y);
    for (; d > 0; --d) {
      if (d < limit && ranges[d] == ranges[d + 1])
        continue;
      auto [start, stop] = ranges[d];
      if (stop - start >= 48) {
        auto range = std::span(records).subspan(start, stop - start);
        auto p = shared.try_emplace(ranges[d], rows, range).first;
        auto v = p->second.best(right, seen, d, rule);
        if (v.valid() && v.sites >= minimum)
          return v;
        continue;
      }
      Tallies counts;
      for (int i = start; i < stop; ++i) {
        auto site = records[i].site;
        auto &pair = rows[site.row];
        auto x = site.z.left(pair.a);
        auto y = site.z.right(pair.b);
        if (!starts(right, x))
          continue;
        auto k = std::min(y.size(), seen.size());
        if (!std::equal(y.begin(), y.begin() + k, seen.begin()))
          continue;
        counts.enter(site.number, {site.z.width(), copy_part(y)});
      }
      if (counts.n >= minimum) {
        auto result = counts.best(d, rule);
        if (result.valid())
          return result;
      }
    }
    return {};
  }
};
