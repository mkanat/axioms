// Enumerate all placements using only visible text and training positions.
#pragma once
#include "shared.hpp"

namespace returns {
struct Earlier {
  File<Wide> bits;
  File<Id> offset, previous;
  explicit Earlier(Source source)
      : bits(output(source) / "bits"), offset(output(source) / "offset"),
        previous(output(source) / "earlier") {
    require(offset.size() == bits.size() + 1 &&
                offset[bits.size()] == previous.size(),
            "Incorrect return index");
  }
  Wide seeds(Id p) const {
    // Up to ten positions, possibly spanning a block boundary.
    Id start = p + 1, b = start / 64, shift = start % 64;
    Wide selected = bits[b] >> shift;
    if (shift > 64 - look && b + 1 < bits.size())
      selected |= bits[b + 1] << (64 - shift);
    return selected & ((Wide(1) << look) - 1);
  }
  Id before(Id q) const {
    Id b = q / 64;
    Wide mask = Wide(1) << (q % 64);
    if (!(bits[b] & mask))
      return 0;
    return previous[offset[b] + std::popcount(bits[b] & (mask - 1))];
  }
};

// Each new right-hand Mass provides the remaining edge of up to five
// Collections on its left. Retrieve them using the actual pair of edges.
class Openings {
  struct Item {
    Id x, w, next;
  };
  static constexpr Id size = 512;
  static Id bucket(Id a, Id b) { return ((a * 10007u) ^ (b * 311u)) % (size); }
  std::array<Id, size> first;
  std::vector<Item> entries;

public:
  void clear() {
    entries.clear();
    first.fill(missing);
  }
  void add(Span prefix, const Spellings &words) {
    Id end = prefix.size() - 1;
    if (!end || !words.letter(prefix[end - 1]))
      return;
    bool seen = false;
    for (Id w = 1; w <= limit && w <= end; ++w) {
      Id x = end - w;
      seen |= words.special(prefix[x]);
      if (seen && words.letter(prefix[x])) {
        auto &k = first[bucket(x ? prefix[x - 1] : 0, prefix[end])];
        entries.push_back({x, w, k});
        k = entries.size() - 1;
      }
    }
  }
  bool empty() const { return entries.empty(); }
  template <class Each>
  void at(Span prompt, Id cut, Id a, Id b, const Each &each) const {
    for (Id m = first[bucket(a, b)]; m != missing; m = entries[m].next) {
      Id i = entries[m].x, w = entries[m].w;
      if (i + w <= cut && (i ? prompt[i - 1] : 0) == a && prompt[i + w] == b)
        each(i, w);
    }
  }
};

struct Find {
  Span text;
  const Spellings &words;
  const Earlier &index;

  // A candidate repeated Collection Y must contain a distinctive Mass.
  // Search from its FIRST such position, both forwards and backwards.
  template <class Each> void recurrent(Id p, Id start, const Each &each) const {
    for (Wide mask = index.seeds(p); mask; mask &= mask - 1) {
      Id seed = p + 1 + std::countr_zero(mask);
      for (Id prior = index.before(seed); prior; prior = index.before(prior)) {
        // A seed after End can only have links inside the following row.
        if (prior >= start)
          continue;
        for (Id d = 0; d < limit && d < seed - p; ++d) {
          Id j = prior - d, k = seed - d;
          // Extend towards the first position, stopping at a boundary,
          // a distinct earlier seed, or a mismatch.
          if (d && (!text[j] || text[j] != text[k] || words.special(text[j])))
            break;
          if (k > p + horizon || !words.letter(text[j]))
            continue;
          for (Id v = d + 1; v <= limit && j + v <= start; ++v) {
            if (!text[j + v - 1] || text[j + v - 1] != text[k + v - 1])
              break;
            if (words.letter(text[j + v - 1]))
              each(j, v, k - p - 1);
          }
        }
      }
    }
  }

  template <class Each>
  void pairs(const Prompt &q, const Openings &open, Id c, Id p,
             const Each &each) const {
    Id end = q.cut - c, start = p + 1 - c;
    auto a = q.prefix;
    recurrent(p, start, [&](Id y, Id v, Id h) {
      open.at(a, end, text[y - 1], text[y + v], [&](Id x, Id w) {
        // If one first use touches C, require both to touch. Thus no
        // position in C is counted a second time in a matching gap.
        if ((x + w == end) != (y + v == start))
          return;
        Id left = 0, right = 0;
        while (left < x && text[y - left - 1] == a[x - left - 1])
          ++left;
        bool begin = x == left && text[y - left - 1] == 0;
        while (x + w + right < end && y + v + right < start &&
               a[x + w + right] == text[y + v + right])
          ++right;
        bool joined = x + w + right == end && y + v + right == start;
        bool same =
            w == v && std::ranges::equal(a.subspan(x, w), text.subspan(y, v));
        auto flags = uint8_t(begin + 2 * joined + 4 * same);
        each(Pair{q.number, p, x, y, left, right, uint8_t(w), uint8_t(v),
                  uint8_t(h), flags});
      });
    });
  }
};
} // namespace returns
