// Completely independent of paragraph matching. Keep a literal vote
// and a column vote among all observed short descriptions.
#pragma once
#include "table.hpp"
#include <array>

namespace descriptions {
enum class State { End, Limit, Pass };
struct Written {
  Seq words;
  State state = State::Pass;
  Id donor = missing;
  Written() = default;
  Written(Seq text, Id page, State s = State::End)
      : words(std::move(text)), state(s), donor(page) {}
};
struct Direct {
  Written largest, column;
  Id width = 0;
  bool initial = false;
};

// Sorted sites share all preceding columns. Every site with the winning
// spelling survives, with ties resolved by the earliest source location.
inline Span vote_column(Span sites, Span text, Id k) {
  size_t i = 0, begin = 0, n = 0;
  Id first = missing;
  while (i < sites.size()) {
    size_t stop = i + 1;
    Id start = sites[i];
    while (stop < sites.size() && text[sites[stop] + k] == text[sites[i] + k]) {
      start = std::min(start, sites[stop]);
      ++stop;
    }
    if (stop - i > n || (stop - i == n && start < first)) {
      n = stop - i;
      begin = i;
      first = start;
    }
    i = stop;
  }
  return sites.subspan(begin, n);
}

class Literal {
  const Data &data;
  std::map<Seq, Direct> start_cache, inside_cache;
  Direct count(Span sites, Span prefix, bool initial) {
    Span t = data.short_row.text;
    Direct out;
    Id k = prefix.size();
    if (sites.empty())
      return out;
    auto &cache = initial ? start_cache : inside_cache;
    bool reuse = sites.size() >= 64 && k <= 64;
    Seq key;
    if (reuse) {
      key = copy(prefix);
      auto at = cache.find(key);
      if (at != cache.end())
        return at->second;
    }
    out.width = k;
    out.initial = initial;
    size_t best = 0;
    Id p = missing;
    for (size_t i = 0; i < sites.size();) {
      size_t stop = i + 1;
      auto first = rest(t, sites[i] + k);
      while (stop < sites.size() && same(rest(t, sites[stop] + k), first))
        ++stop;
      if (stop - i > best || (stop - i == best && sites[i] < p)) {
        p = sites[i];
        best = stop - i;
      }
      i = stop;
    }
    out.largest = {copy(rest(t, p + k)), data.short_row.rows.row_at(p)};
    for (Id pos = k; sites.size() > 1; ++pos) {
      sites = vote_column(sites, t, pos);
      if (!t[sites.front() + pos])
        break;
    }
    Id q = sites.front();
    out.column = {copy(rest(t, q + k)), data.short_row.rows.row_at(q)};
    if (reuse)
      cache.emplace(std::move(key), out);
    return out;
  }

public:
  explicit Literal(const Data &d) : data(d) {}
  Direct ask(Span prefix) {
    Span t = data.short_row.text;
    Span group = data.initial.view();
    for (Id k = 0; k < prefix.size() && !group.empty(); ++k)
      group = matching(group, t, k, prefix[k]);
    if (!group.empty())
      return count(group, prefix, true);
    for (Id i = 0; i < prefix.size(); ++i) {
      auto ending = prefix.subspan(i);
      auto [width, hits] = data.short_row.match(ending);
      if (width == ending.size())
        return count(hits, ending, false);
    }
    return {};
  }
  std::array<Written, 2> present(Span prompt, Span prefix) const {
    Span t = data.short_row.text;
    std::array<Written, 2> best;
    std::array<std::array<Id, 3>, 2> ranks{};
    for (Id i = 0; i < prompt.size(); ++i) {
      Span group = data.initial.view();
      for (Id k = 0; i + k < prompt.size(); ++k) {
        Id w = prompt[i + k];
        if (k < prefix.size() && w != prefix[k])
          break;
        group = matching(group, t, k, w);
        if (group.empty())
          break;
        if (k + 1 < prefix.size() || t[group.front() + k + 1])
          continue;
        auto ends = matching(group, t, k + 1, 0);
        Id p = ends.front(), length = k + 1, n = ends.size();
        for (Id j = 0; j < 2; ++j) {
          std::array<Id, 3> rank{j == 0 ? length : n, j == 0 ? n : length,
                                 missing - p};
          if (rank > ranks[j]) {
            ranks[j] = rank;
            best[j] = {
                copy(prompt.subspan(i + prefix.size(), length - prefix.size())),
                data.short_row.rows.row_at(p)};
          }
        }
      }
    }
    return best;
  }
};
} // namespace descriptions
