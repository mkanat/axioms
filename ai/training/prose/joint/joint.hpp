// Compare positions in many training rows with a visible prefix. One chosen
// occurrence of X is present at the same displacement in every row counted.
#pragma once
#include "../position.hpp"
#include <vector>

namespace joint_writer {
using namespace prose;
constexpr Id reach = 8;
constexpr Id limit = 2048;
using Window = std::array<Id, reach>; // index 0 is one position before the cut
using Long = uint64_t;

inline Window visible(Span prefix) {
  Window a;
  for (Id j = 0; j < reach; ++j)
    a[j] = j < prefix.size() ? prefix[prefix.size() - 1 - j] : missing;
  return a;
}

struct Origin {
  Id x, d;
};

// Preserve one open position between a continuous ending and the origin.
// Never choose a word unseen in training or use its unknown ID to order ties.
inline Origin choose(Window q, Span offsets, Id width) {
  Origin out{};
  Id best = limit + 1;
  for (Id d = width + 2; d <= reach; ++d) {
    auto x = q[d - 1];
    if (x >= offsets.size() - 1)
      continue;
    Id n = offsets[x + 1] - offsets[x];
    if (n > 0 && n < best) {
      best = n;
      out = {x, d};
    }
  }
  return out;
}

// Cache the immediate interval around each training use of X. Positions
// beyond either paragraph boundary have value 0, which cannot match q[j].
struct Site {
  Id address, through;
  std::array<Id, 2 * reach> words;
  Site(Span text, Id at) : address(at), through(reach), words{} {
    words[reach - 1] = text[at];
    for (Id i = 1; i < reach && text[at - i]; ++i)
      words[reach - 1 - i] = text[at - i];
    for (Id i = 1; i <= reach; ++i) {
      words[reach - 1 + i] = text[at + i];
      if (!text[at + i]) {
        through = i;
        break;
      }
    }
  }
  Id offer(Id d) const { return words[reach - 1 + d]; }
  Id matched(const Window &q, Id d) const {
    Id mask = 0;
    for (Id j = 0; j < reach; ++j)
      mask |= Id(q[j] == words[reach - 2 + d - j]) << j;
    return mask & ~(1u << (d - 1));
  }
};

inline Window reverse_inner(Window q, Id d) {
  // Keep the last Mass and X fixed. Reflect all other visible positions.
  Window indices{};
  Id n = 0;
  for (Id i = 1; i < reach && q[i] != missing; ++i)
    if (i + 1 != d)
      indices[n++] = i;
  for (Id i = 0; i < n / 2; ++i)
    std::swap(q[indices[i]], q[indices[n - 1 - i]]);
  return q;
}

enum Method {
  anchor,     // X at -d only
  end_pair,   // X and the final visible Mass
  cells,      // number of distinct other signed positions
  counts,     // one vote for every matched cell, repetitions count
  together,   // most matched positions all from the same occurrence
  nearest,    // most positions in an uninterrupted ending
  present,    // most positions, requiring the nearest
  continuous, // nearest, then most positions
  priority,   // most positions, then longest uninterrupted ending
  reversed,   // as priority with intermediate positions reflected
  rules
};

constexpr std::array names{"anchor",   "end_pair", "cells",   "counts",
                           "together", "nearest",  "present", "continuous",
                           "priority", "reversed"};
static_assert(names.size() == rules);

// A candidate can be supported by several observations. Pick the largest
// agreement and keep its count and first occurrence in source order.
struct Support {
  Id rank = 0, votes = 0, site = 0;
  void add(Id p, Id score, Id n = 1) {
    if (score > rank)
      *this = {score, n, p};
    else if (score == rank) {
      if (!votes || site > p)
        site = p;
      votes += n;
    }
  }
};

struct Candidate {
  Id y;
  Id covered;
  std::array<Support, rules> method;
  void place(Id p, Id mask, Id other) {
    Id k = std::popcount(mask);
    Id f = std::countr_one(mask);
    method[anchor].add(p, 1);
    if (k) {
      covered |= mask;
      method[cells].add(p, 1);
      method[counts].add(p, 1, k);
      method[together].add(p, k);
      method[priority].add(p, k * reach + f);
      if (f) {
        method[end_pair].add(p, 1);
        method[nearest].add(p, f);
        method[present].add(p, k);
        method[continuous].add(p, f * reach + k);
      }
    }
    if (other)
      method[reversed].add(p, std::popcount(other) * reach +
                                  std::countr_one(other));
  }
};

// A site is the absolute address of the first proposed Mass, including
// End. Zero is reserved for silence and never addresses a training Mass.
struct Winner {
  Id site = 0;
  uint16_t votes = 0, total = 0;
  uint8_t rank = 0, tied = 0;
  uint16_t alternatives = 0;

  void enter(Support s) {
    if (!s.votes || s.rank < rank)
      return;
    if (s.rank > rank)
      *this = {};
    rank = s.rank;
    total += s.votes;
    ++alternatives;
    if (s.votes >= votes) {
      tied = s.votes == votes;
      if (!tied || s.site < site)
        site = s.site;
      votes = s.votes;
    }
  }
};

using Choices = std::array<Winner, rules>;
struct Row {
  Id request;
  Id offset;
  Choices options;
};
static_assert(sizeof(Winner) == 12 && sizeof(Row) == 8 + rules * 12);
static_assert(reach * limit < 65536 && reach * reach <= 255);

class Search {
  std::vector<Site> history;
  std::vector<Candidate> candidates;
  static constexpr Id capacity = limit * 4;
  std::array<uint16_t, capacity> slots;

  Candidate &candidate(Id y) {
    Id i = (y * 0x9e3779b1u) >> (32 - std::countr_zero(capacity));
    while (slots[i]) {
      auto &c = candidates[slots[i] - 1];
      if (c.y == y)
        return c;
      i = (i + 1) & (capacity - 1);
    }
    candidates.push_back({y, 0, {}});
    slots[i] = candidates.size();
    return candidates.back();
  }

public:
  Search() {
    candidates.reserve(limit);
    history.reserve(limit);
  }
  void align(Span text, Span positions, Id x) {
    require(positions.size() <= limit, "Too many anchor occurrences");
    history.clear();
    for (auto p : positions) {
      if (text[p] != x)
        throw std::runtime_error("Wrong training anchor");
      history.emplace_back(text, p);
    }
  }

  Choices write(Window q, Id d) {
    auto reflected = reverse_inner(q, d);
    candidates.clear();
    slots.fill(0);
    for (auto &s : history) {
      if (s.through < d)
        continue;
      candidate(s.offer(d))
          .place(s.address + d, s.matched(q, d), s.matched(reflected, d));
    }
    Choices winners{};
    for (auto &c : candidates) {
      c.method[cells].rank = std::popcount(c.covered);
      for (Id k = 0; k < rules; ++k)
        winners[k].enter(c.method[k]);
    }
    return winners;
  }
};
} // namespace joint_writer
