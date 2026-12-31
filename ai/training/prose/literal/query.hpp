// Persistent, prefix-only interface. Uses no held-out tables or request IDs.
#pragma once
#include "choose.hpp"
#include <cstring>
#include <map>

namespace literal {
struct Evidence {
  Reply record;
  std::vector<Id> witnesses;
};

struct Completion {
  Evidence one, three;
  study::Choices origins{};
};

class Continuations {
  struct Match {
    Id width = 0;
    View posts{};
  };
  struct Three {
    std::array<Id, 3> widths{};
    void consider(Id x) {
      for (auto &w : widths)
        if (x > w)
          std::swap(x, w);
    }
  };
  struct Counted {
    Evidence evidence;
    check::Tie order;
    ties::Alternative shorter;
  };
  Training train;
  check::Recount voter;
  std::map<std::vector<Id>, Counted> cache;
  size_t limit;

  // Keep the greatest width for one page, three pages, two pages and
  // three occurrences. All final triples are in physical training order.
  std::array<Match, 4> search(View prefix) const {
    std::array<Match, 4> out{};
    View at = train.occurrences(prefix.back());
    for (Id width = 1; width <= std::min<size_t>(3, prefix.size()); ++width) {
      if (width > 1)
        at = View(std::ranges::equal_range(
            at, prefix[prefix.size() - width], {},
            [&](Id p) { return train.text[p + 1 - width]; }));
      if (at.empty())
        break;
      if (width < 3) {
        out[0] = {width, at};
        if (at.size() >= 3)
          out[3] = out[0];
        if (train.pages.three(at))
          out[1] = out[2] = out[0];
        else if (std::ranges::any_of(at, [&](Id p) {
                   return train.pages.at(p) != train.pages.at(at.front());
                 }))
          out[2] = out[0];
        continue;
      }
      Three articles, sites;
      Id previous = UINT32_MAX, greatest = 0;
      for (Id p : at) {
        Id page = train.pages.at(p), extent = width;
        if (page != previous) {
          articles.consider(greatest);
          previous = page;
          greatest = 0;
        }
        while (extent < prefix.size() &&
               train.text[p - extent] == prefix[prefix.size() - 1 - extent])
          ++extent;
        sites.consider(extent);
        greatest = std::max(greatest, extent);
      }
      articles.consider(greatest);
      std::array<Id, 4> sizes{articles.widths[0], articles.widths[2],
                              articles.widths[1], sites.widths[2]};
      for (Id j = 0; j < sizes.size(); ++j)
        if (sizes[j])
          out[j] = {sizes[j], at};
    }
    return out;
  }

  Counted resolve(View prefix, Match m) {
    if (!m.width)
      return {};
    View key = prefix.last(m.width);
    // This limit controls reuse only. A longer ending is still counted
    // fully, as is every site beyond the witness-list cap.
    bool reusable = limit && m.width <= witness_limit;
    std::vector<Id> signature;
    if (reusable) {
      signature.assign(key.begin(), key.end());
      auto it = cache.find(signature);
      if (it != cache.end())
        return it->second;
    }
    std::vector<Id> narrowed;
    if (m.width > 3) {
      for (Id p : m.posts)
        if (p > m.width && !std::memcmp(train.text.data() + p + 1 - m.width,
                                        key.data(), key.size_bytes()))
          narrowed.push_back(p);
      m.posts = narrowed;
    }
    auto [c, order] = voter.vote(m.posts, m.width);
    Counted out{{c, {}}, order, {c.whole, c.column, c.whole}};
    if (c.compact())
      out.evidence.witnesses.assign(m.posts.begin(), m.posts.end());
    if (c.width >= 2 && (c.flags & 5)) {
      ties::Fewer groups(train);
      groups.collect(c, m.posts);
      groups.count(prefix.back());
      auto a = groups.best(c, 0, groups.size());
      a.column = ties::finish(train.text, m.posts, c, a.column);
      out.shorter = a;
    }
    if (reusable && cache.size() < limit)
      cache.emplace(std::move(signature), out);
    return out;
  }

public:
  explicit Continuations(const Path &base, size_t cached_endings = 16384)
      : train(base / "links" / "index", base / "prose" / "train" / "pages"),
        voter(train), limit(cached_endings) {}

  Completion ask(View prefix) {
    if (prefix.empty())
      return {};
    if (prefix.size() >= UINT32_MAX ||
        std::ranges::find(prefix, 0) != prefix.end())
      throw std::invalid_argument("Give one prefix without End");
    auto matched = search(prefix);
    std::array<Counted, 4> out;
    for (Id i = 0; i < out.size(); ++i) {
      Id j = 0;
      while (j < i && matched[j].width != matched[i].width)
        ++j;
      out[i] = j < i ? out[j] : resolve(prefix, matched[i]);
    }
    auto &a = out[0], &b = out[1];
    check::Extra e{a.order, b.order, check::Pair(out[2].evidence.record),
                   check::Pair(out[3].evidence.record)};
    auto ids = study::select(a.evidence.record, b.evidence.record, e,
                             {a.shorter, b.shorter});
    return {std::move(a.evidence), std::move(b.evidence), ids};
  }

  std::vector<Id> words(Id origin) const {
    if (!origin)
      return {};
    if (origin >= train.text.size() || !train.text[origin])
      throw std::out_of_range("Unknown training origin");
    std::vector<Id> reply;
    for (Id j = 1; j <= horizon; ++j) {
      Id x = train.text[origin + j];
      reply.push_back(x);
      if (!x)
        break;
    }
    return reply;
  }
};
} // namespace literal
