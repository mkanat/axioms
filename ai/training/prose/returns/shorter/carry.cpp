// Restore the longer origin after finding a position at a shorter one.
// Hold the complete X and its proposed displacement fixed.
#include "carry.hpp"
#include "../find.hpp"
#include <iostream>

namespace {
using namespace shorter;
struct Select {
  Text train;
  Span text;
  Open input;
  Spellings names;
  Earlier links;
  Find finder;
  File<Reopened> proposals;
  Select(Source s, Path path)
      : train(s.index()), text(train.words.view()), input(s), names(s),
        links(s), finder{text, names, links}, proposals(path) {}

  AtOne transfers(const Prompt &q, Span full, const Proposal &a) {
    auto &d = a.d;
    auto &origin = input.one[d.number];
    Id end = q.cut - origin.width;
    if (!a.placement.varied() || d.x + d.w > end)
      return {};
    auto x = q.prefix.subspan(d.x, d.w);
    Id left = d.x ? q.prefix[d.x - 1] : 0, right = q.prefix[d.x + d.w];
    AtOne result;
    for (Id p : full) {
      Id start = p + 1 - origin.width;
      finder.recurrent(p, start, [&](Id y, Id v, Id h) {
        if (h != d.h || text[y - 1] != left || text[y + v] != right ||
            (y + v == start) != (d.x + d.w == end) ||
            std::ranges::equal(x, text.subspan(y, v)))
          return;
        Id l = 0, r = 0;
        while (l < d.x && text[y - l - 1] == q.prefix[d.x - l - 1])
          ++l;
        while (d.x + d.w + r < end && y + v + r < start &&
               q.prefix[d.x + d.w + r] == text[y + v + r])
          ++r;
        bool begin = (d.x == l && text[y - l - 1] == 0);
        bool joined = (d.x + d.w + r == end && y + v + r == start);
        Pair z{d.number, p,   d.x,        y,   l,
               r,        d.w, uint8_t(v), d.h, uint8_t(begin + 2 * joined)};
        auto &best = p == origin.whole ? result.earlier : result.other;
        if (!best.p || value(z, Filter::joined) > value(best, Filter::joined) ||
            (value(z, Filter::joined) == value(best, Filter::joined) &&
             std::tuple(z.p, order(z)) < std::tuple(best.p, order(best))))
          best = z;
      });
    }

    // Weaker control. Search only for a unique distinctive Collection
    // after the same D, with the observed following Mass as its right edge.
    Id p = origin.whole;
    if (!std::ranges::equal(
            text.subspan(d.p + 1, d.h),
            text.subspan(p + 1, std::min<size_t>(d.h, text.size() - p - 1))))
      return result;
    Id r = p + 1 + d.h;
    if (!names.letter(text[r]))
      return result;
    Id edge = text[d.p + 1 + d.h + d.v];
    bool rare = false;
    for (Id v = 1; v <= limit && text[r + v - 1]; ++v) {
      rare |= names.special(text[r + v - 1]);
      if (rare && names.letter(text[r + v - 1]) && text[r + v] == edge &&
          !std::ranges::equal(text.subspan(r, v), x)) {
        ++result.widths;
        result.width = v;
      }
    }
    return result;
  }

  void run(Path path) {
    Binary out(path);
    Id n = 0, literal = 0, other = 0, shape = 0;
    for (auto &r : proposals.view()) {
      if (!r.by_place.placement.varied() && !r.by_reply.placement.varied())
        continue;
      auto q = input.prompt(r.by_place.d.number);
      auto list = input.full(q.number);
      AtOne a = transfers(q, list, r.by_place);
      AtOne b =
          same(r.by_place, r.by_reply) ? a : transfers(q, list, r.by_reply);
      out.add(Carried{q.number, a, b});
      ++n;
      literal += a.earlier.p || b.earlier.p;
      other += a.other.p || b.other.p;
      shape += a.widths == 1 || b.widths == 1;
    }
    out.close();
    std::cout << n << " openings, " << literal << " witnessed at One, " << other
              << " on other sites, " << shape << " aligned intervals\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, proposals and output");
  Select({argv[1], argv[2]}, argv[3]).run(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
