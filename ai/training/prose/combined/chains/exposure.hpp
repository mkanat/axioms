// Recover all exact reference exposure lengths with one sliding right edge for
// T and an article-local index of the first pair for E and P. All for scoring.
#pragma once
#include "chain.hpp"
#include "words.hpp"
#include <unordered_map>
namespace chains {
using PairKey = uint64_t;
constexpr auto pools =
    std::array{"absent", "T", "E", "TE", "P", "TP", "EP", "TEP"};
constexpr std::array kinds{"letters", "punctuation", "digits", "other"};

struct Coverage {
  Id t = 0, e = 0, p = 0;
  Id at(Id h) const { return (t >= h) + 2 * (e >= h) + 4 * (p >= h); }
  Id length() const { return std::max({t, e, p}); }
};

struct Seen {
  Span text;
  struct Edges {
    Id begin, end;
  };
  std::unordered_map<Id, Edges> singles;
  std::unordered_map<PairKey, std::vector<Id>> pairs;
  Id first = 0, cut = 0, last = 0, until = 0;
  explicit Seen(Span words) : text(words) {}
  void paragraph(Id start, Id length, bool new_article) {
    first = start;
    last = start + length;
    if (new_article) {
      singles.clear();
      pairs.clear();
    }
    until = 0;
  }
  PairKey key(Id p) const { return (PairKey(text[p]) << 32) + text[p + 1]; }
  void add(Id p) {
    auto w = text[p];
    if (!w)
      throw std::runtime_error("End inside article position");
    auto &known = singles[w];
    if (!known.begin)
      known.begin = p;
    known.end = p;
    if (p > first)
      pairs[key(p - 1)].push_back(p - 1);
    cut = p;
  }
  Coverage query(Id i, const std::span<const Literal> literal) {
    add(first + i);
    Coverage c;
    // Each request strictly advances. Removing the first position of any
    // available Collection leaves another available Collection.
    until = std::max(until, i);
    while (until + 1 < literal.size() &&
           literal[until + 1].width >= until + 1 - i)
      ++until;
    c.t = until - i;
    Id n = last - 1 - cut;
    if (!n)
      return c;
    auto w = singles.find(text[cut + 1]);
    if (w == singles.end())
      return c;
    c.e = w->second.begin < first;
    c.p = w->second.end >= first;
    if (n == 1)
      return c;
    auto positions = pairs.find(key(cut + 1));
    if (positions == pairs.end())
      return c;
    for (Id q : positions->second) {
      auto &count = q < first ? c.e : c.p;
      Id limit = std::min(n, cut + 1 - q);
      if (limit <= count)
        continue;
      Id k = 2;
      while (k < limit && text[q + k] == text[cut + 1 + k])
        ++k;
      count = std::max(count, k);
    }
    return c;
  }

  // Width J at the current cut. The earlier aligned site still needs six
  // following visible positions if it belongs to the open paragraph.
  Id aligned() const {
    Id first_site = singles.at(text[cut]).begin;
    if (first_site >= first && first_site + horizon > cut)
      return 0;
    if (cut == first)
      return 1;
    auto &list = pairs.at(key(cut - 1));
    Id best = 1;
    for (Id q : list) {
      Id p = q + 1;
      if (p >= first && p + horizon > cut)
        break;
      if (p < best || text[p - best] != text[cut - best])
        continue;
      Id width = 2;
      // A paragraph boundary is zero and cannot match a real Mass.
      while (width <= cut - first && width <= p &&
             text[p - width] == text[cut - width])
        ++width;
      best = std::max(best, width);
      if (best > cut - first)
        break;
    }
    return best;
  }

  // Use this same original cut for every internal piece, including a piece
  // that starts after a decision that the writer would have got right.
  bool piece(Id p, Id length) const {
    auto list = pairs.find(key(p));
    if (list == pairs.end())
      return false;
    for (Id q : list->second) {
      if (q + length > cut + 1)
        break;
      if (std::equal(text.begin() + p, text.begin() + p + length,
                     text.begin() + q))
        return true;
    }
    return false;
  }
};

constexpr Id farthest = 120;
struct Gaps {
  Id pair = farthest + 1, six = farthest + 1, block = farthest + 1;
  bool boundary = false;
  // Earliest endpoints where the writing has already required a new slice.
  Gaps(const Seen &seen, std::span<const Literal> literal, Id length) {
    if (length < 12)
      return;
    for (Id h = 1; h <= std::min(length, farthest); ++h) {
      Id p = seen.cut + h;
      if (pair > farthest && literal[h].width < 2 && !seen.piece(p - 1, 2)) {
        if (h == 1)
          boundary = true;
        else
          pair = h;
      }
      if (h >= 6 && (six > farthest || (!(h % 6) && block > farthest)) &&
          literal[h].width < 6 && !seen.piece(p - 5, 6)) {
        six = std::min(six, h);
        if (!(h % 6))
          block = std::min(block, h);
      }
    }
  }
};

struct Observation {
  Id page, row, cut, number, remaining;
  bool clear, initial, echo, unseen;
  Id kind;
  Coverage source;
  const Gaps &gaps;
  const ChangesAhead &spelling;
  Span letters;
};
} // namespace chains
