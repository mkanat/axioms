#pragma once
#include "choose.hpp"
#include <unordered_map>
namespace vary {
struct Hash {
  size_t operator()(const Reply &g) const {
    size_t x = 0;
    for (auto w : g)
      x = (x + w) * 0x9e3779b185ebca87ULL;
    return x ^ (x >> 32);
  }
};
struct Group {
  std::vector<const Placement *> all;
  std::map<Id, Fixed> kept;
  const Fixed &prepare(Id h, Id d) {
    return kept.try_emplace(h * 32 + d, h, d, all).first->second;
  }
};
struct Training {
  std::unordered_map<Reply, Group, Hash> groups;
  const Fixed empty{3, 6, {}};
  explicit Training(std::span<const Placement> values) {
    for (auto &x : values)
      groups[x.g].all.push_back(&x);
  }
  const Fixed &get(const Trial &t) {
    auto i = groups.find(t.g);
    return i == groups.end()
               ? empty
               : i->second.prepare(t.h, t.proposal[Copy].distance);
  }
};

Span take_questions(Span &data, const Trial &t) {
  Span gap;
  for (Id i = 0; i < t.sites; ++i) {
    require(data.size() >= 11 && data[0] == t.n && data[1] == t.h &&
                data[2] <= 30 && data[2] + 10 <= data.size() &&
                (data[2] < 6) == bool(t.overlap),
            "Mismatched trials");
    if (!i) {
      require(t.proposal[Copy].distance == data[2] &&
                  std::ranges::equal(t.g, data.subspan(4, 6)),
              "Changed ordinary proposal");
      if (!t.overlap)
        gap = data.subspan(10, data[2] - 6);
    }
    data = data.subspan(data[2] + 10);
  }
  require(t.sites > 0, "Empty trial");
  return gap;
}
} // namespace vary
