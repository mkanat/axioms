// Contiguous Collections at paired positions. No vocabulary or answer labels.
#pragma once
#include <algorithm>
#include <array>
#include <limits>
#include <span>
#include <stdexcept>
#include <tuple>
#include <vector>

namespace move_order {
using Words = std::vector<int>;
using Row = std::span<const int>;
constexpr int reach = 12;

struct Interval {
  int at{};
  int width{};
  int end() const { return at + width; }
  bool fits(Row words) const {
    return at >= 0 && width > 0 && end() <= int(words.size());
  }
  Row in(Row words) const { return words.subspan(at, width); }
  auto operator<=>(const Interval &) const = default;
};

inline bool equal(Row x, Row y) {
  return x.size() == y.size() && std::equal(x.begin(), x.end(), y.begin());
}

inline std::vector<Interval> occurrences(Row words, Row part) {
  std::vector<Interval> result;
  if (!part.empty()) {
    for (int i = 0; i + part.size() <= words.size(); ++i)
      if (words[i] == part[0] &&
          std::equal(part.begin(), part.end(), words.begin() + i))
        result.push_back({i, int(part.size())});
  }
  return result;
}

struct Run {
  int q{}, p{}, width{};
  Interval query() const { return {q, width}; }
  Interval passage() const { return {p, width}; }
};

struct Prompt {
  Row p, q;
  std::vector<Run> runs() const {
    std::vector<Run> out;
    for (int i = 0; i < int(q.size()); ++i) {
      for (int j = 0; j < int(p.size()); ++j) {
        if (q[i] != p[j] || (i && j && q[i - 1] == p[j - 1]))
          continue;
        int w = 1;
        while (i + w < int(q.size()) && j + w < int(p.size()) &&
               q[i + w] == p[j + w])
          ++w;
        out.push_back({i, j, w});
      }
    }
    return out;
  }
  bool unique(Run x) const {
    auto g = x.query().in(q);
    return occurrences(p, g).size() == 1 && occurrences(q, g).size() == 1;
  }
};

using Key = std::array<int, 3>;

struct Pair {
  Run a, b;

  // A precedes B in the question throughout. Only the passage order can vary.
  bool reversed() const { return a.p > b.p; }
  Interval l() const { return (reversed() ? b : a).passage(); }
  Interval r() const { return (reversed() ? a : b).passage(); }
  int h() const { return r().at - l().end(); }
  int coverage() const { return a.width + b.width; }
  bool usable(Row q) const {
    return a.query().end() <= b.q && h() >= 0 &&
           !equal(a.query().in(q), b.query().in(q));
  }
  Key key(Row q) const {
    return {a.q, b.q - a.query().end(), int(q.size()) - b.query().end()};
  }
  bool unique(Prompt text) const { return text.unique(a) && text.unique(b); }
  auto priority() const {
    return std::tuple(-coverage(), h(), a.q, b.q, a.p, b.p);
  }
};

template <class F> void pairs(Prompt text, F use) {
  auto runs = text.runs();
  for (size_t j = 0; j < runs.size(); ++j)
    for (size_t i = 0; i < j; ++i) {
      Pair x{runs[i], runs[j]};
      if (x.usable(text.q))
        use(x);
    }
}

// Side 0, 1 or 2 indicates how many of the two Collections precede F.
// u and v measure intervening Masses in passage order, always nonnegative.
struct Shape {
  int side{}, u{}, v{};
  bool usable() const { return side >= 0 && u + v <= reach; }
  static Shape at(Pair x, Interval f) {
    auto l = x.l(), r = x.r();
    if (f.end() <= l.at)
      return {0, l.at - f.end(), x.h()};
    if (l.end() <= f.at && f.end() <= r.at)
      return {1, f.at - l.end(), r.at - f.end()};
    if (r.end() <= f.at)
      return {2, x.h(), f.at - r.end()};
    return {-1, 0, 0};
  }
  Shape mirror() const { return {2 - side, v, u}; }

  // Test either or both new edges of F. Invalid offers have width zero.
  Interval place(Pair x, int width, bool stretch) const {
    if (side == 0 && x.h() == v)
      return {x.l().at - u - width, width};
    if (side == 2 && x.h() == u)
      return {x.r().end() + v, width};
    if (side == 1 && (stretch || x.h() == u + width + v))
      return {x.l().end() + u, x.h() - u - v};
    return {};
  }
  std::array<int, 2> starts(Pair x, Interval f) const {
    if (side == 0)
      return {f.end(), x.l().end()};
    if (side == 1)
      return {x.l().end(), f.end()};
    return {x.l().end(), x.r().end()};
  }
};

struct Site {
  int example{};
  Pair anchors;
  Interval f;
  Shape shape;
};

struct Column {
  Prompt text;
  Pair anchors;
  Interval f;
};

inline int equal_positions(Row x, int start, Row y, int other, int width,
                           bool reverse = false) {
  int count = 0;
  for (int i = 0; i < width; ++i)
    count += x[start + i] == y[other + (reverse ? width - i - 1 : i)];
  return count;
}

inline int outside(Row p, int at, bool reverse) {
  if (at < 0)
    return reverse ? -2 : -1;
  if (at >= int(p.size()))
    return reverse ? -1 : -2;
  return p[at];
}

inline int question(Prompt a, Pair x, Prompt b, Pair y) {
  auto k = x.key(a.q);
  return x.coverage() + equal_positions(a.q, 0, b.q, 0, k[0]) +
         equal_positions(a.q, x.a.query().end(), b.q, y.a.query().end(), k[1]) +
         equal_positions(a.q, x.b.query().end(), b.q, y.b.query().end(), k[2]);
}

using Score = std::array<int, 4>;

inline Score score(Column target, Column source, Shape shape, bool mirror) {
  int q = question(target.text, target.anchors, source.text, source.anchors);
  Row p = target.text.p, t = source.text.p;
  auto a = shape.starts(target.anchors, target.f);
  auto b = (mirror ? shape.mirror() : shape).starts(source.anchors, source.f);
  if (mirror)
    std::swap(b[0], b[1]);
  int same = equal_positions(p, a[0], t, b[0], shape.u, mirror) +
             equal_positions(p, a[1], t, b[1], shape.v, mirror);
  int before = source.f.at - 1, after = source.f.end();
  if (mirror)
    std::swap(before, after);
  int near =
      (outside(p, target.f.at - 1, false) == outside(t, before, mirror)) +
      (outside(p, target.f.end(), false) == outside(t, after, mirror));
  return {q, same - shape.u - shape.v, near, target.anchors.coverage()};
}
} // namespace move_order
