// Sort the observed positions by their neighboring Masses. This only
// shares the work of exact alignments between questions.
#pragma once
#include "position.hpp"
namespace prose_pair {
struct Range {
  Id first, last;
  Id size() const { return last - first; }
  Big name() const { return key(first, last); }
  template <class List, class Get>
  Range keep(const List &rows, Id x, Get value) const {
    auto begin = rows.begin() + first;
    auto stop = rows.begin() + last;
    auto a = std::lower_bound(begin, stop, x,
                              [&](auto &r, Id y) { return value(r) < y; });
    auto b = std::upper_bound(a, stop, x,
                              [&](Id y, auto &r) { return value(r) > y; });
    return {Id(a - rows.begin()), Id(b - rows.begin())};
  }
};
struct Ending {
  Id width = 0;
  Count top;
  bool attested = false;
};
class Literal {
  const Books &books;
  std::vector<Site> sites;
  struct Group {
    Count top;
    Words alternatives;
  };
  std::unordered_map<Big, Group> cache;
  Id previous(Site s, Id j) const { return left(books[s.page].target, s.b, j); }
  Ending choose(Range r, Id width, Id candidate) {
    if (r.size() == 1) {
      auto s = sites[r.first];
      Id w = at(books[s.page].target, s.b);
      return {width, {w, 1, 1, s}, w == candidate};
    }
    if (r.size() >= 32) {
      auto found = cache.find(r.name());
      if (found != cache.end()) {
        auto &saved = found->second;
        return {width, saved.top,
                std::ranges::binary_search(saved.alternatives, candidate)};
      }
    }
    Votes v;
    for (Id i = r.first; i < r.last; ++i) {
      auto s = sites[i];
      v.add(at(books[s.page].target, s.b), s);
    }
    if (r.size() >= 32) {
      Group saved{v.winner, {}};
      for (auto &[w, entry] : v.tab)
        saved.alternatives.push_back(w);
      std::sort(saved.alternatives.begin(), saved.alternatives.end());
      cache.emplace(r.name(), std::move(saved));
    }
    return {width, v.winner, v.tab.contains(candidate)};
  }

public:
  explicit Literal(const Books &rows) : books(rows) {
    for (Id i = 0; i < books.size(); ++i)
      for (Id b = 0; b <= books[i].target.size(); ++b)
        sites.push_back({i, b});
    std::sort(sites.begin(), sites.end(), [&](Site l, Site r) {
      for (Id j = 1;; ++j) {
        Id a = previous(l, j), b = previous(r, j);
        if (a != b)
          return a < b;
        if (a == start)
          return l < r;
      }
    });
  }
  Ending ask(Row prefix, Id candidate) {
    Range r{0, Id(sites.size())};
    Id width = 0;
    for (Id j = 1; j <= prefix.size() + 1; ++j) {
      auto sub = r.keep(sites, left(prefix, prefix.size(), j),
                        [&](Site s) { return previous(s, j); });
      if (!sub.size())
        break;
      r = sub;
      width = j;
    }
    if (!width)
      return {};
    return choose(r, width, candidate);
  }
};

// At a paired training opening, an exact source continuation is a vote
// for the next *position*. A later source position requires two agreements.
// Otherwise the training instance votes for the actual next Mass.
constexpr Id role = 1u << 30;
inline Id position(Row a, Row b, Id u, Id p) {
  if (p == b.size())
    return end;
  Id x = b[p];
  if (at(a, u) == x)
    return role;
  Id y = at(b, p + 1);
  for (Id k = 1; k <= maximum && u + k < a.size(); ++k)
    if (a[u + k] == x && at(a, u + k + 1) == y)
      return role + k;
  return x;
}
struct Record {
  Site where;
  Id a, state, word;
};
struct Decision {
  Id columns = 0;
  Count marked, literal;
  Id action_word = pass;
};
struct Levels {
  Decision all, three, retreat;
  Id merged = pass;
};
inline Id project(Id code, Row a, Origin o) {
  if (code == pass || code < role)
    return code;
  auto p = o.a + code - role;
  return p > a.size() ? pass : at(a, p);
}
class Bridge {
  // Compare the nearest Simple Mass on the left, then the nearest
  // ordinary Mass on the right. Extend both sides while possible.
  static constexpr Id reach = 16;
  const Books &books;
  std::vector<Record> table;
  struct Ballot {
    Decision chosen;
    std::vector<std::pair<Id, Id>> positions;
    std::unordered_map<Id, Id> literals;
    Id merge(Row a, Origin o) const {
      // If a vote already commands a majority it cannot be beaten, even
      // when its projection is impossible. All other votes are minorities.
      if (chosen.marked.majority())
        return project(chosen.marked.value, a, o);
      std::unordered_map<Id, Id> combined;
      for (auto [code, count] : positions) {
        Id w = project(code, a, o);
        if (w == pass)
          continue;
        auto [p, fresh] = combined.try_emplace(w, 0);
        if (fresh) {
          auto found = literals.find(w);
          if (found != literals.end())
            p->second = found->second;
        }
        p->second += count;
        if (p->second * 2 > chosen.marked.total)
          return w;
      }
      return pass;
    }
  };
  std::unordered_map<Big, Ballot> cache;
  bool source_first;

