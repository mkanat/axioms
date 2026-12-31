// The comparison keeps exactly the ordinary and Simple columns of the
// first study. Only the proposed relation to the ordinary origin changes.
#pragma once
#include "../lookup.hpp"

namespace signed_position {
using namespace prose_pair;
enum Way : Id {
  ordinary,
  back,
  single_plus,
  single_back,
  single,
  expand,
  nearest,
  reflect,
  stay,
  raw,
  same,
  first,
  popular,
  one,
  base,
  transfer,
  varied,
  diffuse,
  fresh,
  rich,
  alone,
  constant,
  later,
  earlier,
  ways
};
constexpr std::array labels{
    "ordinary", "return",  "single_plus", "single_back", "single", "expand",
    "nearest",  "reflect", "stay",        "raw",         "same",   "first",
    "popular",  "one",     "base",        "transfer",    "varied", "diffuse",
    "fresh",    "rich",    "alone",       "constant",    "later",  "earlier"};
static_assert(labels.size() == ways);
constexpr Id observations = nearest + 1;
constexpr Id zero = role + maximum;
constexpr uint8_t absent = 255;
struct Offsets {
  uint8_t ahead = absent, behind = absent, unique = absent, closest = absent;
  std::array<Id, observations> generate(Id literal) const {
    const auto code = [&](Id offset) {
      return offset == absent ? literal : role + offset;
    };
    auto prior = ahead == absent ? behind : ahead;
    auto single = ahead == absent ? unique : ahead;
    return {code(ahead),
            code(prior),
            code(unique > maximum ? single : ahead),
            code(unique < maximum ? single : ahead),
            code(single),
            code(prior == absent ? unique : prior),
            code(closest)};
  }
};
inline Offsets measure(Row a, Row t, Id u, Id b) {
  if (b == t.size())
    return {};
  Id x = t[b];
  if (at(a, u) == x)
    return {maximum, maximum, maximum, maximum};
  Id y = at(t, b + 1);
  Id count = 0, gap = maximum + 1;
  Offsets result;
  for (Id i = 0; i < a.size(); ++i) {
    if (a[i] != x)
      continue;
    ++count;
    auto d = distance(i, u);
    if (d > maximum)
      continue;
    auto mark = uint8_t(maximum + i - u);
    if (d <= gap) {
      result.closest = mark;
      gap = d;
    }
    if (at(a, i + 1) == y) {
      if (i < u)
        result.behind = mark;
      if (i > u && result.ahead == absent)
        result.ahead = mark;
    }
  }
  if (count == 1)
    result.unique = result.closest;
  return result;
}
inline Id apply(Id code, Row a, Id u) {
  if (code == pass || code < role)
    return code;
  auto n = int64_t(u) + int64_t(code) - zero;
  return n < 0 || n > int64_t(a.size()) ? pass : at(a, Id(n));
}
struct Motion {
  Site target;
  Id u, state;
  Offsets offsets;
};
struct Support {
  std::array<Count, observations> ballot;
  Count literal;
  Words contributors;
  bool diverse = false;
  bool missing(Id x) const {
    return !std::binary_search(contributors.begin(), contributors.end(), x);
  }
};
struct Advice {
  Support many;
  Count sole;
};
class Positions {
  const Books &books;
  std::vector<Motion> record;
  bool other;
  std::unordered_map<Big, Support> cache;
  Id part(Row a, Row t, Id u, Id b, Id j) const {
    j ^= Id(other);
    return j % 2 ? at(a, u + j / 2) : left(t, b, j / 2 + 1);
  }
  Id part(const Motion &m, Id j) const {
    auto &page = books[m.target.page];
    return part(page.source, page.target, m.u, m.target.b, j);
  }
  bool three(Range r) const {
    if (r.size() < 3)
      return false;
    Id l = record[r.first].target.page, h = l;
    for (Id i = r.first + 1; i < r.last; ++i) {
      auto p = record[i].target.page;
      if (p != l && p != h) {
        if (l != h)
          return true;
        h = p;
      }
    }
    return false;
  }
  Support count(Range r) {
    if (r.size() >= 32) {
      auto p = cache.find(r.name());
      if (p != cache.end())
        return p->second;
    }
    std::array<Votes, observations> groups;
    Votes literal;
    for (Id i = r.first; i < r.last; ++i) {
      auto &m = record[i];
      auto s = m.target;
      auto word = at(books[s.page].target, s.b);
      auto all = m.offsets.generate(word);
      literal.add(word, s);
      for (Id j = 0; j < observations; ++j)
        groups[j].add(all[j], s);
    }
    Support c;
    c.literal = literal.winner;
    for (Id j = 0; j < observations; ++j)
      c.ballot[j] = groups[j].winner;
    auto motion = c.ballot[expand];
    if (motion.majority() && motion.value >= role && motion.value != zero) {
      Votes by_spelling;
      for (Id i = r.first; i < r.last; ++i) {
        auto &m = record[i];
        auto s = m.target;
        auto word = at(books[s.page].target, s.b);
        if (m.offsets.generate(word)[expand] == motion.value)
          by_spelling.add(word, s);
      }
      check(by_spelling.winner.total == motion.n,
            "Inconsistent movement count");
      c.diverse = !by_spelling.winner.majority();
      for (auto &[word, bucket] : by_spelling.tab)
        c.contributors.push_back(word);
      std::ranges::sort(c.contributors);
    }
    if (r.size() >= 32)
      cache.emplace(r.name(), c);
    return c;
  }

public:
  explicit Positions(const Books &data, bool reversed)
      : books(data), other(reversed) {
    Id size = 0;
    for (auto &pair : data)
      size += pair.target.size() + 1;
    record.reserve(size);
    for (Id i = 0; i < books.size(); ++i) {
      Row a = books[i].source, t = books[i].target;
      Origin o;
      for (Id b = 0; b <= t.size(); ++b) {
        Row prefix = t.first(b);
        if (b)
          o.extend(a, prefix);
        record.push_back({{i, b}, o.a, o.state(prefix), measure(a, t, o.a, b)});
      }
    }
    std::sort(record.begin(), record.end(),
              [&](const Motion &a, const Motion &b) {
                if (a.state != b.state)
                  return a.state < b.state;
                for (Id j = 0; j < 16; ++j) {
                  Id x = part(a, j), y = part(b, j);
                  if (x != y)
                    return x < y;
                }
                return a.target < b.target;
              });
  }
  Advice ask(Row a, Row p, Origin o) {
    Range full{0, Id(record.size())};
    auto current =
        full.keep(record, o.state(p), [](auto &r) { return r.state; });
    Range chosen{0, 0};
    Id width = 0;
    for (Id j = 0; j < 16; ++j) {
      auto s = current.keep(record, part(a, p, o.a, p.size(), j),
                            [&](auto &r) { return part(r, j); });
      if (!s.size())
        break;
      current = s;
      width = j + 1;
      if (width >= 2 && three(s))
        chosen = s;
    }
    Advice advice;
    if (chosen.size())
      advice.many = count(chosen);
    if (!other && width >= 2) {
      advice.sole = current.name() == chosen.name()
                        ? advice.many.ballot[expand]
                        : count(current).ballot[expand];
    }
    return advice;
  }
};
struct Reply {
  std::array<Id, ways> word;
  Id observed = pass, reverse = pass, reflected = pass;
};

class Engine {
  Literal literals;
  Positions target_first, source_first;

public:
  explicit Engine(const Books &data)
      : literals(data), target_first(data, false), source_first(data, true) {}
  Reply answer(Row a, Row p, Origin o) {
    Reply result{};
    auto source = o.advance(a, p);
    auto literal = literals.ask(p, source);
    bool stays =
        o.exact(p) || (o.aligned(p) && o.width &&
                       (o.width + 1 >= literal.width || literal.attested));
    Id prior = stays || literal.top.value == pass ? source : literal.top.value;
    result.word.fill(prior);
    auto l = target_first.ask(a, p, o);
    auto r = source_first.ask(a, p, o);
    auto use = [&](Id w) { return w == pass ? prior : w; };
    for (Id i = 0; i < observations; ++i) {
      auto left = l.many.ballot[i], right = r.many.ballot[i];
      Id u = left.majority() ? apply(left.value, a, o.a) : pass;
      Id v = right.majority() ? apply(right.value, a, o.a) : pass;
      if (i == expand) {
        result.word[first] = use(u);
        result.word[popular] = use(apply(left.value, a, o.a));
        result.word[one] = use(apply(l.sole.value, a, o.a));
      }
      if (u == pass || u != v)
        continue;
      result.word[i] = u;
      if (i == expand) {
        result.observed = left.value;
        result.reverse = right.value;
        result.word[raw] = l.many.literal.value;
        if (left.value == right.value)
          result.word[same] = u;
        bool moved = left.value >= role;
        result.reflected = moved ? apply(zero + zero - left.value, a, o.a) : u;
        result.word[reflect] = use(result.reflected);
        result.word[stay] = moved ? at(a, o.a) : u;
      }
    }
    for (Id j = transfer; j < ways; ++j)
      result.word[j] = result.word[ordinary];
    if (result.observed >= role && result.observed != zero &&
        result.observed != pass && result.observed == result.reverse) {
      auto w = result.word[expand];
      auto x = l.many.contributors.size(), y = r.many.contributors.size();
      bool many = l.many.diverse && r.many.diverse,
           absent = l.many.missing(w) && r.many.missing(w);
      result.word[transfer] = w;
      if (x >= 2 && y >= 2)
        result.word[varied] = w;
      if (many) {
        result.word[diffuse] = w;
        result.word[result.observed > zero ? later : earlier] = w;
        if (std::ranges::count(a, w) == 1)
          result.word[alone] = w;
        if (absent && x >= 3 && y >= 3)
          result.word[rich] = w;
      }
      if (absent)
        result.word[fresh] = w;
      if (x == 1 && y == 1)
        result.word[constant] = w;
    }
    return result;
  }
};
} // namespace signed_position
