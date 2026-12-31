#pragma once
#include "rule.hpp"

namespace corroboration {
struct Overlay {
  File<Written> entries;
  Id k = 0;
  explicit Overlay(const Path &p) : entries(p) {}
  Reply take(Id n, const Reply &otherwise) {
    if (k < entries.size() && entries[k].number == n)
      return entries[k++].proposal;
    return otherwise;
  }
  void check() const { require(k == entries.size(), "Bad overlay order"); }
};

inline Path table(const Config &c, const std::string &part) {
  return c.source.table("combined/agreement", part);
}

struct All {
  Reader core;
  File<Prior> openings;
  File<uint8_t> active;
  Overlay train_vote, article_vote, revised, additions;
  Id number = 0;
  All(const Config &c, bool whole)
      : core(c, whole), openings(c.source.table("combined", "prior")),
        active(table(c, "active")), train_vote(c.study("history", "T-any")),
        article_vote(c.study("history", "J-full")),
        revised(c.study("history", "J-elected")),
        additions(c.study("returns/shorter", "replies")) {
    require(openings.size() == active.size(), "Incomplete eligibility records");
  }
  Offers next() {
    Id i = number++;
    auto &p = openings[i];
    size_t j = core.more.k;
    auto t = core.read(i, p);
    bool offered = core.more.k != j;
    bool direct_on = active[i] & (t.whole ? 2 : 1);
    require(direct_on || t.reply[article] == t.reply[plain],
            "Spurious direct change");
    auto q = article_vote.take(i, p.column);
    auto transfer = additions.take(i, p.one);
    require(!t.whole || !(t.changes & bit(moved)) || transfer == t.reply[moved],
            "A shorter offer overruled an existing transfer");
    return {
        t, direct_on,         offered, transfer, train_vote.take(i, p.column),
        q, revised.take(i, q)};
  }
  void check() const {
    require(number == openings.size(), "Missing opening");
    core.check();
    train_vote.check();
    article_vote.check();
    revised.check();
    additions.check();
  }
};
} // namespace corroboration
