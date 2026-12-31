// Tally repeated placements in article order. Keep the full displacement
// witnessing the strongest alignment so a later reader can replay it.
#pragma once
#include "rows.hpp"
namespace roles {
struct Summary {
  Elected record;
  Id positions;
  Id articles_at_shape;
};
struct Counter {
  std::array<Id, shapes> previous{}, pages{}, origins{};
  std::vector<std::pair<Id, Id>> observed;
  Summary count(std::span<const Hit> group) {
    Id n = 0, last = none;
    previous.fill(none);
    pages.fill(0);
    origins.fill(0);
    observed.clear();
    for (auto &h : group) {
      if (last != h.page) {
        last = h.page;
        ++n;
      }
      if (previous[h.shape] != h.page) {
        previous[h.shape] = h.page;
        ++pages[h.shape];
      }
      observed.push_back({h.anchor, h.shape});
    }
    std::ranges::sort(observed);
    auto stop = std::unique(observed.begin(), observed.end());
    Id different = 0;
    last = none;
    for (auto it = observed.begin(); it != stop; ++it) {
      auto [w, k] = *it;
      if (last != w) {
        last = w;
        ++different;
      }
      ++origins[k];
    }
    Id shape = 0, count = 0;
    for (Id k = 0; k < shapes; ++k) {
      count += pages[k] > 0;
      // Exact ties retain the first signed shape, without changing the rank.
      if (std::pair{origins[k], pages[k]} >
          std::pair{origins[shape], pages[shape]})
        shape = k;
    }
    return {{group[0].pair, n, different, origins[shape], shape},
            count,
            pages[shape]};
  }
};
struct Exposure {
  Id x, y, both;
};
enum class Rule {
  ordered,
  varied,
  articles,
  same,
  both,
  fraction,
  joined,
  anywhere
};
inline std::array<Id, 3> rank(const Summary &s, Rule rule) {
  auto &a = s.record;
  if (rule == Rule::ordered)
    return {a.maximum, a.origins, a.pages};
  if (rule == Rule::varied)
    return {a.origins, a.pages, 0};
  if (rule == Rule::articles)
    return {a.pages, 0, 0};
  if (rule == Rule::same)
    return {s.articles_at_shape, a.pages, 0};
  return {a.pages, a.origins, a.maximum};
}
inline Rule parse(std::string mode) {
  if (mode == "fraction")
    return Rule::fraction;
  if (mode == "joined")
    return Rule::joined;
  if (mode == "anywhere")
    return Rule::anywhere;
  if (mode == "ordered")
    return Rule::ordered;
  if (mode == "varied")
    return Rule::varied;
  if (mode == "articles")
    return Rule::articles;
  if (mode == "same")
    return Rule::same;
  if (mode == "both")
    return Rule::both;
  throw std::runtime_error("Unknown election rule");
}
struct Votes {
  std::vector<Summary> candidates;
  std::vector<Id> indices;
  std::vector<Exposure> compared;
  void load(Path path) {
    compared = read<Exposure>(path);
    require(compared.size() == candidates.size(), "Wrong count file");
    for (size_t i = 0; i < compared.size(); ++i) {
      auto c = compared[i];
      if (c.both < candidates[i].record.pages || c.both > std::min(c.x, c.y))
        throw std::runtime_error("Invalid article counts");
    }
  }
  auto order(Rule rule, Id i, Id j) const {
    const auto &a = candidates[i], &b = candidates[j];
    auto weighted = [&](Id p, Id q) {
      auto &s = compared.at(p), &t = compared.at(q);
      auto &r = candidates[p];
      Id numerator = rule == Rule::fraction
                         ? r.articles_at_shape
                         : (rule == Rule::joined ? r.record.pages : s.both);
      return uint64_t(numerator) * (t.x + t.y);
    };
    if (rule == Rule::fraction || rule == Rule::joined ||
        rule == Rule::anywhere) {
      auto rel = weighted(i, j) <=> weighted(j, i);
      if (rel != 0 || rule == Rule::anywhere)
        return rel;
      return rank(a, Rule::ordered) <=> rank(b, Rule::ordered);
    }
    return rank(a, rule) <=> rank(b, rule);
  }
  std::vector<uint8_t> wins;
  explicit Votes(const Path &path)
      : candidates(read<Summary>(path)), indices(candidates.size()),
        wins(candidates.size()) {
    for (Id i = 0; i < indices.size(); ++i)
      indices[i] = i;
  }
  using Key = std::pair<Phrase, Id>;
  Key key(Id i, bool left) const {
    const auto &p = candidates[i].record.pair;
    return left ? Key{p.x, width(p.y)} : Key{p.y, width(p.x)};
  }
  void compare(Rule rule, bool left) {
    std::sort(indices.begin(), indices.end(),
              [&](Id i, Id j) { return key(i, left) < key(j, left); });
    size_t begin = 0;
    while (begin < indices.size()) {
      auto best = indices[begin];
      auto current = key(best, left);
      size_t stop = begin + 1;
      bool tie = false;
      for (; stop < indices.size() && key(indices[stop], left) == current;
           ++stop) {
        auto i = indices[stop];
        auto rel = order(rule, i, best);
        if (rel > 0) {
          best = i;
          tie = false;
        } else if (rel == 0)
          tie = true;
      }
      if (!tie)
        wins[best] |= left ? 1 : 2;
      begin = stop;
    }
  }
  void select(Rule rule, const Path &output, Id minimum, Id across, Id at,
              bool reverse) {
    compare(rule, true);
    if (reverse)
      compare(rule, false);
    std::ofstream out(output, std::ios::binary);
    uint64_t elected = 0, granted = 0;
    for (size_t i = 0; i < wins.size(); ++i)
      if (wins[i] == (reverse ? 3 : 1)) {
        ++elected;
        auto &c = candidates[i].record;
        if (c.pages >= minimum && c.origins >= across &&
            std::min(c.maximum, candidates[i].articles_at_shape) >= at) {
          append(out, c);
          ++granted;
        }
      }
    out.close();
    require(!!out, "Cannot write election");
    std::cout << candidates.size() << " pairs seen twice or more, " << elected
              << " unique winners, " << granted << " qualify\n";
  }
};
} // namespace roles
