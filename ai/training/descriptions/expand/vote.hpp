// Every article contributes at most one placement to each ballot.
#pragma once
#include "plain.hpp"

namespace expand {
// Align the last visible position, then other positions measured from
// that origin. Prefer less movement if the positional evidence is tied.
struct Match {
  Id suffix = 0, locations = 0, near = 0;
  auto operator<=>(const Match &) const = default;
};
struct Site {
  Match match;
  Plan plan;
  Reply reply;
  Id placement = missing;
  Id earlier = 0;
  auto order() const { return std::tie(reply, plan.change.page); }
};

inline Match compare(Span opening, Span words, Id j) {
  Id n = std::min(size_t(j), opening.size());
  Match m{};
  for (Id w = 1; w <= n; ++w)
    if (opening[opening.size() - w] == words[j - w]) {
      ++m.locations;
      if (w == m.suffix + 1)
        ++m.suffix;
    }
  m.near = missing - Id(std::abs(int(j) - int(opening.size())));
  return m;
}

inline Site align(Span opening, Span words, Change d, Mode mode) {
  auto best = Site{};
  Id k = opening.size();
  Id finish = k ? std::min(words.size(), size_t(k + 8)) : 0;
  // A training paragraph can have fewer than k words. Keep a shorter
  // placement only with direct evidence at the new origin.
  for (Id j = k ? 1 : 0; j <= finish; ++j) {
    if (j != k && words[j - 1] != opening.back())
      continue;
    auto m = compare(opening, words, j);
    if (m > best.match)
      best = {m, {d, j, mode}, following(words, j)};
  }
  return best;
}

inline void locate(Site &s, const Transfer &t) {
  auto k = s.plan.cut;
  s.placement = t.first(k, s.plan.change.x);
  s.earlier = (!t.at.empty() && t.at.front() < k);
}

struct Result {
  ReplyFrom source{};
  Id placement = missing, previous = 0, different = 0;
};
struct Pair {
  Result whole, column;
};
struct Pool {
  Match best{};
  std::vector<Site> table;
  void clear() {
    table.clear();
    best = {};
  }
  bool empty() const { return table.empty(); }
  bool accepts(const Site &s) const {
    return s.match >= best && s.plan.change.page != missing;
  }
  void add(const Site &s) {
    if (!accepts(s))
      return;
    if (s.match > best) {
      table.clear();
      best = s.match;
    }
    table.push_back(s);
  }

  Result record(const Site &s, Id votes, bool tied,
                const Texts &training) const {
    Id other = 0;
    auto d = s.plan.change;
    if (s.placement != missing) {
      auto y = training.topic(d.page).subspan(d.left, d.y);
      for (auto &trial : table) {
        auto x = trial.plan.change;
        if (trial.placement == s.placement && x.left == d.left && x.x == d.x &&
            !same(y, training.topic(x.page).subspan(x.left, x.y))) {
          other = 1;
          break;
        }
      }
    }
    return {{s.plan, best.suffix, Id(table.size()), votes, Id(tied)},
            s.placement,
            s.earlier,
            other};
  }
  Result count(const Texts &training, bool whole) {
    size_t start = 0, stop = table.size();
    bool tied = false;
    Id first = 0, votes = 0;
    for (Id column = 0; column < horizon; ++column) {
      size_t a = start, b = stop;
      Id n = 0, selected = missing;
      bool tie = false;
      while (a < b) {
        Id winner = a;
        auto &reply = table[a].reply;
        size_t next = a + 1;
        while (next < b &&
               (whole ? table[next].reply == reply
                      : table[next].reply[column] == reply[column])) {
          if (table[next].plan.change.page < table[winner].plan.change.page)
            winner = next;
          ++next;
        }
        if (next - a >= n) {
          tie = next - a == n;
          Id page = table[winner].plan.change.page;
          if (!tie || page < selected) {
            n = next - a;
            selected = page;
            start = a;
            stop = next;
            first = winner;
          }
        }
        a = next;
      }
      if (!column)
        votes = n;
      tied |= tie;
      if (whole || n == 1 || !table[first].reply[column])
        break;
    }
    return record(table[first], votes, tied, training);
  }
  Pair choose(const Texts &training) {
    if (table.empty())
      return {};
    std::ranges::sort(table, {}, &Site::order);
    return {count(training, true), count(training, false)};
  }
};

struct Tallies {
  Id eligible = 0, exact = 0, agreement = 0;
  Result first;
  Pair description, aligned, forward, reciprocal;
};
struct Paired {
  const Texts &data;
  Pool raw, full, step, back;
  Transfer changed;
  explicit Paired(const Texts &d) : data(d) {}
  Tallies tally(const Request &q, std::span<const Change> choices) {
    raw.clear();
    full.clear();
    step.clear();
    back.clear();
    Tallies out{};
    if (choices.empty())
      return out;
    out.eligible = choices.size();
    out.exact = choices.front().exact();
    out.agreement = q.description.size() - choices.front().x;
    Id k = q.opening.size();
    for (auto d : choices) {
      auto text = data.row(d.page);
      if (k <= text.size()) {
        Site s{{}, {d, k, literal}, following(text, k)};
        if (raw.empty())
          out.first.source = {s.plan, 0, 1, 1, 0};
        raw.add(s);
      }
      auto s = align(q.opening, text, d, literal);
      full.add(s);
      if (d.exact())
        continue;
      if (step.accepts(s)) {
        s.plan.mode = after;
        auto y = data.apply(q, s.plan, changed);
        s.reply = following(y, s.plan.cut);
        locate(s, changed);
        step.add(s);
      }
      auto y = data.apply(q, {d, 0, before}, changed);
      auto a = align(q.opening, y, d, before);
      locate(a, changed);
      back.add(a);
    }
    out.description = raw.choose(data);
    out.aligned = full.choose(data);
    if (out.exact)
      out.reciprocal = out.forward = out.aligned;
    else {
      out.forward = step.choose(data);
      out.reciprocal = back.choose(data);
    }
    return out;
  }
};

// Keep the chosen article. A transformed cut maps to the matching boundary
// of the earlier interval. A cut inside the interval stays at the same
// offset, capped at its former width.
inline Result unchanged(const Texts &data, const Request &q, Result moved) {
  auto &p = moved.source.plan;
  auto &d = p.change;
  if (d.page == missing || p.mode == literal)
    return moved;
  if (p.mode == before && moved.previous) {
    Transfer t;
    data.apply(q, p, t);
    Id k = p.cut;
    for (Id start : t.at) {
      if (start >= p.cut)
        break;
      Id n = std::min(d.x, p.cut - start);
      Id old = start + d.x <= p.cut ? d.y : std::min(d.y, n);
      k = k - n + old;
    }
    p.cut = k;
  }
  p.mode = literal;
  return moved;
}
} // namespace expand
