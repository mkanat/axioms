// Compare changes on the very same sets of witnesses. A proposal always
// has a source site, even when it contains a newly supplied Collection.
#pragma once
#include "align.hpp"
#include "literal.hpp"
#include <string_view>

namespace descriptions {
enum Variant {
  raw,
  repeated,
  reciprocal,
  less,
  more,
  equal,
  first,
  both,
  shift,
  variants
};
struct Proposal {
  Source s;
  std::array<Seq, variants> text;
  Moves moved;
  bool reversible;
  Id frequency;
  std::array<bool, 2> viable{};
  Proposal(const Data &data, Span prompt, Source from)
      : s(from), frequency(data.frequency[s.page]) {
    Span prior = data.prose(s.page), name = data.description(s.page);
    auto all = differences(prompt, prior, name);
    moved = choose(all);
    text[raw] = copy(name);
    text[repeated] = transfer(prompt, name, moved);
    reversible =
        moved.empty() ||
        same(name,
             transfer(prior, text[repeated],
                      choose(differences(prior, prompt, text[repeated]))));
    text[reciprocal] = reversible ? text[repeated] : text[raw];
    auto change = [&](Id count, Change method) {
      return transfer(prompt, name, choose(all, count, method));
    };
    text[less] = change(2, Change::all);
    text[more] = change(6, Change::all);
    text[equal] = change(4, Change::equal);
    text[first] = change(4, Change::first);
    text[both] = change(4, Change::both);
    text[shift] = transfer(prompt, name, moved, true);
    viable.fill(true);
    for (Id w : text[repeated]) {
      if (std::ranges::find(prompt, w) != prompt.end())
        continue;
      auto obs = data.know(w);
      if (2 * obs.both > obs.shorter)
        viable[0] = false;
      if (2 * obs.both > obs.source)
        viable[1] = false;
    }
  }
};

enum class Filter { widest, all, extra, viable, inverse };

struct Support {
  const Proposal *p;
  const Seq *text;
  Id position = 0;
  Span remaining() const { return Span(*text).subspan(position); }
  Written finish() const { return {copy(remaining()), p->s.page}; }
};
using Pool = std::vector<Support>;

inline Pool filter(const std::vector<Proposal> &entries, Variant tag,
                   Span prefix, Filter mode) {
  Pool pool;
  if (entries.empty())
    return pool;
  Id width = entries[0].s.width, extra = entries[0].s.extra;
  bool found = false;
  for (auto &q : entries) {
    if (mode != Filter::all && q.s.width != width)
      break;
    if (mode == Filter::extra && q.s.extra != extra)
      break;
    auto &t = q.text[tag];
    if (t.size() < prefix.size() || !same(Span(t).first(prefix.size()), prefix))
      continue;
    if (mode == Filter::viable || mode == Filter::inverse) {
      bool ok = q.viable[mode == Filter::inverse];
      if (found && !ok)
        continue;
      if (!found && ok) {
        pool.clear();
        found = true;
      }
    }
    pool.push_back({&q, &t, Id(prefix.size())});
  }
  return pool;
}

inline const Support &whole(const Pool &p) {
  std::map<Seq, Id> counts;
  Id best = 0;
  const Support *win = nullptr;
  for (auto &s : p)
    ++counts[*s.text];
  for (auto &s : p)
    if (Id x = counts.at(*s.text); x > best) {
      best = x;
      win = &s;
    }
  if (!win)
    throw std::runtime_error("Missing whole ballot");
  return *win;
}

struct Majority {
  Id count = 0;
  Id position = 0;
};
inline Id mass(const Pool &pool, Id position) {
  std::map<Id, Majority> votes;
  Id best = 0, first = missing, winner = missing;
  for (Id i = 0; i < pool.size(); ++i) {
    auto &s = pool[i];
    Id w = word(*s.text, position);
    auto &v = votes[w];
    if (!v.count)
      v.position = i;
    ++v.count;
    if (v.count > best || (v.count == best && v.position < first)) {
      best = v.count;
      first = v.position;
      winner = w;
    }
  }
  require(winner != missing, "Missing vote");
  return winner;
}
inline Written column(Pool pool) {
  for (Id pos = pool.front().position; pool.size() > 1; ++pos) {
    Id chosen = mass(pool, pos);
    std::erase_if(pool, [&](auto &s) { return word(*s.text, pos) != chosen; });
    if (!chosen)
      break;
  }
  return pool.front().finish();
}

// Reopen on the last written Mass in its column relative to Start.
// Rows can re-enter even when earlier words differed. All rows must
// still be witnesses for the same paragraph.
inline Written reopen(const Pool &pool, Span prefix, const Written &fallback) {
  Seq out;
  Id page = missing;
  for (Id pos = prefix.size();; ++pos) {
    Id last = out.empty() ? (prefix.empty() ? 0 : prefix.back()) : out.back();
    Pool eligible;
    for (auto &s : pool)
      if (s.text->size() >= pos && (!pos || (*s.text)[pos - 1] == last))
        eligible.push_back(s);
    if (eligible.empty()) {
      require(out.empty(), "Lost witness after writing");
      return fallback;
    }
    Id chosen = mass(eligible, pos);
    for (auto &s : eligible)
      if (word(*s.text, pos) == chosen) {
        page = s.p->s.page;
        break;
      }
    if (!chosen)
      return {out, page};
    if (out.size() == limit)
      return {out, page, State::Limit};
    out.push_back(chosen);
  }
}

inline bool confirmed(const Support &answer, const Pool &pool,
                      const Data &data) {
  using Key = std::tuple<Id, Id, Id>;
  std::map<Key, Seq> occupants;
  for (auto &vote : pool) {
    if (*vote.text != *answer.text)
      continue;
    int delta = 0;
    for (auto &m : vote.p->moved) {
      auto original = copy(data.description(vote.p->s.page).subspan(m.d, m.v));
      auto [at, fresh] =
          occupants.try_emplace({m.x, m.w, int(m.d) + delta}, original);
      if (!fresh && at->second != original)
        return true;
      delta += int(m.w) - int(m.v);
    }
  }
  return false;
}

using Answers = std::map<std::string, Written>;
class Writer {
  const Data &data;
  Literal literal;
  Seq visible;
  std::vector<Proposal> rows;

public:
  explicit Writer(const Data &d) : data(d), literal(d) {}
  void load(Span paragraph) {
    if (same(visible, paragraph))
      return;
    visible = copy(paragraph);
    rows.clear();
    for (auto &choice : align(data, visible))
      rows.emplace_back(data, visible, choice);
  }
  void trace(std::ostream &out, Id ordinal) const {
    for (auto &q : rows) {
      auto &s = q.s;
      out << ordinal << '\t' << s.page << '\t' << s.visible << '\t'
          << s.previous << '\t' << s.width << '\t' << s.extra << '\t'
          << q.reversible << '\t' << q.moved.size();
      for (auto &m : q.moved)
        out << '\t' << m.x << '\t' << m.y << '\t' << m.d << '\t' << m.w << '\t'
            << m.v << '\t' << m.left << '\t' << m.right;
      out << '\n';
    }
  }
  Answers ask(Span paragraph, Span prefix) {
    load(paragraph);
    auto direct = literal.ask(prefix);
    auto [longest, popular] = literal.present(visible, prefix);
    Answers out;
    auto base = direct.largest;
    out["literal"] = base;
    out["literal_column"] = direct.column;
    out["longest"] = longest.state == State::Pass ? base : longest;
    out["popular"] = popular.state == State::Pass ? base : popular;
    auto group = [&](Variant t, Filter how = Filter::widest) {
      return filter(rows, t, prefix, how);
    };
    auto whole_or_direct = [&](const Pool &p) {
      return p.empty() ? base : whole(p).finish();
    };
    auto cast = [&](Variant t, Filter how = Filter::widest) {
      return whole_or_direct(group(t, how));
    };
    auto old = group(raw), fresh = group(repeated);
    out["shared"] = whole_or_direct(old);
    out["repeated"] = whole_or_direct(fresh);
    out["reciprocal"] = cast(reciprocal);
    out["consistent"] = cast(repeated, Filter::viable);
    out["shared_column"] = old.empty() ? direct.column : column(old);
    out["moved_column"] = fresh.empty() ? direct.column : column(fresh);
    out["reopen"] =
        reopen(filter(rows, repeated, {}, Filter::widest), prefix, base);
    out["wider"] = cast(repeated, Filter::all);
    if (prefix.empty()) {
      out["closest"] = old.empty() ? base : old.front().finish();
      out["individual"] = fresh.empty() ? base : fresh.front().finish();
      out["frequency"] =
          old.empty() ? base : std::ranges::max_element(old, {}, [](auto &s) {
                                 return s.p->frequency;
                               })->finish();
      out["shared_wider"] = cast(raw, Filter::all);
      out["shared_extra"] = cast(raw, Filter::extra);
      out["extra"] = cast(repeated, Filter::extra);
      out["less"] = cast(less);
      out["more"] = cast(more);
      out["both"] = cast(both);
      out["equal"] = cast(equal);
      out["first"] = cast(first);
      out["shift"] = cast(shift);
      out["inverse"] = cast(repeated, Filter::inverse);
      out["reopen_raw"] = reopen(old, prefix, base);
      out["confirmed"] = !fresh.empty() && confirmed(whole(fresh), fresh, data)
                             ? out.at("repeated")
                             : out.at("shared");
      if (!fresh.empty()) {
        auto &v = whole(fresh);
        out["donor"] = {v.p->text[raw], v.p->s.page};
        out["later"] = {whole(old).p->text[repeated], whole(old).p->s.page};
      } else
        out["later"] = out["donor"] = base;
    }
    return out;
  }
};
} // namespace descriptions
