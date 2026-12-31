// A live reader for the three isolated comparisons here. No test mappings,
// request IDs, article history or earlier author answers are available.
#pragma once
#include "../../literal/catalog.hpp"
#include "../exchange/transfer.hpp"
#include "../gap/select.hpp"

namespace reapply {
using namespace prose;
enum Kind {
  one_whole,
  one_column,
  gap_whole,
  gap_column,
  move_whole,
  move_column,
  methods
};
constexpr std::array labels{"one_whole",  "one_column", "gap_whole",
                            "gap_column", "move_whole", "move_column"};
static_assert(methods == labels.size());
using Variants = std::array<Reply, methods>;

struct Council {
  Literal one{};
  gap::Decision gap{};
  placement::Results marked;
  Variants choices{};

  const std::optional<placement::Record> &move(bool column) const {
    return column ? marked.column : marked.whole;
  }
};

class Reader {
  literal::Training train;
  literal::live::Catalog catalog;
  gap::Access index;
  gap::Search search;
  gap::Voter count;
  gap::Election sites;
  placement::Vote transfer;

  Literal literal(Span prompt) {
    auto &table = catalog.table;
    Id node = 0;
    for (Id d = 1; d <= prompt.size(); ++d) {
      Id word = prompt[prompt.size() - d];
      Id next = table.next(node, word);
      if (next) {
        node = next;
        continue;
      }
      auto posts = table.rest(node, word);
      if (posts.empty())
        break;
      sites.clear();
      for (Id p : posts) {
        Id n = d;
        while (n < prompt.size() &&
               train.text[p - n] == prompt[prompt.size() - n - 1])
          ++n;
        sites.consider({p, n, 0}, false);
      }
      std::ranges::sort(sites.sites, {}, &gap::Site::p);
      Id previous = missing, pages = 0;
      for (auto &s : sites.sites) {
        Id current = train.pages.at(s.p);
        pages += current != previous;
        previous = current;
      }
      auto c = count.count(train.text, sites);
      return {c.length, c.n,      pages,         c.whole,
              c.votes,  c.column, c.first_votes, c.flags};
    }
    return std::bit_cast<Literal>(table.entries[node].choice);
  }

  void inspect(Span prompt, Council &c) {
    Id n = prompt.size(), w = c.one.width;
    if (w + 2 > std::min(n, gap::longest))
      return;
    gap::Recent recent;
    for (Id i = n - std::min(n, gap::longest); i < n; ++i)
      recent.add(index.ending(prompt.first(i + 1)));
    sites.clear();
    auto work = gap::plan(recent, w, n);
    search.each(prompt, w, work, [&](gap::Site found) {
      if (found.d >= 2)
        sites.consider(found, false);
    });
    if (sites.sites.empty())
      return;
    c.gap = count.count(train.text, sites);
    c.marked = transfer.decide(0, prompt, c.gap, sites,
                               [&](Id p) { return train.pages.at(p); });
  }

public:
  explicit Reader(const Path &base)
      : train(base / "links" / "index", base / "prose" / "train" / "pages"),
        catalog(base / "prose" / "literal" / "catalog", train),
        index(train.text, train.counts, train.positions), search(train.text),
        transfer(train.text, train.counts) {
    require(catalog.table.minimum <= 65536,
            "Use catalog minimum at most 65536");
  }
  Council ask(Span prompt) {
    require(!prompt.empty() && prompt.size() < missing &&
                std::ranges::find(prompt, 0) == prompt.end(),
            "Expected a nonempty prompt without End");
    Council result{};
    result.one = literal(prompt);
    inspect(prompt, result);
    auto &choices = result.choices;
    auto &one = result.one;
    gap::Answer all{};
    all.choices[gap::joint] = result.gap;
    Id main = gap::choose(all, one, true)[gap::main];
    Id firm = gap::choose(all, one, false)[gap::firm];
    choices[one_whole] = one.answer(train.text, false);
    choices[one_column] = one.answer(train.text, true);
    choices[gap_whole] = main ? after(train.text, main) : choices[one_whole];
    choices[gap_column] = firm ? after(train.text, firm) : choices[one_column];
    for (bool column : {false, true}) {
      const auto &r = result.move(column);
      choices[column ? move_column : move_whole] =
          r && r->accepted() ? r->transferred(train.text)
                             : choices[column ? gap_column : gap_whole];
    }
    return result;
  }

  Span words() const { return train.text; }
  Span counts() const { return train.counts; }
  Span positions() const { return train.positions; }
};
} // namespace reapply
