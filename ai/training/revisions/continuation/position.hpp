// Align the old first paragraph with a visible prefix of its newer version.
// Counts refer to Masses, adjacent Collections and signed positions only.
#pragma once
#include "../../prose/position.hpp"
#include <limits>
#include <tuple>
#include <vector>

namespace revision {
using prose::abstention;
using prose::Binary;
using prose::File;
using prose::horizon;
using prose::Id;
using prose::missing;
using prose::Path;
using prose::Reply;
using prose::require;
using prose::Span;
using prose::Text;
using Byte = uint8_t;
using Count = uint64_t;

struct Leads {
  Text old, current;
  explicit Leads(const Path &folder)
      : old(folder / "old"), current(folder / "current") {
    require(old.rows() == current.rows() && old.rows(),
            "Incompatible lead counts");
  }
};

// A visible prefix and the full old paragraph contain positive IDs only.
// A reply retains End as zero, repeated for padding until six positions.
inline Reply take(Span words, Id cut) {
  if (cut > words.size())
    return abstention();
  Reply out{};
  auto tail = words.subspan(cut);
  std::ranges::copy(tail.first(std::min<size_t>(horizon, tail.size())),
                    out.begin());
  return out;
}

inline Id distance(Id x, Id y) { return x < y ? y - x : x - y; }

struct Match {
  // a and b are one-based positions. Start occurs at zero in both.
  Id a, b, mass, neighbors, width, parent;
  auto key() const {
    return std::tuple(mass, neighbors, b, missing - distance(a, b),
                      missing - a);
  }
};

struct Ending {
  Id width{}, first{}, near{}, last{};
  void offer(Id w, Id i, Id cut) {
    if (w < width)
      return;
    if (w > width)
      first = near = i;
    if (distance(i, cut) < distance(near, cut))
      near = i;
    width = w;
    last = i;
  }
};

struct Candidates {
  Id previous{}, reflected{}, signed_count{}, distance_only{}, hold{},
      advance{}, mirror{};
  bool pair{};
};

class Trace {
  Span old;
  std::vector<Match> tree;
  // best[j] is the best alignment ending at or before j in the old
  // paragraph. here[j] is the one ending exactly at j and at this cut.
  std::vector<Id> best, here, lengths;
  std::vector<Match> origins{{}};
  Id visible = 0;

  Match extend(Id prev, Id j) const {
    const Match &p = tree[prev];
    bool next = p.a + 1 == j && p.b + 1 == visible;
    return {
        j,   visible, p.mass + 1, p.neighbors + next, next ? p.width + 1 : 1,
        prev};
  }
  Id better(Id p, Id q) const {
    return p == q || tree[p].key() >= tree[q].key() ? p : q;
  }

public:
  Ending literal;
  explicit Trace(Span past)
      : old(past), tree(1), best(past.size() + 1), here(best.size()),
        lengths(best.size()) {
    tree.reserve(1 + past.size() * 2);
  }
  void add(Id x) {
    if (!x)
      throw std::invalid_argument("Unexpected End in visible prefix");
    ++visible;
    literal = {};
    Id prev = 0, left = 0, run = 0;
    for (Id j = 1; j <= old.size(); ++j) {
      Id earlier = best[j], adjacent = here[j], length = lengths[j];
      here[j] = lengths[j] = 0;
      if (old[j - 1] == x) {
        // Every ordered alignment is either an extension of the
        // best earlier one or can gain a neighbor only by adjoining
        // (j-1, visible-1) directly. Count Start just for adjacency.
        Match m = extend(prev, j);
        if (left && left != prev) {
          Match joined = extend(left, j);
          if (joined.key() > m.key())
            m = joined;
        }
        here[j] = tree.size();
        tree.push_back(m);
        lengths[j] = run + 1;
        literal.offer(run + 1, j, visible);
      }
      best[j] = better(better(earlier, best[j - 1]), here[j]);
      prev = earlier;
      left = adjacent;
      run = length;
    }
    origins.push_back(anchor());
  }
  Candidates alternatives(Span prefix) const {
    // Only choose among the longest old endings. The nearest may be
    // displaced if an earlier change added or removed several words.
    Candidates out{literal.near, literal.near, literal.near, literal.near,
                   literal.near, literal.near, literal.near};
    if (!literal.width || literal.first == literal.last)
      return out;
    auto prior = origins[visible - literal.width];
    Id a = prior.a, b = prior.b;
    out.pair = prior.width >= 2 && visible - literal.width - b <= horizon;
    Id aligned = a + literal.width;
    Id mirror = 2 * visible >= aligned ? 2 * visible - aligned : 0;
    Id projected = visible + a - b;
    Id reflected = visible + b >= a ? visible + b - a : 0;
    Id most = 0, wide = 0;
    auto nearer = [&](Id p, Id q, Id target) {
      return std::tuple(distance(p, target), distance(p, visible), p) <
             std::tuple(distance(q, target), distance(q, visible), q);
    };
    for (Id j = 1; j <= old.size(); ++j) {
      if (lengths[j] != literal.width)
        continue;
      if (nearer(j, out.previous, projected))
        out.previous = j;
      if (nearer(j, out.reflected, reflected))
        out.reflected = j;
      if (out.pair) {
        if (nearer(j, out.hold, aligned))
          out.hold = j;
        if (nearer(j, out.advance, projected))
          out.advance = j;
        if (nearer(j, out.mirror, mirror))
          out.mirror = j;
      }
      Id same = 0, either = 0;
      for (Id d = literal.width; d < visible; ++d) {
        Id x = prefix[visible - 1 - d];
        bool left = d < j && old[j - 1 - d] == x;
        same += left;
        either += left || (j - 1 + d < old.size() && old[j - 1 + d] == x);
      }
      if (same > most ||
          (same == most && nearer(j, out.signed_count, visible))) {
        most = same;
        out.signed_count = j;
      }
      if (either > wide ||
          (either == wide && nearer(j, out.distance_only, visible))) {
        wide = either;
        out.distance_only = j;
      }
    }
    return out;
  }
  const Match &anchor() const { return tree[best.back()]; }
  const Match &previous(const Match &m) const { return tree[m.parent]; }
  Id cut() const { return visible; }
  Id gap() const { return visible - anchor().b; }

