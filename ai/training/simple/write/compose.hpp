// Align again only on what was actually written. Share the work of
// continuations with identical visible text, retaining separate decisions.
#pragma once
#include "writer.hpp"
namespace prose_pair {
inline constexpr Id six = 6, limit = 36;
using Draft = std::array<Id, limit>;
using Drafts = std::array<Draft, methods>;
inline constexpr std::array<Method, 4> free_methods{copy, target, base, paired};
inline constexpr std::array<Method, 48> real_methods{
    copy,         target,         near,        longer,         equal,
    active,       stable,         license,     licensed,       license_near,
    license_long, license_stable, base,        first,          three,
    vote,         literal,        donor,       unanimous,      once,
    merge,        literal_major,  hybrid,      hybrid_merge,   retreat,
    reverse,      widest,         concur,      concur_literal, concur_donor,
    concur_one,   concur_swap,    concur_stay, either,         edges,
    more,         direct,         marked,      revert,         extended,
    renewed,      strict,         paired,      only1,          only2,
    only3,        finish_source,  finish_train};
using Active = std::vector<Method>;
inline bool long_method(Method m) {
  return std::ranges::find(free_methods, m) != free_methods.end();
}
class Composer {
  Writer &writer;
  Row source;
  Words visible;
  bool extra;
  Drafts result{};
  void continue_at(Origin o, const Answer &answer, const Active &open,
                   Id depth) {
    std::map<Id, Active> branches;
    for (Method m : open) {
      bool suppressed = m >= only1 && m <= only3 && depth > m - only1;
      auto w = answer[suppressed ? base : m];
      result[m][depth] = w;
      if (w != pass && w != end &&
          depth + 1 < (extra && long_method(m) ? limit : six))
        branches[w].push_back(m);
    }
    for (auto &[word, list] : branches) {
      visible.push_back(word);
      auto point = o;
      point.extend(source, visible);
      auto later = writer.think(source, visible, point);
      continue_at(point, writer.answer(source, visible, later), list,
                  depth + 1);
      visible.pop_back();
    }
  }

public:
  Composer(Writer &engine, Row a) : writer(engine), source(a) {}
  Drafts expand(Row prefix, Origin o, const Answer &answer,
                const Thoughts &initial, bool all, bool longer) {
    visible.assign(prefix.begin(), prefix.end());
    extra = longer;
    for (auto &block : result)
      block.fill(pass);
    // The ordinary copying control commits to its original passage
    // through the horizon or the first End. No new alignment.
    auto q = o.a + prefix.size() - o.b;
    for (Id j = 0; j < limit; ++j)
      if (!(result[copy][j] = at(source, q + j)))
        break;
    Active visit;
    if (all) {
      for (auto m : real_methods)
        if (m != copy && m != finish_source && m != finish_train)
          visit.push_back(m);
      auto w = answer[paired];
      result[finish_source][0] = result[finish_train][0] = w;
      if (w != pass && w != end) {
        visible.push_back(w);
        auto location = o;
        location.extend(source, visible);
        auto pos = location.a + visible.size() - location.b;
        visible.pop_back();
        Row donor = writer.donor_text(initial);
        for (Id i = 1; i < six; ++i)
          if (!(result[finish_source][i] = at(source, pos + i - 1)))
            break;
        if (!donor.empty())
          for (Id i = 1; i < six; ++i)
            if (!(result[finish_train][i] = at(donor, i)))
              break;
      }
    } else
      visit.assign(free_methods.begin() + 1, free_methods.end());
    continue_at(o, answer, visit, 0);
    return result;
  }
};
inline void free_output(std::ostream &out, const Alphabet &words, Id page,
                        Id cut, const Drafts &results) {
  for (auto m : free_methods) {
    auto &seq = results[m];
    auto pos =
        std::ranges::find_if(seq, [](Id w) { return w == end || w == pass; });
    auto stop = pos == seq.end() ? "limit" : *pos == end ? "end" : "pass";
    out << page << '\t' << cut << '\t' << names[m] << '\t' << stop << '\t'
        << words.show(seq) << '\n';
  }
}
} // namespace prose_pair
