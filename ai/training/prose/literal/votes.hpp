// Count two different literal alignments on exactly the same occurrences.
#pragma once
#include "tables.hpp"

namespace literal {
struct Mode {
  Id n = 0, first = UINT32_MAX;
  bool tied = false;
  void enter(Id count, Id earliest) {
    if (count > n)
      *this = {count, earliest, false};
    else if (count == n) {
      tied = true;
      first = std::min(first, earliest);
    }
  }
};

struct Branch {
  Id token, n = 0, first = UINT32_MAX, end = 0;
};

struct Voter {
  const Training &train;
  std::vector<Id> where;
  std::array<std::vector<Id>, 2> pool;
  std::vector<Wide> seen;
  std::vector<Id> dirty;
  Mode whole;
  Reply answer;
  explicit Voter(const Training &t)
      : train(t), where(t.counts.size()),
        seen((t.pages.begin.size() + 63) / 64) {}

  Id page_count(View posts, Id width) {
    Id n = 0;
    if (width >= 3) {
      Id last = UINT32_MAX;
      for (Id p : posts) {
        Id page = train.pages.at(p);
        n += page != last;
        last = page;
      }
    } else {
      for (Id p : posts) {
        Id page = train.pages.at(p), j = page / 64;
        Wide bit = Wide{1} << (page % 64);
        Wide &bits = seen[j];
        if (!bits)
          dirty.push_back(j);
        n += !(bits & bit);
        bits |= bit;
      }
      for (Id j : dirty)
        seen[j] = 0;
      dirty.clear();
    }
    return n;
  }

  void keep(Id depth, Mode next) {
    if (!depth)
      answer.first_votes = next.n;
    answer.column = next.first;
    if (next.tied)
      answer.flags |= depth ? 2 : 6;
  }

  // A small ballot can be counted simply by sorting the exact answers.
  struct Offer {
    std::array<Id, horizon> words;
    Id origin;
  };
  static constexpr Id small_limit = 128;
  std::array<Offer, small_limit> row;
  void small(View posts, Id depth, bool selected) {
    Id n = 0;
    for (Id p : posts) {
      auto &a = row[n++];
      a.origin = p;
      a.words.fill(0);
      for (Id j = depth; j < horizon; ++j)
        if (!(a.words[j] = train.text[p + 1 + j]))
          break;
    }
    std::sort(row.begin(), row.begin() + n,
              [](auto &a, auto &b) { return a.words < b.words; });
    for (Id i = 0, j; i < n; i = j) {
      Id first = row[i].origin;
      for (j = i + 1; j < n && row[j].words == row[i].words; ++j)
        first = std::min(first, row[j].origin);
      whole.enter(j - i, first);
    }
    if (!selected)
      return;
    Id lo = 0, hi = n;
    for (Id d = depth; d < horizon; ++d) {
      Mode winner;
      Id a = 0, b = 0;
      for (Id i = lo, j; i < hi; i = j) {
        Id first = row[i].origin;
        for (j = i + 1; j < hi && row[j].words[d] == row[i].words[d]; ++j)
          first = std::min(first, row[j].origin);
        winner.enter(j - i, first);
        if (winner.first == first) {
          a = i;
          b = j;
        }
      }
      keep(d, winner);
      if (!row[a].words[d] || b - a == 1)
        break;
      lo = a;
      hi = b;
    }
  }

  // At large sites count the immediate column and group the positions by
  // its values. A branch with fewer sites than an already observed complete
  // reply cannot tie or beat it, but may still win the column ballot.
  void visit(View posts, Id depth, bool selected, Id offset) {
    if (posts.size() <= small_limit) {
      small(posts, depth, selected);
      return;
    }
    std::vector<Branch> bands;
    for (Id p : posts) {
      Id token = train.text[p + 1 + depth];
      Id &i = where[token];
      if (!i) {
        bands.push_back({token});
        i = bands.size();
      }
      auto &b = bands[i - 1];
      ++b.n;
      b.first = std::min(b.first, p);
    }
    Mode heaviest;
    for (auto &b : bands) {
      heaviest.enter(b.n, b.first);
      if (!b.token || b.n == 1 || depth + 1 == horizon)
        whole.enter(b.n, b.first);
    }
    if (selected)
      keep(depth, heaviest);
    Id total = 0, best = 0;
    for (Id j = 0; j < bands.size(); ++j) {
      auto &b = bands[j];
      bool active = selected && b.first == heaviest.first;
      if (!b.token || b.n == 1 || depth + 1 == horizon ||
          (b.n < whole.n && !active)) {
        where[b.token] = 0;
        b.n = 0;
      } else {
        b.end = offset + total;
        total += b.n;
        if (b.n > bands[best].n)
          best = j;
      }
    }
    if (!total)
      return;
    if (!depth) {
      for (auto &v : pool)
        v.resize(total);
    }
    auto &dest = pool[depth % 2];
    for (Id p : posts) {
      Id i = where[train.text[p + 1 + depth]];
      if (i)
        dest[bands[i - 1].end++] = p;
    }
    for (auto &b : bands)
      where[b.token] = 0;
    std::swap(bands[0], bands[best]);
    for (auto &b : bands) {
      if (!b.n)
        continue;
      bool active = selected && b.first == heaviest.first;
      if (b.n >= whole.n || active) {
        Id start = b.end - b.n;
        visit(View(dest).subspan(start, b.n), depth + 1, active, start);
      }
    }
  }

  Reply count(View posts, Id width) {
    if (posts.empty() || !width)
      throw std::runtime_error("Empty vote");
    if (posts.size() == 1)
      return {width, 1, 1, posts[0], 1, posts[0], 1, 0};
    answer = {width, Id(posts.size()), page_count(posts, width)};
    whole = {};
    visit(posts, 0, true, 0);
    answer.whole = whole.first;
    answer.votes = whole.n;
    answer.flags |= whole.tied;
    return answer;
  }
};
} // namespace literal
