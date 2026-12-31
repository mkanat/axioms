// Every path to an issued reply takes only the old lead, the visible
// opening and an archive of training positions.
#pragma once
#include "lookup.hpp"
#include <string_view>

namespace revision {
enum Rule {
  absolute,
  early,
  recent,
  near,
  held,
  substituted,
  literal,
  columns,
  aligned,
  base,
  base_col,
  older,
  same_width,
  previous,
  reflected,
  signed_slots,
  unsigned_slots,
  bridge,
  bridge_col,
  marked,
  marked_col,
  supported,
  restored,
  restored_col,
  rotated,
  raw,
  late,
  donor,
  zero,
  equal_width,
  displaced,
  immediate,
  guarded,
  repeat,
  edge,
  both,
  wrong_y,
  wrong_at,
  combined,
  combined_col,
  pair_hold,
  pair_width,
  pair_mirror,
  isolated,
  rules
};
constexpr std::array<std::string_view, rules> names{
    "absolute",       "early",       "recent",      "near",
    "held",           "substituted", "literal",     "columns",
    "aligned",        "base",        "base_col",    "older",
    "same_width",     "previous",    "reflected",   "signed_slots",
    "unsigned_slots", "bridge",      "bridge_col",  "marked",
    "marked_col",     "supported",   "restored",    "restored_col",
    "rotated",        "raw",         "late",        "donor",
    "zero",           "equal_width", "displaced",   "immediate",
    "guarded",        "repeat",      "edge",        "both",
    "wrong_y",        "wrong_at",    "combined",    "combined_col",
    "pair_hold",      "pair_width",  "pair_mirror", "isolated"};

using Set = std::array<Reply, rules>;
struct Record {
  Id state, matched, neighbors, anchor, width, gap;
  Id old_width, nearest, w, current, current_col, n;
  Id l1, r1, n1, p1, l3, r3, n3, p3;
  Id site, column, support, votes, before, resume, flags;
  Id i, j, x, y, at, flanks, copies;
  Id shifted, slots, joined, raw_site;
};
struct Summary {
  Record record;
  Set responses;
};

inline Reply old_at(Span old, Id p) { return p ? take(old, p) : abstention(); }

inline Reply apply(const Panel &g, Span tail, const Reply &fallback,
                   bool col = false) {
  if (!g.valid())
    return fallback;
  auto &b = g.poll.movable;
  return spell(col ? b.column.key : b.whole.key, tail);
}

// Only the extension to already recovered Masses needs three pages.
// The comparison at missing Masses admits a single donor.
inline const Panel &select(const Ballots &e, const Trace &t) {
  return t.gap() ? e.one : e.three;
}
inline bool eligible(const Panel &panel, const Trace &trace) {
  if (!panel.valid())
    return false;
  if (trace.gap())
    return trace.gap() <= horizon;
  return 2 * panel.poll.movable.whole.support > panel.n;
}

inline Summary ask(Archive &archive, Span old, Span prefix,
                   const Trace &trace) {
  if (!trace.cut() || trace.cut() != prefix.size())
    throw std::invalid_argument("Missing or inconsistent prefix");
  auto m = trace.anchor();
  auto o = trace.literal;
  Span tail = old.subspan(m.a);
  auto e = archive.ask(prefix, tail, trace.state());
  auto &a = e.one, &b = e.three;
  const Panel &preferred = select(e, trace);
  const auto &motion = preferred.poll.movable;
  const auto &site = preferred.poll.raw;
  const auto &choice = motion.whole;
  bool switch_site = eligible(preferred, trace);
  auto again_here = again(old, prefix, trace);
  auto moves = trace.alternatives(prefix);
  bool absent = !o.width;
  bool change = switch_site && absent;
  bool regains = switch_site && !trace.gap() && o.near == m.a;
  Id v = absent && trace.gap() <= horizon
             ? archive.join(prefix, tail, trace.gap())
             : missing;
  Id age = trace.gap(), j = choice.p ? first_return(choice.key) : horizon;
  Id resume = j < horizon && choice.p ? choice.key[j] - marker : missing;
  Summary out{};
  out.record = {trace.state(),
                m.mass,
                m.neighbors,
                m.a,
                m.width,
                age,
                o.width,
                o.near,
                e.literal.left,
                e.literal.poll.raw.whole.p,
                e.literal.poll.raw.column.p,
                e.literal.n,
                a.left,
                a.right,
                a.n,
                a.poll.movable.whole.p,
                b.left,
                b.right,
                b.n,
                b.poll.movable.whole.p,
                choice.p,
                motion.column.p,
                choice.support,
                motion.column.support,
                j,
                resume,
                Id(change) | (choice.flags << 1) | (motion.column.flags << 2) |
                    (Id(regains) << 4) | (Id(o.first != o.last) << 5) |
                    (Id(moves.pair) << 6),
                again_here.i,
                again_here.j,
                again_here.x,
                again_here.y,
                again_here.at,
                again_here.neighbors,
                again_here.copies,
                moves.hold,
                moves.signed_count,
                v,
                site.whole.p};
  auto &ans = out.responses;
  ans[absolute] = take(old, trace.cut());
  ans[early] = old_at(old, o.first);
  ans[recent] = old_at(old, o.last);
  ans[near] = old_at(old, o.near);
  ans[held] = take(tail, 0);
  ans[substituted] = take(tail, std::min<Id>(age, tail.size()));
  ans[literal] = e.literal.poll.raw.whole.key;
  ans[columns] = e.literal.poll.raw.column.key;
  ans[aligned] = age ? ans[literal] : ans[held];
  ans[base] =
      !absent ? ans[near] : (e.literal.valid() ? ans[literal] : ans[held]);
  ans[base_col] =
      !absent ? ans[near] : (e.literal.valid() ? ans[columns] : ans[held]);
  ans[older] = absent ? ans[held] : ans[near];
  ans[same_width] = absent ? ans[substituted] : ans[near];
  ans[previous] = absent ? ans[base] : take(old, moves.previous);
  ans[reflected] = absent ? ans[base] : take(old, moves.reflected);
  ans[signed_slots] = absent ? ans[base] : take(old, moves.signed_count);
  ans[unsigned_slots] = absent ? ans[base] : take(old, moves.distance_only);
  ans[bridge] = v == missing ? ans[base] : take(tail, v);
  ans[bridge_col] = v == missing ? ans[base_col] : take(tail, v);

  // The principal change is restricted to a Mass missing in the old text.
  ans[marked] = change ? apply(a, tail, ans[base]) : ans[base];
  ans[marked_col] =
      change ? apply(a, tail, ans[base_col], true) : ans[base_col];
  ans[supported] = change ? apply(b, tail, ans[base]) : ans[base];
  ans[restored] = regains ? apply(b, tail, ans[base]) : ans[marked];
  ans[restored_col] =
      regains ? apply(b, tail, ans[base_col], true) : ans[marked_col];
  for (Rule r : {rotated, raw, late, donor, zero, equal_width, displaced})
    ans[r] = ans[base];
  if (change) {
    ans[rotated] = spell(preferred.poll.rotated.whole.key, tail);
    ans[raw] = site.whole.key;
    ans[late] = spell(archive.adapt(site.whole.p, site.whole.key), tail);
    ans[donor] = prose::after(archive.data.current.words.view(), choice.p);
    ans[zero] = spell(change_offset(choice.key, 0), tail);
    ans[equal_width] = spell(change_offset(choice.key, age + j), tail);
    Id moved = resume == missing ? 0 : resume + 1;
    ans[displaced] = spell(change_offset(choice.key, moved), tail);
  }
  ans[immediate] = change && !j ? ans[marked] : ans[base];
  ans[guarded] = change && j < horizon ? ans[marked] : ans[base];

  // Try a previously observed change in the recipient itself.
  bool moved = again_here.valid();
  ans[repeat] = moved ? again_here.moved : ans[base];
  ans[edge] = moved && again_here.neighbors ? ans[repeat] : ans[base];
  ans[both] = moved && again_here.neighbors == 2 ? ans[repeat] : ans[base];
  ans[wrong_y] = moved ? again_here.wrong : ans[base];
  ans[wrong_at] = moved ? again_here.near : ans[base];

  ans[pair_hold] = absent ? ans[base] : take(old, moves.hold);
  ans[pair_width] = absent ? ans[base] : take(old, moves.advance);
  ans[pair_mirror] = absent ? ans[base] : take(old, moves.mirror);
  bool weak = switch_site && age && o.width == 1;
  ans[isolated] = weak ? apply(a, tail, ans[base_col], true) : ans[base_col];

  // Independent extensions suggested by the rehearsal, kept separate
  // above so that their individual contributions can also be measured.
  bool extra = regains && moves.hold == m.a;
  ans[combined] = absent ? (change ? ans[marked] : ans[bridge])
                         : (extra ? ans[restored] : ans[pair_hold]);
  ans[combined_col] =
      absent ? ans[marked_col]
             : (weak ? ans[isolated]
                     : (extra ? ans[restored_col] : ans[pair_hold]));
  return out;
}
} // namespace revision
