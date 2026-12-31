// Literal controls have no short row. Count all matching prose occurrences.
#pragma once
#include "aligned.hpp"

namespace expand {
inline Reply excerpt(Span t, Id p) {
  if (!(p < t.size()))
    throw std::runtime_error("Invalid training origin");
  Reply reply{};
  for (Id j = 0; j < horizon; ++j) {
    if (!(p + j < t.size()))
      throw std::runtime_error("Unterminated row");
    reply[j] = t[p + j];
    if (!reply[j])
      break;
  }
  return reply;
}
struct Written {
  ReplyFrom whole, column;
};
class Prose {
  const Texts &data;
  std::map<Id, Written> fallback;
  std::map<std::pair<Id, Id>, Written> common;
  Written count(Span sites, Id width) const {
    // The sites are in order by the following six Masses, with End
    // terminating the comparison. Resolve ties by physical training order.
    auto t = data.prose.text;
    if (sites.empty())
      return {};
    auto winning = [&](Span hits, Id k, bool whole, ReplyFrom &dest) {
      Id prior = 0, best = 0, first = missing, which = 0, ties = 0;
      while (prior < hits.size()) {
        Id j = prior + 1, earliest = hits[prior];
        auto value = t[earliest + width + k];
        auto all = [&](Id p) { return excerpt(t, p + width); };
        while (j < hits.size() && t[hits[j] + width + k] == value &&
               (!whole || all(hits[j]) == all(earliest))) {
          earliest = std::min(earliest, hits[j]);
          ++j;
        }
        if (j - prior >= best) {
          ties = (j - prior == best);
          if (!ties || earliest < first) {
            best = j - prior;
            which = prior;
            first = earliest;
          }
        }
        prior = j;
      }
      Id p = first + width;
      Id page = data.owners.at(p);
      auto &rows = data.prose.rows;
      require(rows.starts[page] <= p && p < rows.starts[page + 1],
              "Missing literal donor");
      dest.plan = {{page}, p - rows.starts[page], literal};
      dest.suffix = width;
      dest.sites = sites.size();
      if (!k)
        dest.votes = best;
      dest.tied |= ties;
      return hits.subspan(which, best);
    };
    Written result;
    winning(sites, 0, true, result.whole);
    auto remaining = sites;
    for (Id k = 0; k < horizon; ++k) {
      remaining = winning(remaining, k, false, result.column);
      if (remaining.size() == 1 || !t[remaining[0] + width + k])
        break;
    }
    return result;
  }

public:
  explicit Prose(const Texts &t) : data(t) {}
  Written position(Id k) {
    if (auto it = fallback.find(k); it != fallback.end())
      return it->second;
    Seq sites;
    auto &p = data.prose.rows;
    auto text = p.words.view();
    for (Id r = 0; r < p.rows(); ++r)
      if (p.starts[r] + 1 < p.starts[r + 1] &&
          p.starts[r] + k < p.starts[r + 1])
        sites.push_back(p.starts[r] + k);
    std::ranges::sort(sites, {}, [&](Id i) { return excerpt(text, i); });
    return fallback[k] = count(sites, 0);
  }
  Written write(Span opening) {
    Id k = opening.size();
    for (Id w = std::min(k, Id(limit - horizon)); w; --w) {
      auto a = data.prose.match(opening.last(w));
      if (a.width != w)
        continue;
      if (a.hits.size() < 1024)
        return count(a.hits, w);
      // Cache only popular ranges. A contained occurrence defines the
      // same set at a fixed width even if a longer match changes elsewhere.
      auto key = std::pair{a.hits[0], w};
      if (auto it = common.find(key); it != common.end())
        return it->second;
      return common[key] = count(a.hits, w);
    }
    if (k > 8)
      return {};
    return position(k);
  }
};
} // namespace expand
