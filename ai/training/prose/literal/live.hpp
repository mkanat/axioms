// Persistent reader with an optional exact training-only index.
#pragma once
#include "catalog.hpp"
#include "query.hpp"
#include <memory>

namespace literal::live {
class Indexed {
  struct Counted {
    Evidence evidence;
    check::Tie order;
    Alternative shorter;
  };
  struct Site {
    Id pos, width;
  };
  struct Chosen {
    Id node = 0, width = 0;
  };
  struct Top {
    std::array<Id, 3> best{};
    void add(Id n) {
      for (auto &x : best)
        if (n > x)
          std::swap(n, x);
    }
  };
  using Matches = std::array<Chosen, 4>;
  Training train;
  Catalog db;
  check::Recount vote;
  size_t limit;
  std::map<std::vector<Id>, Counted> saved;
  std::vector<Site> small;

  Matches search(View prefix) {
    Matches use{};
    small.clear();
    Id node = 0;
    for (Id d = 1; d <= prefix.size(); ++d) {
      Id token = prefix[prefix.size() - d], next = db.table.next(node, token);
      if (!next) {
        auto sites = db.table.rest(node, token);
        if (sites.empty())
          break;
        // Below the common-ending threshold, every matching training site
        // is inspected. Restore physical order for per-page maxima.
        for (Id p : sites) {
          Id width = d;
          while (width < prefix.size() &&
                 train.text[p - width] == prefix[prefix.size() - 1 - width])
            ++width;
          small.push_back({p, width});
        }
        std::ranges::sort(small, {}, &Site::pos);
        Id page = UINT32_MAX, maximum = 0;
        Top articles, occurrences;
        for (auto [p, width] : small) {
          Id current = train.pages.at(p);
          if (page != current) {
            articles.add(maximum);
            page = current;
            maximum = 0;
          }
          maximum = std::max(maximum, width);
          occurrences.add(width);
        }
        articles.add(maximum);
        std::array<Id, 4> widths{articles.best[0], articles.best[2],
                                 articles.best[1], occurrences.best[2]};
        for (Id j = 0; j < use.size(); ++j)
          if (widths[j])
            use[j] = {0, widths[j]};
        break;
      }
      node = next;
      const auto &c = db.table.entries[node].choice;
      use[0] = {node, d};
      if (c.pages >= 3)
        use[1] = use[0];
      if (c.pages >= 2)
        use[2] = use[0];
      if (c.sites >= 3)
        use[3] = use[0];
    }
    return use;
  }

  Counted query(View prefix, Chosen choice) {
    if (!choice.width)
      return {};
    if (choice.node) {
      auto &e = db.table.entries[choice.node];
      Counted found{{e.choice, {}}, e.order, e.shorter};
      if (e.choice.compact()) {
        auto sites = db.table.sites(choice.node);
        auto &w = found.evidence.witnesses;
        w.assign(sites.begin(), sites.end());
        std::sort(w.begin(), w.end());
      }
      return found;
    }
    bool reuse = limit && choice.width <= witness_limit;
    std::vector<Id> key;
    if (reuse) {
      auto suffix = prefix.last(choice.width);
      key.assign(suffix.begin(), suffix.end());
      auto i = saved.find(key);
      if (i != saved.end())
        return i->second;
    }
    std::vector<Id> posts;
    for (auto site : small)
      if (site.width >= choice.width)
        posts.push_back(site.pos);
    auto [c, r] = vote.vote(posts, choice.width);
    Counted found{{c, {}}, r, db.table.ties_at(posts, c)};
    if (c.compact())
      found.evidence.witnesses = std::move(posts);
    if (reuse && saved.size() < limit)
      saved.emplace(std::move(key), found);
    return found;
  }

public:
  explicit Indexed(const Path &root, size_t maximum)
      : train(root / "links" / "index", root / "prose" / "train" / "pages"),
        db(root / "prose" / "literal" / "catalog", train), vote(train),
        limit(maximum) {}

  Completion ask(View prefix) {
    if (prefix.empty())
      return {};
    if (prefix.size() >= UINT32_MAX ||
        std::ranges::find(prefix, 0) != prefix.end())
      throw std::invalid_argument("Give one prefix without End");
    auto use = search(prefix);
    std::array<Counted, 4> out;
    for (Id i = 0; i < use.size(); ++i) {
      Id j = 0;
      while (j < i && use[j].width != use[i].width)
        ++j;
      out[i] = j < i ? out[j] : query(prefix, use[i]);
    }
    auto &a = out[0], &b = out[1];
    check::Extra e{a.order, b.order, check::Pair(out[2].evidence.record),
                   check::Pair(out[3].evidence.record)};
    auto origins = study::select(a.evidence.record, b.evidence.record, e,
                                 {a.shorter, b.shorter});
    return {std::move(a.evidence), std::move(b.evidence), origins};
  }

  std::vector<Id> words(Id p) const {
    if (!p)
      return {};
    if (p >= train.text.size() || !train.text[p])
      throw std::out_of_range("Unknown training origin");
    std::vector<Id> words;
    for (Id d = 1; d <= horizon; ++d) {
      if (Id t = train.text[p + d]; t)
        words.push_back(t);
      else {
        words.push_back(0);
        break;
      }
    }
    return words;
  }
};

class Continuations {
  std::unique_ptr<Indexed> indexed;
  std::unique_ptr<::literal::Continuations> plain;

public:
  explicit Continuations(const Path &base, size_t cached_endings = 16384) {
    if (std::filesystem::exists(base / "prose" / "literal" / "catalog" /
                                "info"))
      indexed = std::make_unique<Indexed>(base, cached_endings);
    else
      plain = std::make_unique<::literal::Continuations>(base, cached_endings);
  }
  bool accelerated() const { return bool(indexed); }
  Completion ask(View prefix) {
    return indexed ? indexed->ask(prefix) : plain->ask(prefix);
  }
  std::vector<Id> words(Id p) const {
    return indexed ? indexed->words(p) : plain->words(p);
  }
};
} // namespace literal::live