  // The state of the visible text alone. 0 is exact so far, 1 regained
  // an origin, 2..7 end with 1..6 unmatched Masses, 8 has a longer gap.
  Byte state() const {
    const auto &m = anchor();
    return m.a == visible && m.b == visible && m.width == visible
               ? 0
               : 1 + std::min<Id>(gap(), horizon + 1);
  }
};

constexpr Id marker = Id(1) << 31;
constexpr Id reach = 2 * horizon;

// For the donor, replace a continuous ending of its new reply by its
// positions in the old text. The replaced part must agree all the way
// to the horizon or to a joint End. The rest stays literal.
inline Reply recipe(const Reply &words, Span tail, Id age) {
  if (!words[0] && (tail.empty() || !tail.front())) {
    Reply answer{};
    for (Id j = 0; j < horizon; ++j)
      answer[j] = marker + j;
    return answer;
  }
  Id best = missing;
  for (Id j = 0; j + 1 < horizon && words[j]; ++j) {
    // Start with the earliest current position that permits a return.
    for (Id i = 0; i <= reach && i < tail.size() && tail[i]; ++i) {
      if (tail[i] != words[j])
        continue;
      Id k = j + 1;
      for (; k < horizon; ++k) {
        Id other = i + k - j < tail.size() ? tail[i + k - j] : 0;
        if (words[k] != other)
          break;
        if (!words[k]) {
          k = horizon;
          break;
        }
      }
      if (k == horizon &&
          (best == missing || distance(i, age + j) < distance(best, age + j)))
        best = i;
    }
    if (best != missing) {
      Reply out = words;
      for (Id z = j; z < horizon; ++z)
        out[z] = marker + best + z - j;
      return out;
    }
  }
  return words;
}

inline Reply spell(const Reply &rule, Span tail) {
  Reply out{};
  for (Id j = 0; j < horizon; ++j) {
    Id item = rule[j];
    if (item >= marker)
      item = item - marker < tail.size() ? tail[item - marker] : 0;
    if (!item)
      break;
    out[j] = item;
  }
  return out;
}

inline Id first_return(const Reply &key) {
  Id j = 0;
  while (j < horizon && key[j] < marker)
    ++j;
  return j;
}

inline Reply change_offset(Reply key, Id target) {
  Id j = first_return(key);
  for (Id i = j; i < horizon; ++i)
    key[i] = marker + target + i - j;
  return key;
}

// An earlier X -> Y within this prefix can affect another occurrence
// of X ahead in the older writing. No spelling dictionary is required.
struct Recurrence {
  Id i{}, j{}, x{}, y{}, at{}, neighbors{}, copies{};
  Reply moved{}, near{}, wrong{};
  bool valid() const { return copies != 0; }
};

inline Reply replace(Span tail, Id offset, Id count, Span words) {
  Reply out{};
  Id n = 0;
  auto attach = [&](Span part) {
    for (Id w : part) {
      if (n == horizon)
        break;
      out[n++] = w;
    }
  };
  attach(tail.first(offset));
  attach(words);
  attach(tail.subspan(offset + count));
  return out;
}

inline Recurrence again(Span old, Span prefix, const Trace &trace) {
  Recurrence out{};
  if (trace.gap() || !trace.state())
    return out;
  Span tail = old.subspan(trace.anchor().a);
  for (auto node = trace.anchor(); node.b; node = trace.previous(node)) {
    auto left = trace.previous(node);
    Id x = node.a - left.a - 1;
    Id y = node.b - left.b - 1;
    if ((!x && !y) || x > horizon || y > horizon)
      continue;
    Span past = old.subspan(left.a, x);
    for (Id u = 0; u < horizon && u + x <= tail.size(); ++u) {
      if (!std::ranges::equal(tail.subspan(u, x), past))
        continue;
      Id p = trace.anchor().a + u;
      Id neighbors = (left.a && p && old[left.a - 1] == old[p - 1]) +
                     (p + x < old.size() && old[p + x] == old[node.a - 1]);
      if (!x && neighbors != 2)
        continue;
      // More agreements at the edges, then more matching interior
      // positions, then first proposed change, then latest source.
      ++out.copies;
      if (out.copies != 1 &&
          std::tuple(neighbors, x, missing - u) <=
              std::tuple(out.neighbors, out.x, missing - out.at))
        continue;
      out.i = left.a;
      out.j = left.b;
      out.x = x;
      out.y = y;
      out.at = u;
      out.neighbors = neighbors;
    }
  }
  if (out.valid()) {
    auto words = prefix.subspan(out.j, out.y);
    out.moved = replace(tail, out.at, out.x, words);
    out.near = replace(tail, std::min<Id>(out.at + 1, tail.size() - out.x),
                       out.x, words);
    out.wrong = replace(tail, out.at, out.x, prefix.subspan(out.j + 1, out.y));
  }
  return out;
}
} // namespace revision
