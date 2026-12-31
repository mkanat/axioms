// Any row differing at exactly one position agrees at all positions
// of at least one of two disjoint Collections. Use their occurrence lists.
#pragma once
#include "../../position.hpp"
#include <limits>

namespace gap {
using namespace prose;
using Wide = uint64_t;
constexpr Id depth = 3;
constexpr Id longest = 32;

struct Interval {
  Id offset = 0; // distance of last Mass from proposed next position
  Id width = 0;
  Span positions{};

  void consider(Id d, Id w, Span posts) {
    if (!width || posts.size() < positions.size())
      *this = {d, w, posts};
  }
};

struct Bound {
  Interval near, far;
  Wide cost() const {
    return near.width ? near.positions.size() + far.positions.size()
                      : std::numeric_limits<Wide>::max();
  }
};

// Group [1] matches the last visible Mass, [2] the last two, [3] three.
using Groups = std::array<Span, depth + 1>;
class Access {
  Span text, offsets, positions;

public:
  Access(Span words, Span counts, Span sites)
      : text(words), offsets(counts), positions(sites) {
    require(offsets.size() > 1 && offsets.back() == positions.size(),
            "Invalid training projections");
  }
  Groups ending(Span prompt) const {
    Groups out{};
    Id x = prompt.back();
    if (x >= offsets.size() - 1)
      return out;
    out[1] = positions.subspan(offsets[x], offsets[x + 1] - offsets[x]);
    for (Id w = 2; w <= depth && w <= prompt.size() && !out[w - 1].empty();
         ++w) {
      Id v = prompt[prompt.size() - w];
      out[w] = Span(std::ranges::equal_range(
          out[w - 1], v, {}, [&](Id p) { return text[p + 1 - w]; }));
    }
    return out;
  }
};

class Recent {
  std::array<Groups, longest> prior;
  Id head = 0;

public:
  void add(Groups observations) {
    head = (head + longest - 1) % longest;
    prior[head] = observations;
  }
  const Groups &group(Id d) const { return prior[(head + d - 1) % longest]; }
  Bound project(Id n) const {
    if (n < 2 || n > longest)
      throw std::invalid_argument("Incorrect length");
    std::array<Interval, longest + 1> far;
    Interval best;
    for (Id d = n; d >= 2; --d) {
      Id w = std::min(depth, n - d + 1);
      best.consider(d, w, group(d)[w]);
      far[d] = best;
    }
    Bound result;
    Interval near;
    for (Id middle = 1; middle < n; ++middle) {
      Id w = std::min(depth, middle);
      Id d = middle + 1 - w;
      near.consider(d, w, group(d)[w]);
      Bound b{near, far[middle + 1]};
      if (b.cost() < result.cost())
        result = b;
    }
    return result;
  }
};
} // namespace gap
