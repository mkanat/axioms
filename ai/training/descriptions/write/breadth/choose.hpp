#pragma once
#include "../vote.hpp"

namespace breadth {
using namespace descriptions;

// 'first' is only needed by the maximum-run control in the earlier
// experiment. Reuse that storage here for the three-flank comparison.
inline constexpr Variant tri = first;
enum class Prefer { any, linked, common };
enum class Count { pages, positions, origins };

struct Grounds {
  Id linked = 0, common = 0, found = 0;
  void set(const Data &data, Span paragraph, Span prior, Span proposal) {
    for (Id w : proposal) {
      if (std::ranges::find(paragraph, w) != paragraph.end()) {
        ++found;
        continue;
      }
      linked += std::ranges::find(prior, w) != prior.end();
      auto k = data.know(w);
      common += 2 * k.both > k.shorter;
    }
  }
};

struct Rows {
  const Data &data;
  Seq visible;
  std::vector<Proposal> pages;
  std::vector<std::array<Grounds, 2>> grounds;

  explicit Rows(const Data &source) : data(source) {}
  void load(Span p) {
    if (same(visible, p))
      return;
    visible = copy(p);
    pages.clear();
    grounds.clear();
    for (auto s : align(data, p)) {
      auto prior = data.prose(s.page);
      auto &q = pages.emplace_back(data, p, s);
      if (q.text[less] == q.text[repeated])
        q.text[tri] = q.text[less];
      else {
        auto &original = q.text[raw];
        q.text[tri] =
            transfer(p, original, choose(differences(p, prior, original), 3));
      }
      auto &pair = grounds.emplace_back();
      pair[0].set(data, p, prior, q.text[raw]);
      pair[1].set(data, p, prior, q.text[less]);
    }
  }
  const Grounds &info(const Support &s) const {
    return grounds.at(s.p - pages.data())[s.text == &s.p->text[less]];
  }

  Pool prefer(const Pool &pool, Prefer rule) const {
    Pool result;
    Id best = missing;
    for (auto &s : pool) {
      auto &g = info(s);
      Id n = rule == Prefer::common ? g.common : g.linked;
      if (n < best) {
        best = n;
        result.clear();
      }
      if (n == best)
        result.push_back(s);
    }
    return result;
  }

  // Each admitted page still supplies a whole answer. What counts as one
  // observation changes across the three direct comparisons.
  Written elect(const Pool &pool, Count what, const Written &fallback) const {
    if (pool.empty())
      return fallback;
    if (pool.size() == 1)
      return pool.front().finish();
    std::map<Seq, Id> tally;
    Id best = 0;
    auto *winner = &pool.front();
    for (auto &s : pool) {
      Id n = 1;
      if (what == Count::positions)
        n = s.p->s.width + s.p->s.extra;
      if (what == Count::origins)
        n += info(s).found;
      tally[*s.text] += n;
    }
    for (auto &s : pool) {
      Id n = tally.at(*s.text);
      if (n > best) {
        best = n;
        winner = &s;
      }
    }
    return winner->finish();
  }
};

// Start and the estimated End jointly define each remaining column.
inline Written parallel(Pool pool, const Written &fallback) {
  if (pool.empty())
    return fallback;
  std::map<Id, Id> totals;
  for (auto &s : pool)
    ++totals[s.text->size()];
  Id count = 0, end = 0;
  for (auto &s : pool)
    if (auto n = totals.at(s.text->size()); n > count) {
      count = n;
      end = s.text->size();
    }
  std::erase_if(pool, [&](auto &s) { return s.text->size() != end; });
  Seq out;
  for (Id k = pool.front().position; k < end; ++k)
    out.push_back(mass(pool, k));
  for (auto &s : pool)
    if (same(out, s.remaining()))
      return {out, s.p->s.page};
  return {out, missing};
}

// Sites here can have different prefix lengths, so compare the remaining
// Collections alone. End with an empty remainder is an ordinary vote.
inline Written suffix(const Pool &pool, const Written &fallback) {
  if (pool.empty())
    return fallback;
  std::map<Seq, Id> tally;
  for (auto &s : pool)
    ++tally[copy(s.remaining())];
  Id best = 0;
  auto *winner = &pool.front();
  for (auto &s : pool)
    if (Id n = tally.at(copy(s.remaining())); n > best) {
      best = n;
      winner = &s;
    }
  return winner->finish();
}

struct Match {
  std::array<Id, 2> best{};
  Pool pool;
  void propose(Support s, std::array<Id, 2> rank) {
    if (rank > best) {
      best = rank;
      pool.clear();
    }
    if (rank == best && (pool.empty() || pool.back().p != s.p))
      pool.push_back(s);
  }
};

inline Pool tail(const Pool &pool, Span known) {
  Match hits;
  for (auto s : pool) {
    Span text = *s.text;
    for (Id k = 1; k <= text.size(); ++k) {
      if (text[k - 1] != known.back())
        continue;
      Id m = 1;
      while (m < known.size() && m < k &&
             text[k - 1 - m] == known[known.size() - 1 - m])
        ++m;
      s.position = k;
      hits.propose(s, {m, Id(k == known.size())});
    }
  }
  return hits.pool;
}

inline Pool edge(const Pool &pool, const Rows &rows, Span known) {
  Match hits;
  for (auto s : pool) {
    Span text = *s.text;
    Id i = 0;
    while (i < known.size() && i < text.size() && known[i] == text[i])
      ++i;
    if (i >= text.size() || i >= known.size() || known.size() - i > extent ||
        i < hits.best[0])
      continue;
    auto prior = rows.data.prose(s.p->s.page);
    auto x = known.subspan(i);
    if (includes(prior, x) || !includes(rows.visible, x))
      continue;
    for (Id v = 1; v <= extent && i + v <= text.size(); ++v) {
      auto y = text.subspan(i, v);
      if (x.back() == y.back() || !includes(prior, y) ||
          includes(rows.visible, y))
        continue;
      s.position = i + v;
      hits.propose(s, {i, missing - v});
      break;
    }
  }
  return hits.pool;
}
} // namespace breadth
