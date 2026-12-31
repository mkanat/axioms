// A repeated Y might follow a Collection even when no earlier Y is available.
#pragma once
#include "../../literal/tables.hpp"
#include "../find.hpp"
#include "../vote.hpp"
#include <cstring>
#include <map>

namespace fixed {
using namespace returns;
enum Field {
  A,
  Y,
  F,
  P,
  X,
  y_right,
  f_right,
  x_right,
  four,
  four_y,
  four_f,
  later_y,
  later_f,
  x_earlier,
  without_x,
  with_x,
  fields
};
using Counts = std::array<Id, fields>;
using Hits = std::array<bool, fields>;
struct Record {
  Id number;
  Counts support;
  Id freq_y, freq_x;
};
static_assert(sizeof(Record) == 4 * (3 + fields));
struct Positions {
  const literal::Training &train;
  const Earlier &links;
  const Spellings &names;
  std::map<std::vector<Id>, Id> frequencies;

  // Each three-position range is ordered by physical text offset.
  Span triple(Span seq) const {
    auto at = train.occurrences(seq[2]);
    for (Id d = 1; d <= 2; ++d)
      at = Span(std::ranges::equal_range(
          at, seq[2 - d], {}, [&](Id p) { return train.text[p - d]; }));
    return at;
  }

  bool found(Id p, Span words) const {
    return p + words.size() < train.text.size() &&
           !std::memcmp(&train.text[p], words.data(), words.size_bytes());
  }

  Id frequency(Span words) {
    if (words.size() == 1)
      return train.occurrences(words[0]).size();
    if (std::ranges::any_of(words,
                            [&](Id i) { return i + 1 >= train.counts.size(); }))
      return 0;
    std::vector<Id> key(words.begin(), words.end());
    auto [at, fresh] = frequencies.try_emplace(key, 0);
    if (!fresh)
      return at->second;
    if (words.size() == 2) {
      auto second = train.occurrences(words[1]);
      at->second = std::ranges::equal_range(second, words[0], {}, [&](Id p) {
                     return train.text[p - 1];
                   }).size();
    } else {
      Span sites = triple(words);
      Id offset = 2;
      for (Id j = 3; j < words.size(); ++j) {
        auto group = triple(words.subspan(j - 2, 3));
        if (group.size() < sites.size()) {
          offset = j;
          sites = group;
        }
      }
      for (Id p : sites)
        if (p >= offset && found(p - offset, words))
          ++at->second;
    }
    return at->second;
  }
  Id seed(Span item) const {
    auto it =
        std::ranges::find_if(item, [&](Id w) { return names.special(w); });
    if (it == item.end())
      throw std::runtime_error("Missing distinctive word");
    return it - item.begin();
  }

  bool before(Span word, Id k, Id p) const {
    for (Id s = links.before(p + k); s; s = links.before(s))
      if (s >= k && s - k + word.size() <= p && found(s - k, word))
        return true;
    return false;
  }

  Record check(Span prefix, const Pair &pair) {
    Id q = pair.p + pair.h + 1;
    auto text = train.text;
    auto x = prefix.subspan(pair.x, pair.w);
    auto y = text.subspan(pair.y, pair.v);
    require(q >= 4 && text[q - 3] && found(q, y), "Invalid return");
    auto xs = seed(x), ys = seed(y);
    auto donor = train.pages.at(q);
    auto left = triple(text.subspan(q - 3, 3));
    Counts count{};
    Hits page{};
    auto add = [&] {
      for (Id j = 0; j < fields; ++j)
        count[j] += page[j];
      page.fill(false);
    };
    Id previous = missing;
    for (Id p : left) {
      Id article = train.pages.at(p);
      if (article == donor)
        continue;
      if (article != previous) {
        add();
        require(previous == missing || previous < article, "Unsorted pages");
        previous = article;
      }
      // Retain an outcome if any site on this page demonstrated it.
      Id u = p + 1;
      page[A] = true;
      bool fourth = text[u - 4] == text[q - 4]; // also permits Start at -4
      page[four] |= fourth;
      if (found(u, y)) {
        bool stand = !before(y, ys, u);
        bool match = text[u + y.size()] == text[q + y.size()];
        page[Y] = true;
        page[P] |= !stand;
        page[F] |= stand;
        page[y_right] |= match;
        page[f_right] |= match && stand;
        page[four_y] |= fourth;
        page[four_f] |= fourth && stand;
        // Compare a more specific hypothesis. Does Y still occur
        // exactly here if X was already present earlier in this row?
        if (x[xs] < train.counts.size() - 1) {
          // With no occurrence of x at u, the earlier-link index at
          // u+xs would follow the wrong word. Search the row directly.
          bool prior = false;
          for (Id t = u; t > 0 && text[t - 1]; --t)
            if (text[t - 1] == x[xs] && t > xs && t - 1 - xs + x.size() <= u &&
                found(t - 1 - xs, x)) {
              prior = true;
              break;
            }
          page[with_x] |= prior;
          page[without_x] |= !prior;
        } else
          page[without_x] = true;
      }
      if (found(u, x)) {
        page[X] = true;
        page[x_earlier] |= before(x, xs, u);
        page[x_right] |= text[u + x.size()] == text[q + y.size()];
      }
      if (text[u] && found(u + 1, y)) {
        page[later_y] = true;
        page[later_f] |= !before(y, ys, u + 1);
      }
    }
    add();
    return {pair.number, count, frequency(y), frequency(x)};
  }
};
} // namespace fixed
