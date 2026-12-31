// A question consists of one complete ordinary account and the Simple
// opening so far. Every answer below is a single Mass or boundary.
#pragma once
#include "gap.hpp"
#include "lexicon.hpp"
#include "lookup.hpp"

namespace prose_pair {
enum Method : Id {
  copy,
  target,
  absolute,
  stay,
  near,
  longer,
  equal,
  active,
  stable,
  license,
  licensed,
  license_near,
  license_long,
  license_stable,
  base,
  first,
  three,
  vote,
  literal,
  donor,
  unanimous,
  once,
  merge,
  literal_major,
  hybrid,
  hybrid_merge,
  retreat,
  reverse,
  widest,
  concur,
  concur_literal,
  concur_donor,
  concur_one,
  concur_swap,
  concur_stay,
  either,
  edges,
  fixed,
  head,
  early,
  late,
  always,
  constant,
  more,
  high,
  any,
  lex1,
  lex2,
  lex3,
  lex_missing,
  lex_mutual,
  lex_strict,
  direct,
  marked,
  revert,
  extended,
  renewed,
  strict,
  paired,
  only1,
  only2,
  only3,
  finish_source,
  finish_train,
  methods
};
inline constexpr std::array names{"copy",           "target",
                                  "absolute",       "stay",
                                  "near",           "longer",
                                  "equal",          "active",
                                  "stable",         "license",
                                  "licensed",       "license_near",
                                  "license_long",   "license_stable",
                                  "base",           "first",
                                  "three",          "vote",
                                  "literal",        "donor",
                                  "unanimous",      "once",
                                  "merge",          "literal_major",
                                  "hybrid",         "hybrid_merge",
                                  "retreat",        "reverse",
                                  "widest",         "concur",
                                  "concur_literal", "concur_donor",
                                  "concur_one",     "concur_swap",
                                  "concur_stay",    "either",
                                  "edges",          "fixed",
                                  "head",           "early",
                                  "late",           "always",
                                  "constant",       "more",
                                  "high",           "any",
                                  "lex1",           "lex2",
                                  "lex3",           "lex_missing",
                                  "lex_mutual",     "lex_strict",
                                  "direct",         "marked",
                                  "revert",         "extended",
                                  "renewed",        "strict",
                                  "paired",         "only1",
                                  "only2",          "only3",
                                  "finish_source",  "finish_train"};
static_assert(names.size() == methods);
inline Method method(const std::string &k) {
  for (Id m = 0; m < methods; ++m)
    if (names[m] == k)
      return Method(m);
  throw std::runtime_error("Unknown method " + k);
}
struct Selection {
  Method generic = stable, final = extended;
};
inline Id otherwise(Id a, Id b) { return a == pass ? b : a; }
struct Thoughts {
  Origin origin;
  Ending target_vote;
  Levels bridge;
  Decision reverse;
  Landings skip;
  Uses lexicon;
};
struct Answer {
  std::array<Id, methods> word;
  Id operator[](Method i) const { return word[i]; }
};
class Writer {
  Literal literals;
  Bridge bridge, other;
  const Books &books;
  Gap gap;
  Lexicon changes;
  Selection rule;

public:
  Writer(const Books &data, Alphabet &abc, const Path &list, Selection selected)
      : literals(data), bridge(data), other(data, true), books(data),
        gap(data, abc.mass.size()), rule(selected) {
    changes.read(list, abc);
    check(rule.generic < base && rule.final < paired,
          "Recursive rule assignment");
    std::cerr << data.size() << " training pairs, " << gap.edges.size()
              << " candidate intervals, " << changes.size() << " exchanges\n";
  }
  Thoughts think(Row a, Row p, Origin o) {
    return {o,
            literals.ask(p, o.advance(a, p)),
            bridge.ask(a, p, o),
            other.ask(a, p, o).three,
            gap.ask(a, p, o),
            changes.find(a, p)};
  }
  Row donor_text(const Thoughts &t) const {
    Site s = t.bridge.three.marked.majority() ? t.bridge.three.marked.first
                                              : t.target_vote.top.first;
    if (s.page == pass)
      return {};
    return Row(books[s.page].target).subspan(s.b);
  }
  Answer answer(Row a, Row p, const Thoughts &t) const {
    Answer result{};
    auto &v = result.word;
    auto o = t.origin;
    auto &g = t.skip;
    auto &one = t.bridge.all, &group = t.bridge.three;
    auto &l = t.target_vote;
    auto &dict = t.lexicon.all;
    Id width = o.aligned(p) ? o.width : 0;
    v[copy] = o.advance(a, p);
    v[target] = l.top.value;
    v[absolute] = at(a, p.size());
    v[stay] = o.hold(a);
    auto prefer = [&](bool here) {
      return o.exact(p) || here ? v[copy] : otherwise(v[target], v[copy]);
    };
    v[near] = prefer(width && width + 1 >= l.width);
    v[longer] = prefer(width && width >= l.width);
    v[equal] = prefer(width && width > l.width);
    v[active] = prefer(width);
    v[stable] = prefer(width && (width >= 2 || l.width <= 1));
    v[license] = width && l.attested ? v[copy] : otherwise(v[target], v[copy]);
    v[licensed] = prefer(width && l.attested);
    v[license_near] = prefer(width && (l.attested || width + 1 >= l.width));
    v[license_long] = prefer(width && (l.attested || width >= l.width));
    v[license_stable] =
        prefer(width && (l.attested || width >= 2 || l.width <= 1));
    Id default_word = v[base] = v[rule.generic];
    auto use = [&](Id w) { return otherwise(w, default_word); };
    Id o1 = project(one, a, o), o3 = project(group, a, o);
    v[first] = use(o1);
    v[three] = use(o3);
    bool accepted = group.marked.majority();
    Id placed = accepted ? o3 : pass;
    v[vote] = use(placed);
    v[literal] = use(accepted ? group.literal.value : pass);
    v[donor] = use(accepted ? group.action_word : pass);
    v[unanimous] =
        use(accepted && group.marked.n == group.marked.total ? o3 : pass);
    v[once] = use(accepted ? o3 : o1);
    v[merge] = use(t.bridge.merged);
    v[literal_major] =
        use(group.literal.majority() ? group.literal.value : pass);
    v[hybrid] = otherwise(placed, v[literal_major]);
    v[hybrid_merge] = otherwise(t.bridge.merged, v[literal_major]);
    v[retreat] = use(project(t.bridge.retreat, a, o));
    Id backwards =
        t.reverse.marked.majority() ? project(t.reverse, a, o) : pass;
    v[reverse] = use(backwards);
    v[either] = use(otherwise(placed, backwards));
    v[concur] = use(placed == backwards ? placed : pass);
    bool shared = placed != pass && placed == backwards;
    v[concur_literal] = use(shared ? group.literal.value : pass);
    v[concur_donor] = use(shared ? group.action_word : pass);
    v[concur_one] = use(shared && group.marked.value < role ? placed : pass);
    v[concur_swap] = use(shared && group.marked.value >= role ? placed : pass);
    v[concur_stay] = use(shared && group.marked.value > role ? at(a, o.a)
                         : shared                            ? placed
                                                             : pass);
    v[widest] = t.reverse.columns > group.columns
                    ? use(otherwise(backwards, placed))
                    : v[either];
    v[edges] = use(g.two.at_word(a));
    v[fixed] = use(g.two.modal(a, o));
    v[head] = use(g.two.ok() ? gap.first(a, o) : pass);
    v[early] = use(g.two.ok() ? at(a, g.two.pos - 1) : pass);
    v[late] = use(g.two.ok() ? at(a, g.two.pos + 1) : pass);
    v[always] = use(g.always.at_word(a));
    v[constant] = use(g.same.at_word(a));
    v[more] = use(g.joined.at_word(a));
    v[high] = use(g.high.at_word(a));
    v[any] = use(g.any.at_word(a));
    v[lex1] = use(dict[0].reply);
    v[lex2] = use(dict[1].reply);
    v[lex3] = use(dict[2].reply);
    v[lex_missing] = use(o.aligned(p) ? pass : dict[2].reply);
    v[lex_mutual] = use(t.lexicon.mutual.reply);
    v[lex_strict] = use(o.aligned(p) ? pass : t.lexicon.mutual.reply);
    Id agreed = placed;
    if (agreed == pass && !o.aligned(p))
      agreed = o1;
    v[direct] = use(agreed);
    v[marked] = otherwise(g.joined.at_word(a), v[direct]);
    v[revert] = otherwise(g.joined.modal(a, o), v[direct]);
    v[extended] = otherwise(dict[2].reply, v[marked]);
    v[renewed] =
        otherwise(dict[2].reply, otherwise(g.any.at_word(a), v[direct]));
    v[strict] = otherwise(g.high.at_word(a), v[vote]);
    v[paired] = v[rule.final];
    for (Method m : {only1, only2, only3, finish_source, finish_train})
      v[m] = v[paired];
    return result;
  }
};
} // namespace prose_pair
