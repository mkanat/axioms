// One training site gets one vote, even if several different Collections
// beginning at different words return there.
#pragma once
#include "shared.hpp"
#include <tuple>

namespace returns {
constexpr Id label = 1u << 31;
using Pairs = std::span<const Pair>;
struct Ballot {
  Pair pair;
  Reply key;
  bool ambiguous;
  bool moves() const {
    return std::ranges::any_of(key, [](Id w) { return w >= label; });
  }
};
struct Result {
  Pair pair;
  Id n, votes, flags;
  Reply chosen, literal, late;
  bool moves() const { return flags & 1; }
  bool tied() const { return flags & 2; }
};
static_assert(sizeof(Result) == 112);

inline Reply moved(Span text, const Pair &d) {
  Reply a{};
  Id pos = d.p;
  for (Id j = 0; j < horizon; ++j) {
    if (j == d.h)
      pos += d.v;
    if (j >= d.h && j < Id(d.h) + d.w)
      a[j] = label + d.x + j - d.h;
    else {
      if (++pos >= text.size())
        throw std::out_of_range("Return outside the donor");
      a[j] = text[pos];
      if (!a[j])
        break;
    }
  }
  return a;
}
inline Reply spell(Reply a, Span prompt) {
  for (auto &t : a) {
    if (t < label)
      continue;
    if (t - label >= prompt.size())
      throw std::out_of_range("Return outside the prompt");
    t = prompt[t - label];
  }
  return a;
}

enum class Filter { joined, ends, minimal };
using Rank = std::tuple<bool, Id>;
inline Rank value(const Pair &a, Filter f) {
  if (f == Filter::minimal)
    return {false, 1};
  return {f == Filter::joined && a.joined(), a.left + a.right + Id(a.start())};
}
struct Nomination {
  Ballot ballot;
  Rank rank;
};
inline auto order(const Pair &a) {
  // Earlier return first, then narrower exchange, then the nearest
  // recipient. Movement of a larger Collection must earn its extra positions.
  return std::tuple{a.h, a.v + a.w, a.w, missing - a.x, missing - a.y};
}
inline Nomination nomination(Span text, Pairs pairs, Filter f) {
  Pair best = pairs[0];
  auto rank = value(best, f);
  bool ambiguous = false;
  for (auto &a : pairs.subspan(1)) {
    auto r = value(a, f);
    if (r > rank) {
      best = a;
      rank = r;
      ambiguous = false;
    } else if (r == rank) {
      if (a.x != best.x || a.w != best.w || a.v != best.v || a.h != best.h)
        ambiguous = true;
      if (order(a) < order(best))
        best = a;
    }
  }
  Reply key = best.unchanged() ? after(text, best.p) : moved(text, best);
  return {Ballot{best, key, ambiguous}, rank};
}

enum class Voice { whole, column };
struct Tally {
  Id first, n;
  bool tied;
};
inline Tally count(const std::vector<Reply> &keys, Voice method) {
  if (keys.empty() || keys.size() > 256)
    throw std::runtime_error("Invalid number of voters");
  // Keep source order through all columns.
  std::array<Id, 256> surviving{}, support{};
  Id live = keys.size();
  for (Id k = 0; k < live; ++k)
    surviving[k] = k;
  bool tied = false;
  for (Id col = 0; col < horizon; ++col) {
    auto agrees = [&](Id i, Id j) {
      return method == Voice::whole ? keys[i] == keys[j]
                                    : keys[i][col] == keys[j][col];
    };
    Id best = 0;
    bool tie = false;
    for (Id k = 0; k < live; ++k) {
      Id i = surviving[k];
      support[i] = 1;
      for (Id j = 0; j < k; ++j) {
        Id prev = surviving[j];
        if (agrees(i, prev)) {
          support[i] = 0;
          ++support[prev];
          break;
        }
      }
    }
    for (Id k = 1; k < live; ++k) {
      Id a = support[surviving[k]], b = support[surviving[best]];
      if (a > b) {
        best = k;
        tie = false;
      } else if (a == b)
        tie = true;
    }
    tied |= tie;
    Id leader = surviving[best], retained = support[leader];
    if (method == Voice::whole || col + 1 == horizon || retained == 1 ||
        !keys[leader][col])
      return {leader, retained, tied};
    Id out = 0;
    for (Id k = 0; k < live; ++k)
      if (agrees(leader, surviving[k]))
        surviving[out++] = surviving[k];
    live = out;
  }
  throw std::logic_error("Exhausted positions");
}

struct Choice {
  std::vector<Ballot> sites;
  std::vector<Reply> raw, keys;
  Rank highest{};
  void clear() {
    sites.clear();
    raw.clear();
    keys.clear();
    highest = {};
  }
  void add(Span text, const Ballot &b) {
    sites.push_back(b);
    raw.push_back(after(text, b.pair.p));
    keys.push_back(b.key);
  }
  void consider(Span text, const Nomination &n) {
    if (highest > n.rank)
      return;
    if (highest < n.rank) {
      clear();
      highest = n.rank;
    }
    add(text, n.ballot);
  }
  Result choose(Span prompt, Voice method) const {
    Tally win = count(keys, method);
    auto first = count(raw, method).first;
    auto &b = sites[win.first];
    Id flags = b.moves() + 2 * win.tied + 4 * b.ambiguous;
    return {b.pair,
            Id(sites.size()),
            win.n,
            flags,
            spell(b.key, prompt),
            raw[first],
            spell(keys[first], prompt)};
  }
};
} // namespace returns