  Id part(Row a, Row b, Id u, Id v, Id j) const {
    j ^= Id(source_first);
    return j % 2 ? at(a, u + j / 2) : left(b, v, j / 2 + 1);
  }
  Id part(const Record &r, Id j) const {
    auto &pair = books[r.where.page];
    return part(pair.source, pair.target, r.a, r.where.b, j);
  }
  bool three(Range r) const {
    if (r.size() < 3)
      return false;
    Id first = table[r.first].where.page, second = first;
    for (Id i = r.first + 1; i < r.last; ++i) {
      Id p = table[i].where.page;
      if (p != first && p != second) {
        if (second != first)
          return true;
        second = p;
      }
    }
    return false;
  }
  const Ballot &count(Range r, Ballot &fresh, bool merge) {
    if (r.size() >= 32) {
      auto p = cache.find(r.name());
      if (p != cache.end())
        return p->second;
    }
    Votes action, word;
    for (Id i = r.first; i < r.last; ++i) {
      auto &item = table[i];
      auto s = item.where;
      action.add(item.word, s);
      word.add(at(books[s.page].target, s.b), s);
    }
    auto origin = action.winner.first;
    fresh.chosen = {0, action.winner, word.winner,
                    at(books[origin.page].target, origin.b)};
    if ((merge || r.size() >= 32) && !source_first &&
        !action.winner.majority()) {
      for (auto &[code, group] : action.tab) {
        if (code >= role)
          fresh.positions.emplace_back(code, group.n);
        else
          fresh.literals.emplace(code, group.n);
      }
    }
    if (r.size() >= 32)
      return cache.emplace(r.name(), std::move(fresh)).first->second;
    return fresh;
  }

public:
  explicit Bridge(const Books &rows, bool reversed = false)
      : books(rows), source_first(reversed) {
    for (Id i = 0; i < books.size(); ++i) {
      auto &a = books[i].source;
      auto &b = books[i].target;
      Origin loc;
      for (Id p = 0; p <= b.size(); ++p) {
        Row cut = Row(b).first(p);
        if (p)
          loc.extend(a, cut);
        table.push_back(
            {{i, p}, loc.a, loc.state(cut), position(a, b, loc.a, p)});
      }
    }
    std::sort(table.begin(), table.end(),
              [&](const Record &l, const Record &r) {
                if (l.state != r.state)
                  return l.state < r.state;
                for (Id j = 0; j < reach; ++j) {
                  Id a = part(l, j), b = part(r, j);
                  if (a != b)
                    return a < b;
                }
                return l.where < r.where;
              });
  }
  Levels ask(Row a, Row prefix, Origin o) {
    Range full{0, Id(table.size())};
    Range r = full.keep(table, o.state(prefix),
                        [](const Record &e) { return e.state; });
    std::array<Range, reach + 1> spans{};
    Id width = 0, longer = 0;
    for (Id j = 0; j < reach; ++j) {
      Id query = part(a, prefix, o.a, prefix.size(), j);
      auto s =
          r.keep(table, query, [&](const Record &e) { return part(e, j); });
      if (!s.size())
        break;
      r = s;
      width = j + 1;
      spans[width] = s;
      if (three(s))
        longer = width;
    }
    Levels response;
    if (!source_first && width >= 2 && width != longer) {
      Ballot fresh;
      response.all = count(r, fresh, false).chosen;
      response.all.columns = width;
    }
    for (Id w = longer; w >= 2; --w) {
      if (w < longer && spans[w].name() == spans[w + 1].name())
        continue;
      Ballot fresh;
      const auto &ballot = count(spans[w], fresh, w == longer);
      auto d = ballot.chosen;
      d.columns = w;
      if (w == longer) {
        response.three = d;
        if (source_first)
          break;
        response.merged = ballot.merge(a, o);
        if (longer == width)
          response.all = d;
      }
      if (d.marked.majority()) {
        response.retreat = d;
        break;
      }
    }
    return response;
  }
};
inline Id project(Decision chosen, Row a, Origin o) {
  return project(chosen.marked.value, a, o);
}
} // namespace prose_pair
