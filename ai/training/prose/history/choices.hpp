// All of these choices depend only on sealed replies to the current opening.
#pragma once
#include "history.hpp"

namespace history {
struct Ballot {
  Reply reply;
  Tail column, whole;
  Ballot(View words, Reply r)
      : reply(r), column(r.answer(words, true)),
        whole(r.whole == r.column ? column : r.answer(words, false)) {}
};

struct Alternatives {
  Ballot one, three, prior, same, joint, shuffle, other;
  Id short_same, short_joint;
  Alternatives(View visible, View permuted, View train, const Local &l, Reply a,
               Reply b)
      : one(train, a), three(train, b), prior(visible, l.prior),
        same(visible, l.same), joint(visible, l.both),
        shuffle(permuted, l.shuffled), other(train, l.foreign),
        short_same(first(visible, l.short_same)),
        short_joint(first(visible, l.short_both)) {}
  static Id first(View visible, Next x) {
    return x.origin ? read(visible, x.origin, 1)[0] : missing;
  }
};

enum Rule { AtLeast, Longer, PairOnly, Near, Multiple, Strong, RuleCount };
constexpr std::array<const char *, RuleCount> labels{
    "match", "longer", "pair", "near", "multiple", "strong"};
bool use(Rule rule, Id width, Id base, const Reply &r = {}) {
  if (!width)
    return false;
  switch (rule) {
  case AtLeast:
    return width >= base;
  case Longer:
    return width > base;
  case PairOnly:
    return width > base || (width == base && width >= 2);
  case Near:
    return width > base || (width + 1 >= base && width >= 2);
  case Multiple:
    return width > base || (width + 1 >= base && width >= 2 && r.pages >= 2);
  case Strong:
    return width > base || (width + 1 >= base && width >= 2 &&
                            r.first_votes >= 2 && r.first_votes * 2 > r.n);
  default:
    throw std::runtime_error("Unknown position rule");
  }
}

bool select(Rule rule, const Ballot &local, const Ballot &base) {
  return use(rule, local.reply.width, base.reply.width, local.reply);
}
} // namespace history
