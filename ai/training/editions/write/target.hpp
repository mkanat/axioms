#pragma once
#include "write.hpp"

constexpr int WINDOW = 12;
using Left = std::array<Id, WINDOW>;

inline Left previous(Line b, int j) {
  Left k;
  for (int u = 0; u < WINDOW; ++u) {
    int at = j - 1 - u;
    k[u] = at >= 0 ? b[at] : at == -1 ? START : -1;
  }
  return k;
}

struct Literal {
  int row, cut, number;
  Left key;
  Id after;
};

struct Target {
  const Corpus &rows;
  std::vector<Literal> all;
  std::vector<int> suffix, middle;
  explicit Target(const Corpus &train) : rows(train) {
    for (int r = 0; r < int(rows.size()); ++r) {
      auto &b = rows[r].b;
      for (int j = 0; j < int(b.size()); ++j) {
        int id = int(all.size());
        all.push_back(
            {r, j, id, previous(b, j), j + 1 < int(b.size()) ? b[j + 1] : -1});
        suffix.push_back(id);
        if (j + 1 < int(b.size()))
          middle.push_back(id);
      }
    }
    std::ranges::sort(suffix, {}, [&](int i) { return all[i].key; });
    std::ranges::sort(middle, {}, [&](int i) {
      return std::tuple(all[i].after, all[i].key);
    });
  }

  mutable std::map<std::tuple<int, size_t, int>, Vote> common;
  Vote offer(Line b, Id following, int width) const {
    auto key = previous(b, int(b.size()));
    std::span<const int> range = following < 0 ? suffix : middle;
    if (following >= 0) {
      auto has = std::ranges::equal_range(range, following, {},
                                          [&](int i) { return all[i].after; });
      range = has;
    }
    int depth = 0;
    for (; depth < WINDOW; ++depth) {
      auto found = std::ranges::equal_range(
          range, key[depth], {}, [&](int i) { return all[i].key[depth]; });
      if (found.size() < 2)
        break;
      range = found;
    }
    if (!depth)
      return {};
    auto memo =
        std::tuple(following < 0 ? width : 0, range.size(), range.front());
    if (range.size() >= 48) {
      auto p = common.find(memo);
      if (p != common.end())
        return p->second;
    }
    Tallies votes;
    for (int i : range) {
      auto s = all[i];
      auto z = Line(rows[s.row].b).subspan(s.cut);
      votes.enter(i, {1, copy_part(z.first(room(z, width)))});
    }
    auto v = votes.best(depth, Choice::Frequent);
    if (range.size() >= 48)
      common.emplace(memo, v);
    return v;
  }

  Text literal(Line prefix, int cap, int width = WIDE) const {
    Text result;
    Text b = copy_part(prefix);
    while (int(result.size()) < cap) {
      auto v = offer(b, -1, std::min(cap - int(result.size()), width));
      if (!v.valid())
        break;
      auto &tokens = v.proposal.words;
      result.insert(result.end(), tokens.begin(), tokens.end());
      if (tokens.back() == END)
        break;
      b.insert(b.end(), tokens.begin(), tokens.end());
    }
    return result;
  }

  Text pivot(Line a, Line prefix, int x, int cap) const {
    Text b = copy_part(prefix), result;
    while (x + 1 < int(a.size()) && int(result.size()) < cap) {
      auto v = offer(b, a[x + 1], 1);
      Id next = a[x];
      if (v.valid() && v.n >= 2 && !v.tied)
        next = v.proposal.words.front();
      b.push_back(next);
      result.push_back(next);
      ++x;
    }
    if (int(result.size()) < cap)
      result.push_back(END);
    return result;
  }
};
