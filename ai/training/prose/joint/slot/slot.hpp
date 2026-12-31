// Align P X Q against P Y Q Z, then X B F against Y B Z on two other pages.
#pragma once
#include "../gap/match.hpp"
#include <unordered_map>

namespace slot {
using namespace prose;
constexpr Id lower = 2, upper = 5, limit = 2048;

enum Name {
  exact,
  every,
  shared,
  distinct,
  matched,
  frequency,
  closest,
  moved,
  reversed,
  allow,
  other,
  total
};
constexpr std::array labels{"exact",    "every",     "shared",  "distinct",
                            "matched",  "frequency", "closest", "moved",
                            "reversed", "allow",     "other"};
static_assert(labels.size() == total);
inline Id shift(Id d) { return d == 2 ? 3 : 2; }

struct Ballot {
  Id n = 0, f = 0, votes = 0, xp = 0;
};
struct Support {
  Id yp = 0, flags = 0;
};
struct Frame {
  Id i = 0, length = 0, d = 0, donor = 0, x = 0, y = 0, z = 0;
  std::array<Ballot, total> methods{};
  Support main{}, alternate{};
};
static_assert(sizeof(Frame) == 55 * sizeof(Id));

using Middle = std::array<Id, upper - 1>;
struct Index {
  size_t operator()(const Middle &b) const {
    uint64_t k = 0;
    for (Id m : b)
      k = (k + m) * 11400714819323198485ULL;
    return k ^ (k >> 32);
  }
};

// Only the two earliest sites on different pages can ever be needed.
// An X site can disqualify at most one of them.
struct Sources {
  Id first = 0, page = 0, second = 0;
  void add(Id p, Id from) {
    if (!first || p < first) {
      if (first && page != from)
        second = first;
      first = p;
      page = from;
    } else if (from != page && (!second || p < second))
      second = p;
  }
  Id for_page(Id r) const { return page == r ? second : first; }
};
struct AtY {
  Sources any, same, different, later, before;
};
struct AtX {
  Id p, f, page;
  Middle b;
  Id same, any, different, later, before;
};

template <class Page> class Reader {
  Span words, counts, positions;
  const Page &page;
  std::unordered_map<Middle, AtY, Index> sources;
  std::vector<AtX> candidates;
  struct Choice {
    Id votes = 0, first = 0;
  };
  std::unordered_map<Id, Choice> choices;

  Span sites(Id x) const {
    return positions.subspan(counts[x], counts[x + 1] - counts[x]);
  }
  Id count(Id x) const {
    return x + 1 < counts.size() ? counts[x + 1] - counts[x] : 0;
  }
  Middle between(Id p, Id j) const {
    Middle b{};
    for (Id k = 1; k < j; ++k) {
      b[k - 1] = words[p + k];
      if (!b[k - 1])
        break;
    }
    return b;
  }
  void find(const Frame &r, Id j) {
    sources.clear();
    candidates.clear();
    Id home = page(r.donor);
    Middle q = between(r.donor + 1 - r.d, r.d);
    for (Id p : sites(r.y)) {
      Id from = page(p);
      if (from == home)
        continue;
      Middle b = between(p, j);
      if (b[j - 2] && b != q && words[p + j]) {
        auto &src = sources[b];
        src.any.add(p, from);
        (words[p + j] == r.z ? src.same : src.different).add(p, from);
        if (words[p + j + 1] == r.z)
          src.later.add(p, from);
      }
      if (p >= j && words[p - j] == r.z) {
        b = between(p - j, j);
        if (b[j - 2] && b != q)
          sources[b].before.add(p, from);
      }
    }
    for (Id p : sites(r.x)) {
      Id from = page(p);
      if (from == home)
        continue;
      Middle b = between(p, j);
      if (!b[j - 2] || b == q)
        continue;
      Id f = words[p + j];
      if (!f || f == r.x || f == r.y)
        continue;
      auto it = sources.find(b);
      if (it == sources.end()) {
        candidates.push_back({p, f, from, b, 0, 0, 0, 0, 0});
        continue;
      }
      auto &src = it->second;
      candidates.push_back(
          {p, f, from, b, src.same.for_page(from), src.any.for_page(from),
           src.different.for_page(from), src.later.for_page(from),
           src.before.for_page(from)});
    }
    std::ranges::sort(candidates, {}, &AtX::p);
  }

  Ballot elect(Name name, Id z, Id m = 0) {
    choices.clear();
    Ballot out;
    for (const auto &a : candidates) {
      if (a.f == z && name != allow)
        continue;
      bool eligible = false;
      switch (name) {
      case exact:
      case other:
      case allow:
        eligible = a.same;
        break;
      case every:
        eligible = true;
        break;
      case distinct:
        eligible = a.different;
        break;
      case shared:
      case closest:
      case frequency:
        eligible = a.any;
        break;
      case moved:
        eligible = a.later;
        break;
      case reversed:
        eligible = a.before;
        break;
      case matched:
        eligible = a.any && out.n < m;
        break;
      default:
        throw std::runtime_error("Unknown vote");
      }
      if (!eligible)
        continue;
      ++out.n;
      Choice &c = choices[a.f];
      if (!c.votes++)
        c.first = a.p;
    }
    Id high = 0;
    for (auto &[f, c] : choices) {
      Id score = c.votes;
      if (name == frequency)
        score = count(f);
      if (name == closest)
        score = missing -
                (std::max(count(f), count(z)) - std::min(count(f), count(z)));
      if (score > high || (score == high && c.first < out.xp)) {
        high = score;
        out.votes = c.votes;
        out.f = f;
        out.xp = c.first;
      }
    }
    require((out.n == 0) == (out.f == 0), "Missing winner");
    return out;
  }
  Support proof(const Frame &r, Name name) const {
    auto &a = r.methods[name];
    if (!a.n)
      return {};
    auto &winner = *std::ranges::lower_bound(candidates, a.xp, {}, &AtX::p);
    require(winner.p == a.xp && winner.same, "Missing supporting position");
    Support s{winner.same, 0};
    for (auto &c : candidates)
      if (c.f == a.f && c.same) {
        if (c.page != winner.page)
          s.flags |= 1;
        if (c.b != winner.b)
          s.flags |= 2;
      }
    Middle q = between(r.donor + 1 - r.d, r.d);
    for (Id p : sites(r.x)) {
      Middle b = between(p, r.d);
      if (!b[r.d - 2] || words[p + r.d] != a.f)
        continue;
      s.flags |= 4;
      if (b == q)
        s.flags |= 8;
    }
    require(name != exact || (s.flags & 4), "Missing original displacement");
    return s;
  }

public:
  Reader(Span text, Span offsets, Span sites, const Page &where)
      : words(text), counts(offsets), positions(sites), page(where) {}
  bool choose(Id i, Span prompt, const gap::Decision &g, Frame &r) {
    if (g.empty())
      return false;
    Id k = g.column + 1;
    Id d = 1;
    while (d <= upper && d <= g.length &&
           prompt[prompt.size() - d] == words[k - d])
      ++d;
    if (d > upper)
      return false;
    require(d >= lower && d < g.length, "Missing gap position");
    Id x = prompt[prompt.size() - d], y = words[k - d], z = words[k];
    if (!z || z == x || z == y || !count(x) || count(x) > limit ||
        count(y) > limit)
      return false;
    r = {i, g.length, d, g.column, x, y, z};
    find(r, d);
    for (Id j = 0; j < other; ++j)
      r.methods[j] = elect(static_cast<Name>(j), z, r.methods[exact].n);
    require(r.methods[matched].n == r.methods[exact].n, "Unequal vote counts");
    r.main = proof(r, exact);
    find(r, shift(d));
    r.methods[other] = elect(other, z);
    r.alternate = proof(r, other);
    return true;
  }
};
} // namespace slot
