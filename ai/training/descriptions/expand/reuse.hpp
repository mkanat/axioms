// Reuse only repeated exact description alignments at a fixed cut. A
// supporting row at suffix width w must contain every word in that
// suffix somewhere in its admissible prose window.
#pragma once
#include "vote.hpp"

namespace expand {
class Repeated {
  struct Occurrence {
    Id token, page;
    auto operator<=>(const Occurrence &) const = default;
  };
  std::vector<Occurrence> entries;
  auto pages(Id token) const {
    return std::ranges::equal_range(entries, token, {}, &Occurrence::token);
  }

  Pair ballot(const Texts &data, Span opening, Pool &pool) const {
    // First eliminate witnesses by a necessary condition. If the rarest
    // Mass in the remaining suffix occurs at -i, no omitted page could
    // match more than i positions. Reopen a shorter question if necessary.
    Id k = opening.size();
    for (Id start = 0; start < k;) {
      Id least = k - 1;
      auto hits = pages(opening[least]);
      for (Id i = start; i < k - 1; ++i) {
        auto next = pages(opening[i]);
        if (next.size() < hits.size()) {
          least = i;
          hits = next;
        }
      }
      pool.clear();
      for (auto hit : hits)
        pool.add(align(opening, data.row(hit.page), {hit.page}, literal));
      if (pool.best.suffix >= k - least)
        return pool.choose(data);
      start = least + 1;
    }
    // At zero suffix, the only legal cut is k. Every positive matching
    // column appears among these postings. Keep just the earliest such
    // posting per row. Without one, all rows eligible at k were tied.
    pool.clear();
    for (Id i = 0; i + 1 < k; ++i)
      for (auto hit : pages(opening[i])) {
        auto text = data.row(hit.page);
        if (text.size() < k || text[i] != opening[i])
          continue;
        Id j = 0;
        while (j < i && text[j] != opening[j])
          ++j;
        if (j == i)
          pool.add(align(opening, text, {hit.page}, literal));
      }
    return pool.empty() ? same.description : pool.choose(data);
  }
  Tallies same;

public:
  Repeated(const Texts &data, Id k, std::span<const Change> choices,
           const Tallies &from)
      : same(from) {
    require(!k || from.exact,
            "Reuse by positions requires an exact description");
    if (k) {
      entries.reserve(choices.size() * (k + 8));
      for (auto d : choices) {
        auto words = data.row(d.page);
        for (Id position = 0; position < words.size() && position < k + 8;
             ++position)
          entries.push_back({words[position], d.page});
      }
      std::ranges::sort(entries);
      auto tail = std::ranges::unique(entries);
      entries.erase(tail.begin(), tail.end());
    }
  }
  Tallies replay(const Texts &data, Span opening, Pool &pool) const {
    auto out = same;
    if (!opening.empty())
      out.aligned = out.forward = out.reciprocal = ballot(data, opening, pool);
    return out;
  }
};

class Lookup {
  const Texts &data;
  Descriptions search;
  Paired compare;
  std::map<std::pair<Id, Seq>, Repeated> known;
  Pool pool;
  uint64_t length = 0;
  bool mask;
  Id threshold;

public:
  Lookup(const Texts &t, bool masked, Id minimum = 1024)
      : data(t), search(t), compare(t), mask(masked), threshold(minimum) {}
  Tallies count(const Request &q) {
    Id k = q.opening.size();
    auto key = std::pair{k, q.description};
    auto it = known.find(key);
    if (it != known.end())
      return it->second.replay(data, q.opening, pool);
    auto sites = search.find(q.description, mask);
    auto result = compare.tally(q, sites);
    if ((!k || result.exact) && result.eligible >= threshold && k <= 8 &&
        length + (k + 8) * sites.size() < 35000000) {
      known.try_emplace(key, data, k, sites, result);
      if (k)
        length += (k + 8) * sites.size();
    }
    return result;
  }
};
} // namespace expand
