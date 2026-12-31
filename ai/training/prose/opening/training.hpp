// A site belongs to a training paragraph, with an article number for support.
#pragma once
#include "../position.hpp"
#include <functional>
#include <iostream>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace opening {
using namespace prose;
using Count = std::uint64_t;
using Key = std::array<Id, 5>;
using Byte = std::uint8_t;
constexpr Id width_limit = 5, anchor_limit = 12;
constexpr Id strict = 0, scaled = 1;
constexpr Id limit[2] = {100000, 1000000};

struct Training {
  Text rows;
  File<Id> pages, counts;
  File<Byte> letters;

  Training(Source s, const Path &out)
      : rows(s.index()), pages(s.dir() / "train" / "pages"),
        counts(s.index() / "counts"), letters(out / "train.letters") {
    require(rows.rows() == pages.size() &&
                counts.size() == letters.size() + 1 &&
                counts[letters.size()] == rows.tokens() &&
                letters.size() < (1u << 30),
            "Invalid training layout");
  }

  Id frequency(Id w) const {
    return w < letters.size() ? counts[w + 1] - counts[w] : 0;
  }
};

struct Width {
  Byte w, tier;
};
struct Widths {
  std::array<Width, width_limit> list;
  Id n = 0;
  Widths(const Training &t, Span p, std::span<const Byte> alphabet) {
    if (p.empty() || !alphabet[p.front()])
      return;
    Id minimum = missing;
    for (Byte w = 1; w <= width_limit && w <= p.size(); ++w) {
      Id token = p[w - 1];
      if (!alphabet[token])
        continue;
      minimum = std::min(minimum, t.frequency(token));
      if (minimum < limit[scaled])
        list[n++] = {w, Byte(minimum >= limit[strict])};
    }
  }
};

inline Key key(Span a, Id q, Id w) {
  return {a[w], a[w + 1], a[q - 3], a[q - 2], a[q - 1]};
}
struct Site {
  Id row, cut;
  Byte w, step, tier, unused = 0;
  Span middle(const Training &t) const {
    return t.rows.row(row).subspan(w, cut - w);
  }
  Span start(const Training &t) const { return t.rows.row(row).first(w); }
  auto order() const { return std::tuple(row, cut, w); }
};
static_assert(sizeof(Site) == 12);
struct KeyHash {
  size_t operator()(const Key &k) const {
    size_t h = 29;
    for (Id v : k)
      h = (h * 1000003) ^ v;
    return h ^ (h >> 23) ^ (h >> 46);
  }
};
struct Frame {
  Key k;
  Id tier;
  Count first, n;
};
static_assert(sizeof(Frame) == 40);
struct Support {
  Id n = 0, last = missing, pages = 0, types = 0;
  Span x[3];
  void add(const Training &t, Site s) {
    ++n;
    Id page = t.pages[s.row];
    if (last != page) {
      last = page;
      ++pages;
    }
    if (types == 3)
      return;
    auto y = s.start(t);
    for (Id j = 0; j < types; ++j)
      if (std::ranges::equal(x[j], y))
        return;
    x[types++] = y;
  }
  bool enough() const { return types >= 3 && pages >= 3; }
};
using Index = std::unordered_map<Key, Id, KeyHash>;

// The last three positions form a cheap rejection test. The full five
// positions are always verified, including on hash collisions.
struct Directory {
  static constexpr Id mask = (1u << 26) - 1;
  std::vector<Byte> tails;
  Index index;
  explicit Directory(std::span<const Frame> frames) : tails(mask + 1) {
    index.reserve(frames.size());
    for (Id i = 0; i < frames.size(); ++i) {
      const auto &k = frames[i].k;
      tails[triple(k[2], k[3], k[4])] = 1;
      require(index.emplace(k, i).second, "Duplicate frame");
    }
  }
  static Id triple(Id a, Id b, Id c) {
    return (a * 0x9e3779b1u + b * 0x85ebca6bu + c * 0xc2b2ae35u) & mask;
  }

  template <class Visit>
  void matches(Span a, Id q, const Widths &valid, Visit visit) const {
    if (!tails[triple(a[q - 3], a[q - 2], a[q - 1])])
      return;
    for (Id i = 0; i < valid.n; ++i) {
      Width x = valid.list[i];
      if (q < Id(x.w) + 5)
        break;
      auto f = index.find(key(a, q, x.w));
      if (f != index.end())
        visit(f->second, x);
    }
  }
};
} // namespace opening
