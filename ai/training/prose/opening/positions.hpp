#pragma once
#include "training.hpp"

namespace opening {
struct Query {
  Id number, row, cut, frame;
  Id repeat = 0;
  Byte w, b = 0, c = 0, unused = 0;
  auto strength() const {
    return std::tuple(b + c, c, repeat, width_limit - w);
  }
};
static_assert(sizeof(Query) == 24);

struct Evidence {
  Training train;
  File<Frame> frames;
  File<Site> records;
  Id tier;

  Evidence(Source s, const Path &out, Id tier)
      : train(s, out), frames(out / "frames"), records(out / "sites"),
        tier(tier) {
    require(tier <= scaled && records.size() < missing &&
                frames.size() < missing,
            "Invalid evidence");
  }
  std::span<const Site> pool(Id frame) const {
    auto f = frames[frame];
    if (f.first + f.n > records.size() || f.tier > tier)
      throw std::runtime_error("Invalid frame");
    return records.view().subspan(f.first, f.n);
  }
};
struct Study : Evidence {
  Text target;
  File<Byte> alphabet;

  Study(Source s, const Path &out, Id tier)
      : Evidence(s, out, tier), target(s.target()),
        alphabet(out / (s.split + ".letters")) {
    require(alphabet.size() >= train.letters.size() &&
                alphabet.size() < (1u << 30),
            "Invalid study");
  }
  Span prefix(Query x) const {
    if (x.cut < Id(x.w) + 5 ||
        x.cut >= target.starts[x.row + 1] - target.starts[x.row])
      throw std::runtime_error("Invalid prefix length");
    Id pos = target.starts[x.row];
    if (pos + x.cut - 3 - x.row != x.number)
      throw std::runtime_error("Inconsistent request address");
    return target.words.view().subspan(pos, x.cut);
  }
  Span middle(Query x) const { return prefix(x).subspan(x.w); }
};

inline void anchors(const Training &train, Span p, Query &x,
                    std::span<const Site> positives) {
  Support table[anchor_limit + 1][anchor_limit + 1];
  for (auto y : positives) {
    auto d = y.middle(train);
    Id n = std::min(p.size(), d.size());
    Id b = 2, c = 3;
    while (b < anchor_limit && b + 3 < n && p[b] == d[b])
      ++b;
    while (c < anchor_limit && c + 2 < n &&
           p[p.size() - 1 - c] == d[d.size() - 1 - c])
      ++c;
    for (Id i = 2; i <= b; ++i)
      for (Id j = 3; j <= c && i + j <= n; ++j)
        table[i][j].add(train, y);
  }
  // Within this width the first admissible pair in decreasing length
  // order, then decreasing right length, dominates all remaining pairs.
  for (Id n = std::min<size_t>(2 * anchor_limit, p.size()); n >= 5; --n)
    for (Id j = std::min<Id>(anchor_limit, n - 2);
         j >= 3 && n - j <= anchor_limit; --j) {
      auto &support = table[n - j][j];
      if (support.enough()) {
        x.b = n - j;
        x.c = j;
        x.repeat = support.n;
        return;
      }
    }
  throw std::runtime_error("Lost base support");
}

// Increasing physical frame order makes each pass through a shard local.
inline bool earlier(const Study &t, const Query &x, const Query &y) {
  if (x.frame != y.frame)
    return t.frames[x.frame].first < t.frames[y.frame].first;
  return x.number < y.number;
}
} // namespace opening
