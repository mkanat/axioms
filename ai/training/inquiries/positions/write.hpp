// Reposition a Collection using the same question and passage columns.
#pragma once

#include "matrix.hpp"
#include <set>
#include <string_view>

namespace positions {

struct Fraction {
  Count n{}, d = 1;
  auto operator<=>(const Fraction &b) const {
    using Wide = unsigned __int128;
    return (Wide(n) * b.d) <=> (Wide(b.n) * d);
  }
};

struct Form {
  Fraction interior, exterior;
  Fraction selected() const { return exterior.n ? exterior : interior; }
};
inline Form evidence(const Matrix &m, const Training &t, Key interior,
                     Key exterior) {
  auto support = [&](Key key) {
    Count n = count(m.hits, key);
    if (n < minimum_form)
      return Fraction{};
    return Fraction{n, t.exposure.at(key)};
  };
  return {support(interior), support(exterior)};
}

struct Weight {
  int level{};
  Fraction size;
  auto operator<=>(const Weight &b) const {
    if (level != b.level)
      return level <=> b.level;
    return size <=> b.size;
  }
};
inline Weight value(Fraction f) { return {f.n ? 1 : 0, f}; }
inline Weight raw(Count n) { return value({n, 1}); }

inline Weight joint(Count signed_count, Fraction shape) {
  if (!signed_count)
    return value(shape);
  if (!shape.n)
    return {2, {signed_count, 1}};
  if (std::numeric_limits<Count>::max() / shape.n < signed_count)
    throw std::overflow_error("Too many position pairs");
  return {3, {signed_count * shape.n, shape.d}};
}

struct Span {
  int i{}, j{};
  bool earlier(Span b) const {
    return j - i != b.j - b.i ? j - i < b.j - b.i : i < b.i;
  }
};
struct Winner {
  Weight weight;
  Span span;
  int sites{};
  void add(Span s, Weight w) {
    if (!w.level)
      return;
    auto order = w <=> weight;
    if (order > 0) {
      weight = w;
      span = s;
      sites = 1;
    } else if (order == 0) {
      ++sites;
      if (s.earlier(span))
        span = s;
    }
  }
};
struct Proposal {
  Span span;
  Weight weight;
  Count voted;
  Fraction form;
  bool flanks;
  bool better(const Proposal &b) const {
    auto order = weight <=> b.weight;
    return order > 0 || (order == 0 && span.earlier(b.span));
  }
};

enum Source {
  Both,
  Left,
  Right,
  Reverse,
  Unsigned,
  Erased,
  Distance,
  All,
  Shuffled,
  Sources
};
using Votes = std::array<Count, Sources>;

inline const Column &column(const std::vector<Column> &data, int pos) {
  static constexpr Column empty{};
  return pos < int(data.size()) ? data[pos] : empty;
}
inline Count ordinary(const Matrix &m, int left, int right, int off) {
  return column(m.from_start, left)[off] + column(m.from_end, right)[off];
}

// Cache the observed strengths for each question position at all
// displacements. No suggested answer has entered the calculation.
struct Positions {
  std::vector<std::array<Votes, 2 * radius + 1>> table;
  std::vector<std::pair<int, int>> matches;

  Positions(const Group &g, const Group &every, const Row &p, const Row &q,
            const std::vector<std::pair<int, int>> &extra)
      : table(q.size()), matches(extra) {
    for (auto [a, b] : extra)
      if (a < 0 || b < 0 || a >= size(q) || b >= size(p))
        throw std::out_of_range("Additional contact outside visible words");
    for (int a = 0; a < size(q); ++a) {
      for (int b = 0; b < size(p); ++b)
        if (p[b].folded == q[a].folded)
          matches.emplace_back(a, b);
      int e = size(q) - a - 1;
      auto &before = column(g.given.from_start, a);
      auto &after = column(g.given.from_end, e);
      for (int k = 0; k <= 2 * radius; ++k) {
        auto &v = table[a][k];
        v[Left] = before[k];
        v[Right] = after[k];
        v[Both] = v[Left] + v[Right];
        v[Reverse] = before[2 * radius - k] + after[2 * radius - k];
        v[Unsigned] = v[Both] + v[Reverse];
        v[Erased] = before[radius] + after[radius];
        v[Distance] = g.given.passage[k];
        v[All] = ordinary(every.given, a, e, k);
        v[Shuffled] = ordinary(g.rotated, a, e, k);
      }
    }
    std::ranges::sort(matches);
    matches.erase(std::unique(matches.begin(), matches.end()), matches.end());
  }

  static int displacement(Span s, int p) {
    return p < s.i ? p - s.i : p >= s.j ? p - s.j + 1 : 0;
  }

  struct Total {
    Votes all{};
    Count single{};
  };

