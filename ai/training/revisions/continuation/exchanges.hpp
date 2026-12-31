// A second source of evidence. Look for different Collections occupying
// the interval between the same two pairs in two versions of one page.
#pragma once
#include "position.hpp"

namespace revision {
using Phrase = std::array<Id, 3>;
using Edges = std::array<Id, 4>;
inline Phrase phrase(Span words) {
  if (words.empty() || words.size() > 3)
    throw std::invalid_argument("Expected one to three Masses");
  Phrase a{};
  std::ranges::copy(words, a.begin());
  return a;
}
inline bool separate(Span a, Span b) {
  for (Id x : a)
    if (x && std::ranges::find(b, x) != b.end())
      return false;
  return true;
}

// a and b are the counts through the aligned origin. At an opening
// boundary, two observations of Start agree just like two words.
inline bool left_pair(Span past, Span now, Id a, Id b) {
  return a && b && past[a - 1] == now[b - 1] &&
         (a == 1 ? b == 1 : b > 1 && past[a - 2] == now[b - 2]);
}

inline Edges edges(Span past, Id a, Id d) {
  return {a > 1 ? past[a - 2] : 0, past[a - 1], past[a + d],
          a + d + 1 < past.size() ? past[a + d + 1] : 0};
}

struct Observation {
  Phrase first, second;
  Id page;
  Edges boundary;
  Id reversed;
  auto operator<=>(const Observation &) const = default;
};
static_assert(sizeof(Observation) == 48);

inline Id exchange(Span past, Span now, Id a, Id b, Id w) {
  if (!left_pair(past, now, a, b) || b + w >= now.size())
    return 0;
  Id result = 0;
  for (Id d = 1; d <= 3 && a + d < past.size(); ++d) {
    if (past[a + d] != now[b + w])
      continue;
    if (a + d + 1 == past.size()
            ? b + w + 1 != now.size()
            : b + w + 1 == now.size() || past[a + d + 1] != now[b + w + 1])
      continue;
    if (result)
      return 0;
    result = d;
  }
  return result && separate(past.subspan(a, result), now.subspan(b, w)) ? result
                                                                        : 0;
}

using Evidence = std::span<const Observation>;
inline Evidence links(Evidence all, const Phrase &x) {
  return Evidence(std::ranges::equal_range(all, x, {}, &Observation::first));
}
inline Evidence between(Evidence neighbors, const Phrase &z) {
  return Evidence(
      std::ranges::equal_range(neighbors, z, {}, &Observation::second));
}

inline Id sources(Evidence ab) {
  Id n = 0, previous = missing;
  for (const auto &edge : ab) {
    if (edge.page != previous)
      ++n;
    previous = edge.page;
  }
  return n;
}

struct Basis {
  Id direct{}, pivots{}, unrelated{}, double_support{}, forward{}, backward{},
      other{}, alternatives{}, placed{}, reversed{}, unplaced{}, paired{},
      shared{}, independent{};
  Phrase first{};
  Id a{}, b{};
  Phrase placed_first{};
  Id c{}, d{};
};
struct Four {
  std::array<Id, 4> ids{};
  Id size = 0;
  void add(Id i) {
    if (size < ids.size() && (!size || ids[size - 1] != i))
      ids[size++] = i;
  }
};

// Existence of a disjoint page on each side, and of two per side.
// Once both sides have two, four distinct pages in the union suffice.
inline bool disjoint(const Four &u, const Four &v) {
  return u.size && v.size && (u.size > 1 || v.size > 1 || u.ids[0] != v.ids[0]);
}
inline bool four(const Four &u, const Four &v) {
  if (u.size < 2 || v.size < 2)
    return false;
  Id count = u.size;
  for (Id i = 0; i < v.size; ++i)
    if (std::find(u.ids.begin(), u.ids.begin() + u.size, v.ids[i]) ==
        u.ids.begin() + u.size)
      ++count;
  return count >= 4;
}

inline bool fits(const Edges &edge, const Edges &query) {
  for (Id k = 0; k < 4; ++k)
    if (edge[k] && edge[k] == query[k])
      return true;
  return false;
}

inline Id usable(Evidence list, const Edges &query) {
  Id count = 0;
  for (const auto &w : list)
    count += fits(w.boundary, query);
  return count;
}

struct Arm {
  Four all{}, out{}, in{}, free{}, placed{}, reversed{}, unplaced{};
  std::array<Four, 4> at{};
  explicit Arm(Evidence side, const Edges &query) {
    Edges reflected{query[3], query[2], query[1], query[0]};
    for (const auto &w : side) {
      all.add(w.page);
      (w.reversed ? in : out).add(w.page);
      if (separate(w.boundary, query))
        free.add(w.page);
      else
        unplaced.add(w.page);
      if (fits(w.boundary, reflected))
        reversed.add(w.page);
      for (Id k = 0; k < 4; ++k)
        if (w.boundary[k] && w.boundary[k] == query[k]) {
          at[k].add(w.page);
          placed.add(w.page);
        }
    }
  }
};

inline Basis compare(Evidence a, Evidence b, const Phrase &y,
                     const Edges &local) {
  Basis result{};
  result.direct = sources(between(a, y));
  result.alternatives = std::min(a.size(), b.size());
  if (a.empty() || b.empty())
    return result;
  result.independent = std::min(usable(a, local), usable(b, local));
  // Traverse the shorter list and find matching intermediates exactly
  // on the other side. The original direction of each use stays known.
  bool flip = a.size() > b.size();
  auto thin = flip ? b : a, broad = flip ? a : b;
  for (size_t i = 0; i < thin.size();) {
    auto z = thin[i].second;
    size_t end = i + 1;
    while (end < thin.size() && thin[end].second == z)
      ++end;
    auto other = between(broad, z);
    if (!other.empty()) {
      auto piece = thin.subspan(i, end - i);
      auto left = flip ? other : piece, right = flip ? piece : other;
      Arm one(left, local), two(right, local);
      if (disjoint(one.all, two.all)) {
        if (!result.pivots) {
          result.first = z;
          result.a = one.all.ids[0];
          result.b = two.all.ids[0];
          if (result.a == result.b) {
            if (one.all.size > 1)
              result.a = one.all.ids[1];
            else
              result.b = two.all.ids[1];
          }
        }
        if (disjoint(one.placed, two.placed)) {
          if (!result.placed) {
            result.placed_first = z;
            result.c = one.placed.ids[0];
            result.d = two.placed.ids[0];
            if (result.c == result.d) {
              if (one.placed.size > 1)
                result.c = one.placed.ids[1];
              else
                result.d = two.placed.ids[1];
            }
          }
          ++result.placed;
          result.paired +=
              disjoint(one.at[1], two.at[2]) || disjoint(one.at[2], two.at[1]);
          for (Id k = 0; k < 4; ++k)
            if (disjoint(one.at[k], two.at[k])) {
              ++result.shared;
              break;
            }
        }
        result.reversed += disjoint(one.reversed, two.reversed);
        result.unplaced += disjoint(one.unplaced, two.unplaced);
        ++result.pivots;
        result.unrelated += disjoint(one.free, two.free);
        result.double_support += four(one.all, two.all);
        result.forward += disjoint(one.out, two.in);
        result.backward += disjoint(one.in, two.out);
        result.other += disjoint(one.in, two.in) || disjoint(one.out, two.out);
      }
    }
    i = end;
  }
  return result;
}

struct Question {
  Id number{}, gap{}, anchor{}, available{};
  std::array<Basis, 3> support{};
};

inline Question ask_about(Evidence table, Span old, Span prefix, Id a, Id gap) {
  Question result{};
  if (!gap || gap > 3 || !left_pair(old, prefix, a, prefix.size() - gap))
    return result;
  auto tail = prefix.last(gap);
  auto y = phrase(tail);
  auto adjacent = links(table, y);
  result.anchor = a;
  result.gap = gap;
  for (Id d = 1; d <= 3 && a + d < old.size(); ++d) {
    auto past = old.subspan(a, d);
    if (!separate(past, tail))
      continue;
    result.available |= 1U << (d - 1);
    auto x = phrase(past);
    result.support[d - 1] =
        compare(links(table, x), adjacent, y, edges(old, a, d));
  }
  return result;
}
} // namespace revision
