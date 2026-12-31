// Verify a vote by grouping complete tuples, without traversing the writer's
// tree of possible columns. Every collision compares all six Masses.
#pragma once
#include "tables.hpp"
#include <tuple>

namespace literal::check {
using Words = std::array<Id, horizon>;
struct Bin {
  Id n = 0, first = 0;
  void put(Id p) {
    if (!n || first > p)
      first = p;
    ++n;
  }
};

struct Tie {
  Id whole_first = 0, first_whole = 0;
};

struct Pair {
  Id width = 0, whole = 0, column = 0;
  explicit Pair(Reply r = {})
      : width(r.width), whole(r.whole), column(r.column) {}
};

struct Extra {
  Tie one, three;
  Pair two, sites;
};
static_assert(sizeof(Extra) == 10 * sizeof(Id));

struct Verified {
  Reply basic;
  Tie ties;
};

inline Wide hash(const Words &w) {
  Wide out = 0;
  for (auto x : w)
    out = out * 1000003u + x;
  return out ^ (out >> 33);
}

class Recount {
  struct Entry {
    Words w;
    Bin count;
  };
  using Choice = std::tuple<Id, Id, Id>;
  const Training &train;
  std::vector<Bin> counts;
  std::vector<Id> used, seen, live;
  std::vector<Entry> table;
  std::vector<Id> filled;
  Id step = 0;
  Choice by_whole, by_first;
  Reply answer;

  Words continuation(Id p) const {
    Words out{};
    for (Id &x : out)
      if (!(x = train.text[++p]))
        break;
    return out;
  }

  void tally(View origins, size_t size, size_t buckets) {
    // Open addressing for complete answers. Logical size is reset per
    // group so a single large vote never makes many small ones expensive.
    if (table.size() < size)
      table.resize(size);
    for (Id p : origins) {
      auto w = continuation(p);
      size_t i = (hash(w) / buckets) & (size - 1);
      while (table[i].count.n && table[i].w != w)
        i = (i + 1) & (size - 1);
      auto &e = table[i];
      if (!e.count.n) {
        // Heavy identical replies need one slot, even in a very large
        // bucket. Grow only if there are enough distinct replies.
        if (filled.size() * 2 >= size) {
          for (Id j : filled)
            table[j].count = {};
          filled.clear();
          return tally(origins, size * 2, buckets);
        }
        filled.push_back(i);
        e.w = w;
      }
      e.count.put(p);
    }
    for (Id i : filled) {
      auto &e = table[i];
      const auto [n, first] = e.count;
      auto leading = counts[e.w[0]].n;
      by_whole = std::max(by_whole, Choice{n, leading, UINT32_MAX - first});
      by_first = std::max(by_first, Choice{leading, n, UINT32_MAX - first});
      if (n > answer.votes) {
        answer.votes = n;
        answer.whole = first;
        answer.flags = 0;
      } else if (n == answer.votes) {
        answer.whole = std::min(answer.whole, first);
        answer.flags = 1;
      }
      e.count = {};
    }
    filled.clear();
  }

  void add(Id pos, Id d) {
    Id token = train.text[pos + d];
    if (!counts[token].n)
      used.push_back(token);
    counts[token].put(pos);
  }

  void columns(View origins) {
    for (Id d = 1; d <= horizon; ++d) {
      if (d > 1)
        for (Id p : origins)
          add(p, d);
      Bin best;
      bool tied = false;
      for (Id k : used) {
        auto c = counts[k];
        if (c.n > best.n) {
          best = c;
          tied = false;
        } else if (c.n == best.n) {
          tied = true;
          best.first = std::min(best.first, c.first);
        }
        counts[k] = {};
      }
      used.clear();
      answer.column = best.first;
      if (d == 1)
        answer.first_votes = best.n;
      if (tied)
        answer.flags |= d == 1 ? 6 : 2;
      Id selected = train.text[best.first + d];
      if (!selected || d == horizon || best.n == 1)
        break;
      if (d == 1)
        live.resize(best.n);
      Id i = 0;
      for (Id p : origins)
        if (train.text[p + d] == selected)
          live[i++] = p;
      origins = View(live.data(), i);
    }
  }

public:
  explicit Recount(const Training &t)
      : train(t), counts(t.counts.size()), seen(t.pages.begin.size()) {}
  Verified vote(View origins, Id width) {
    if (origins.empty())
      throw std::runtime_error("Missing eligible sites");
    if (origins.size() == 1) {
      Id p = origins[0];
      return {{width, 1, 1, p, 1, p, 1, 0}, {p, p}};
    }
    ++step;
    answer = {width, Id(origins.size())};
    by_whole = by_first = {};
    for (Id p : origins) {
      Id &stamp = seen[train.pages.at(p)];
      if (stamp != step) {
        ++answer.pages;
        stamp = step;
      }
      add(p, 1);
    }
    constexpr size_t capacity = 100000;
    if (origins.size() <= capacity)
      tally(origins, std::bit_ceil(origins.size() * 2), 1);
    else {
      // Identical tuples always share a bucket. This bounds memory even on
      // the most common last Masses. Count each bucket without approximation.
      std::vector<std::vector<Id>> buckets((origins.size() + capacity - 1) /
                                           capacity);
      for (auto &b : buckets)
        b.reserve(capacity + capacity / 10);
      for (Id p : origins)
        buckets[hash(continuation(p)) % buckets.size()].push_back(p);
      for (auto &b : buckets)
        tally(b, std::bit_ceil(2 * capacity), buckets.size());
    }
    columns(origins);
    return {answer,
            {UINT32_MAX - std::get<2>(by_whole),
             UINT32_MAX - std::get<2>(by_first)}};
  }
};

} // namespace literal::check