  template <bool controls> Total gather(Span s) const {
    Total total;
    Votes best{};
    int seen = -1;
    constexpr int n = controls ? int(Sources) : 1;
    auto flush = [&]() {
      for (int k = 0; k < n; ++k)
        total.all[k] += best[k];
      total.single = std::max(total.single, best[Both]);
      best = {};
    };
    for (auto [q, p] : matches) {
      int d = displacement(s, p);
      if (!d || d < -radius || d > radius)
        continue;
      if (seen != q) {
        flush();
        seen = q;
      }
      auto &strength = table[q][radius + d];
      for (int k = 0; k < n; ++k)
        best[k] = std::max(best[k], strength[k]);
    }
    flush();
    return total;
  }
};

enum Method : size_t {
  Combined,
  Signed,
  Single,
  Start,
  End,
  Project,
  Reflected,
  Magnitude,
  Bag,
  Alone,
  Rotate,
  Appearance,
  Number,
  Inside,
  Around,
  RawReverse,
  RawUnsigned,
  RawErased,
  OneWord,
  First,
  Frequency,
  Silent,
  Methods
};
constexpr std::array<std::string_view, Methods> labels = {
    "combined",      "signed",       "single",     "start",    "end",
    "distance",      "reflected",    "unsigned",   "erased",   "root",
    "rotated",       "form",         "count",      "interior", "flanks",
    "reflected_raw", "unsigned_raw", "erased_raw", "one",      "first",
    "frequency",     "silent"};

struct Ballot {
  std::array<Winner, Methods> best{};
  std::vector<Proposal> proposals;
  int k;
  Key head;
  const Group &every;
  const Group &g;
  Positions positions;
  Ballot(const Training &t, const Row &p, const Row &q,
         const std::vector<std::pair<int, int>> &extra)
      : k(t.match(q)), head(prefix(q, k)), every(t.tables.at(0)),
        g(t.tables.at(head)), positions(g, every, p, q, extra) {}

  void compare(const Training &t, Span s, Key f, Key flanked,
               const Terms &words, const Positions::Total &votes,
               const Form &a) {
    const auto &v = votes.all;
    Fraction r = a.selected();
    best[Signed].add(s, raw(v[Both]));
    best[Single].add(s, joint(votes.single, r));
    best[Start].add(s, joint(v[Left], r));
    best[End].add(s, joint(v[Right], r));
    best[Project].add(s, joint(v[Distance], r));
    best[Reflected].add(s, joint(v[Reverse], r));
    best[Magnitude].add(s, joint(v[Unsigned], r));
    best[Bag].add(s, joint(v[Erased], r));
    best[Alone].add(
        s, joint(v[All], evidence(every.given, t, f, flanked).selected()));
    best[Rotate].add(
        s, joint(v[Shuffled], evidence(g.rotated, t, f, flanked).selected()));
    best[Appearance].add(s, value(r));
    best[Number].add(s, joint(v[Both], {r.n, 1}));
    best[Inside].add(s, joint(v[Both], a.interior));
    best[Around].add(s, joint(v[Both], a.exterior));
    best[RawReverse].add(s, raw(v[Reverse]));
    best[RawUnsigned].add(s, raw(v[Unsigned]));
    best[RawErased].add(s, raw(v[Erased]));
    if (s.i + 1 == s.j)
      best[OneWord].add(s, joint(v[Both], r));
    if (s.i == 0 && s.j == 1)
      best[First].add(s, raw(1));
    if (auto it = t.frequency.find(words); it != t.frequency.end())
      best[Frequency].add(s, raw(it->second));
  }

  template <bool controls> void elect(const Training &t, const Row &p) {
    Terms words;
    for (int i = 0; i < size(p); ++i) {
      Key f = 0;
      words.clear();
      for (int j = i + 1; j <= std::min(i + width, size(p)); ++j) {
        f = f * 16 + p[j - 1].form;
        Key flanked = flank(f, p, i, j);
        Span s{i, j};
        auto votes = positions.gather<controls>(s);
        auto a = evidence(g.given, t, f, flanked);
        Count n = votes.all[Both];
        Weight choice = joint(n, a.selected());
        best[Combined].add(s, choice);
        if (choice.level)
          proposals.push_back({s, choice, n, a.selected(), a.exterior.n != 0});
        if constexpr (controls) {
          words.push_back(p[j - 1].folded);
          compare(t, s, f, flanked, words, votes, a);
        }
      }
    }
  }

  std::vector<Proposal> rank(const Row &p, size_t limit) {
    std::ranges::sort(proposals, [](const Proposal &a, const Proposal &b) {
      return a.better(b);
    });
    std::set<Terms> seen;
    std::vector<Proposal> out;
    for (auto &a : proposals) {
      if (a.weight.level != best[Combined].weight.level || out.size() == limit)
        break;
      Terms answer;
      for (int pos = a.span.i; pos < a.span.j; ++pos)
        answer.push_back(p[pos].original);
      if (seen.insert(std::move(answer)).second)
        out.push_back(a);
    }
    return out;
  }
};

} // namespace positions
