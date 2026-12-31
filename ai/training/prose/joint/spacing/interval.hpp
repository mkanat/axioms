// A proof records actual sites ending each named interval. Two sites in
// one list are on different articles. Neither is on the donor article.
#pragma once
#include "search.hpp"

namespace spacing {
struct Proof {
  Id first = 0, second = 0;
};
enum Interval : Id { ab, axb, ax, xb, ba, bxa, intervals };
enum Flag : Id {
  short_form = 1,
  long_form = 2,
  together = 4,
  separate = 8,
  reversed = 16,
  repeated = 32,
  ambiguous = 64
};
struct Answer {
  Id p, q, a, b, x;
  Kind way;
  Id flags;
  std::array<Proof, intervals> evidence{};
};
struct Transfer {
  Id number, original, common, fixed, first, whole;
  std::array<Answer, 2> offer{};
  Id prior() const { return std::max(original, common); }
};
static_assert(sizeof(Transfer) == 44 * sizeof(Id));

template <class Page> Proof evidence(Span posts, Id home, const Page &page) {
  Proof v;
  Id first = missing;
  for (Id p : posts) {
    auto from = page(p);
    if (from == home || from == first)
      continue;
    if (v.first) {
      v.second = p;
      break;
    }
    v.first = p;
    first = from;
  }
  return v;
}

template <class Page> bool distinct(Proof a, Proof b, const Page &page) {
  return a.first && b.first &&
         (a.second || b.second || page(a.first) != page(b.first));
}

template <class Page>
Answer inspect(Span prompt, Span words, gap::Site s, Kind way,
               const gap::Access &index, const Page &page) {
  Id p = s.p, q = s.d - 1, u = prompt.size() - q;
  bool extra = way == prompt_longer;
  require((extra || way == source_longer) && q && u > Id(extra) &&
              words[p - q] != prompt[u - 1],
          "Wrong position for the change");
  Id a = prompt[u - 1 - Id(extra)], b = prompt[u];
  Id x = extra ? prompt[u - 1] : words[p - q];
  require(a && b && x && a != x && words[p + 1 - q] == b &&
              words[p - q - Id(!extra)] == a,
          "Different surrounding interval");
  Answer out{p, q, a, b, x, way, 0};
  auto &v = out.evidence;
  auto home = page(p);
  auto check = [&](auto part) {
    return evidence(index.ending(part)[part.size()], home, page);
  };
  v[ab] = check(std::array{a, b});
  v[axb] = check(std::array{a, x, b});
  v[ax] = check(std::array{a, x});
  v[xb] = check(std::array{x, b});
  v[ba] = check(std::array{b, a});
  v[bxa] = check(std::array{b, x, a});
  auto set = [&](Flag flag, bool ok) {
    if (ok)
      out.flags |= flag;
  };
  set(short_form, v[ab].first);
  set(long_form, v[axb].first);
  set(together, distinct(v[ab], v[axb], page));
  set(separate, distinct(v[ax], v[xb], page));
  set(reversed, distinct(v[ba], v[bxa], page));
  set(repeated, v[ab].second && v[axb].second);
  set(ambiguous, q >= 2 && b == x);
  return out;
}
} // namespace spacing
