// Resolve disagreements among already written replies. Inputs are visible
// properties of the prompt and the submitted answers, never target lengths.
#pragma once
#include "prior.hpp"
namespace combined {
enum Option : Id {
  plain,
  strong,
  moved,
  article,
  opening,
  exchange,
  agreement,
  joint,
  frame,
  options
};
constexpr std::array labels{"one",      "literal", "confirmed",
                            "article",  "opening", "interval",
                            "partners", "joint",   "column_tie"};
static_assert(labels.size() == options);

constexpr Id bit(Id i) { return 1u << i; }
constexpr Id offers = bit(options) - bit(moved);
constexpr Id local = bit(article) | bit(exchange) | bit(frame);
struct Policy {
  Id allow = offers;
  bool keep_stop = true, keep_all_openings = false, accept_repeat = false,
       reverse = false;
  bool short_default = true, last_article = false, freely_use_column = false;
};

struct Table {
  bool whole;
  const Prior &visible;
  std::array<Reply, options> reply;
  Id changes = 0;
  Table(bool whole, const Prior &prior) : whole(whole), visible(prior) {
    reply.fill(whole ? prior.one : prior.column);
  }
  bool differs(const Reply &a, const Reply &b) const {
    return whole ? a != b : a[0] != b[0];
  }
  void put(Option i, const Reply &r) {
    reply[i] = r;
    if (differs(r, reply[plain]))
      changes |= bit(i);
  }
  Id available(const Policy &policy = {}) const {
    Id allow = changes & policy.allow;
    if (!policy.accept_repeat && visible.earlier[0] != missing &&
        reply[article] == visible.earlier)
      allow &= ~bit(article);
    if (!policy.keep_all_openings && !visible.first)
      allow &= ~bit(opening);
    if (whole) {
      allow &= ~bit(agreement);
      if (!policy.freely_use_column && visible.one != visible.column)
        allow &= ~(bit(exchange) | bit(frame));
    }
    return allow;
  }
  Id choose(const Policy &p = {}) const {
    Id def = p.short_default ? strong : plain;
    if (p.keep_stop && !reply[def][0])
      return def;
    auto a = available(p);
    if (!a)
      return def;
    if (p.last_article && (a & ~local))
      a &= ~local;
    return p.reverse ? std::bit_width(a) - 1 : std::countr_zero(a);
  }
};
} // namespace combined
