// Index visible two-sided positions and count the strongest local observations.
#pragma once
#include "slot.hpp"
#include <tuple>
namespace history::placements {
Wide key(Id a, Id b) { return (Wide(a) << 32) | b; }

struct Gaps {
  Marks letters;
  std::unordered_map<Wide, std::vector<Id>> table;
  std::unordered_map<Id, Id> seen;
  explicit Gaps(Marks flags) : letters(flags) {}
  void clear() {
    table.clear();
    seen.clear();
  }
  void add(View text, Id first, Id stop, Id) {
    for (Id p = first; p < stop; ++p) {
      if (letters[text[p]])
        ++seen[text[p]];
      // Release a position only when both neighbors are visible.
      if (text[p - 2] && text[p] && letters[text[p - 1]]) {
        for (Wide pair :
             {key(text[p - 2], text[p]), key(text[p - 2], 0), key(0, text[p])})
          table[pair].push_back(p - 1);
      }
    }
  }
  Id count(Id w) const {
    auto it = seen.find(w);
    return it == seen.end() ? 0 : it->second;
  }
};

struct Group {
  const Gaps &first;
  const Gaps *second = nullptr;
  View words;
  Id count(Id w) const {
    return first.count(w) + (second ? second->count(w) : 0);
  }
  template <class F> void matching(Wide pair, F visit) const {
    for (const Gaps *g : {&first, second}) {
      if (!g)
        break;
      auto found = g->table.find(pair);
      if (found != g->table.end())
        for (Id p : found->second)
          visit(p);
    }
  }
};

struct Choice {
  using Rank = std::tuple<Id, Id, Id, Id>;
  Rank rank{};
  std::vector<std::pair<Id, Id>> voters;
  Id position = 0, left = 0, right = 0;
  void reset() {
    rank = {};
    voters.clear();
  }
  void consider(Group group, View proposal, Id i, bool l, bool r) {
    Id k = i - (proposal.size() - horizon);
    Wide pair = key(l ? proposal[i - 1] : 0, r ? proposal[i + 1] : 0);
    group.matching(pair, [&](Id p) {
      Id a = 0, b = 0;
      if (l)
        while (a < i && group.words[p - a - 1] == proposal[i - a - 1])
          ++a;
      if (r)
        while (i + b + 1 < proposal.size() && proposal[i + b + 1] &&
               p + b + 1 < group.words.size() &&
               group.words[p + b + 1] == proposal[i + b + 1])
          ++b;
      Rank candidate{a + b, std::min(a, b), a, horizon - k};
      if (candidate < rank)
        return;
      if (rank < candidate) {
        rank = candidate;
        position = k;
        left = a;
        right = b;
        voters.clear();
      }
      voters.emplace_back(group.words[p], p);
    });
  }
  std::pair<Id, Id> winner() {
    require(!voters.empty(), "Empty slot ballot");
    std::sort(voters.begin(), voters.end());
    Id votes = 0, origin = 0;
    for (Id i = 0, j; i < voters.size(); i = j) {
      for (j = i + 1; j < voters.size() && voters[j].first == voters[i].first;
           ++j) {
      }
      if (j - i > votes || (j - i == votes && voters[i].second < origin)) {
        votes = j - i;
        origin = voters[i].second;
      }
    }
    return {origin, votes};
  }
};
} // namespace history::placements
