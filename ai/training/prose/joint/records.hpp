// Merge the two sorted ledgers on request number. All addresses returned
// from here designate the first Mass, even when that Mass is End.
#pragma once
#include "combine.hpp"

namespace joint_writer {
using Wide = uint64_t;

struct ChoicesAt {
  Actions rare{};
  ::gap::Options gap{};
  std::array<Id, orders> pairs(Span words, Preference selected,
                               bool whole) const {
    Id a = rare.at(selected.anchored);
    Id b = gap.at(selected.single_gap);
    std::array<Id, orders> out{};
    for (Id i = 0; i < orders; ++i)
      out[i] = combine(words, a, b, static_cast<Order>(i), whole);
    return out;
  }
};
struct Facts {
  const Row *one_earlier = nullptr;
  const ::gap::Answer *free = nullptr;
  ChoicesAt proposals(const Literal &a, bool whole) const {
    ChoicesAt out{};
    if (one_earlier)
      out.rare = apply(*one_earlier, a);
    if (free) {
      out.gap = ::gap::choose(*free, a, whole);
      for (auto &site : out.gap)
        if (site)
          ++site;
    }
    return out;
  }
};

class Ballots {
  File<Row> left;
  File<::gap::Answer> right;
  size_t a = 0, b = 0;

public:
  Ballots(const Path &r, const Path &g) : left(r), right(g) {}
  Id next() const {
    Id x = a == left.size() ? missing : left[a].request;
    Id y = b == right.size() ? missing : right[b].request;
    return std::min(x, y);
  }
  Facts read(Id request) {
    Facts out{};
    if (a < left.size() && left[a].request == request)
      out.one_earlier = &left[a++];
    if (b < right.size() && right[b].request == request)
      out.free = &right[b++];
    return out;
  }
  void finish() const {
    require(a == left.size() && b == right.size(), "Unconsumed ballot");
  }
};
} // namespace joint_writer
