// To place a changed partner in a *different* position, align a new X and
// a donor X' on three or more literal contacts, one on either side. The
// disjoint Y versus Y' can move without a prior template for the new X.
#pragma once
#include "catalog.hpp"
#include "tally.hpp"
namespace cross {
using namespace describe;

constexpr Id controls = 1 | 4 | 16;
struct Witness {
  const Example *example;
  const Entry *choice;
};
using Neighbors = Dictionary<std::vector<Witness>>;
struct Sites {
  std::array<Neighbors, 2> postings;
  static Phrase key(const Around &row, Id side) {
    return {row.left[0], row.right[0], side ? row.right[1] : row.left[1]};
  }
  explicit Sites(const Catalogue &book) {
    for (auto &[x, options] : book.table)
      for (auto &candidate : options)
        for (auto &entry : candidate.choices)
          if (entry.flag & controls)
            for (auto &e : candidate.donors)
              for (Id side : {0, 1}) {
                auto k = key(e.sites, side);
                if (k[side])
                  postings[side][k].push_back({&e, &entry});
              }
  }
  template <class F> void visit(const Around &current, F examine) const {
    for (Id side : {0, 1}) {
      auto k = key(current, side);
      if (!k[side])
        continue;
      auto it = postings[side].find(k);
      if (it == postings[side].end())
        continue;
      for (auto &w : it->second) {
        if (side && current.left[0] &&
            w.example->sites.left[1] == current.left[1])
          continue;
        examine(w);
      }
    }
  }
};
inline bool separated(const Link &a, const Link &b) {
  return absent(a.x, b.x) && absent(a.y, b.y);
}
inline Answer change(const Example &e, const Answer &a, const Phrase &p) {
  Answer result{};
  Id i = e.q + width(e.role.y);
  if (e.n - i + e.q + width(p) > ceiling)
    return result;
  auto start = std::copy_n(a.begin(), e.q, result.begin());
  auto rest = std::copy_n(p.begin(), width(p), start);
  std::copy(a.begin() + i, a.begin() + e.n, rest);
  return result;
}
inline bool stronger(const Entry &a, const Entry &b) {
  auto scale = [](const Entry &x, const Entry &y) {
    return uint64_t(x.pages_at_shape) * (y.x + y.y);
  };
  auto u = scale(a, b), v = scale(b, a);
  if (u != v)
    return u > v;
  auto tie = [](const Entry &e) {
    return std::tuple{e.n, width(e.role.x), width(e.role.y)};
  };
  return tie(a) > tie(b);
}
struct Offered {
  Witness found{};
  Answer key{}, chosen{};
  bool preferable(const Offered &b) const {
    if (!b.found.example || stronger(*found.choice, *b.found.choice))
      return true;
    if (stronger(*b.found.choice, *found.choice))
      return false;
    auto order = [](const Witness &w) {
      return std::tuple{w.example->p, w.example->q, w.choice->role};
    };
    return order(found) < order(b.found);
  }
};
struct Panel {
  Rank best{};
  std::map<Id, Offered> by_page;
  void add(Rank position, const Offered &offered) {
    if (position < best)
      return;
    if (best < position) {
      by_page.clear();
      best = position;
    }
    auto &old = by_page[offered.found.example->page];
    if (offered.preferable(old))
      old = offered;
  }
  Winner final_vote() const {
    Poll group;
    for (auto &[page, o] : by_page)
      group.add(best, *o.found.example, o.key, o.chosen, 0);
    return group.winner();
  }
};
enum Policy {
  changed,
  direct,
  joint,
  own,
  ordinary,
  multiple,
  novel,
  different,
  same_width,
  total
};
constexpr std::array<const char *, total> labels{
    "cross",    "direct", "joint",     "own",       "ordinary",
    "multiple", "novel",  "different", "same_width"};
enum Treatment { fully, frozen, other, literal, stationary, branches };
constexpr std::array<const char *, branches> method{"whole", "frozen", "other",
                                                    "literal", "stationary"};

struct Selected {
  std::array<Nomination, total> winners{};
  uint64_t visited = 0, over_limit = 0;
  void inspect(const Reader &r, const Sites &sites, const Candidate &c,
               const Entry &e, Id i) {
    auto &k = e.role;
    auto here = Around(r.paragraph, i, width(k.x));
    std::array<Panel, total> verdict;
    sites.visit(here, [&](const Witness &w) {
      Id flags = e.flag & w.choice->flag & controls;
      if (!flags)
        return;
      ++visited;
      auto &p = *w.example;
      bool same = k == p.role;
      if (!same && !separated(k, p.role))
        return;
      auto rank = exact(p, here);
      if (!(rank.first >= 3 && rank.second))
        throw std::logic_error("Insufficient contacts");
      if (same && !(flags & 4))
        return;
      if (!same && (flags & 4) && prefix(p.words, r.known))
        verdict[ordinary].add(rank, {w, p.words, p.words});
      Transfer moving(p, here, r.letters);
      auto target = change(p, moving.words, k.y);
      over_limit += !target[0];
      if (!target[0] || !prefix(target, r.known))
        return;
      Offered option{w, change(p, moving.shape, k.y), target};
      if (same)
        verdict[own].add(rank, option);
      else {
        if (flags & 1)
          verdict[direct].add(rank, option);
        if (flags & 16)
          verdict[joint].add(rank, option);
        if (flags & 4) {
          verdict[changed].add(rank, option);
          bool diff =
              width(k.y) != width(p.role.y) || width(k.x) != width(p.role.x);
          verdict[diff ? different : same_width].add(rank, option);
        }
      }
    });
    for (Id j = 0; j < total; ++j) {
      auto &group = verdict[j];
      if (group.by_page.empty())
        continue;
      Nomination candidate{&c, &e, i, group.final_vote()};
      winners[j].accept(candidate);
      if (j == changed) {
        if (candidate.reply.leading.votes >= 2)
          winners[multiple].accept(candidate);
        if (c.donors.empty())
          winners[novel].accept(candidate);
      }
    }
  }
  Selected(const Reader &r, const Catalogue &lib, const Sites &sites) {
    lib.inspect(r.paragraph, [&](auto &c, Id i) {
      for (auto &e : c.choices)
        if (e.flag & controls)
          inspect(r, sites, c, e, i);
    });
  }
};
inline Answer variant(Treatment task, const Reader &r, const Nomination &n) {
  const Example &e = *n.reply.leading.first;
  const auto &link = n.entry->role;
  if (task == fully)
    return n.reply.leading.chosen;
  if (task == stationary)
    return e.words;
  if (task == frozen)
    return change(e, e.words, link.y);
  Transfer moving(e, Around(r.paragraph, n.start, width(link.x)), r.letters);
  if (task == other)
    return moving.words;
  return change(e, moving.words, link.x);
}
} // namespace cross
