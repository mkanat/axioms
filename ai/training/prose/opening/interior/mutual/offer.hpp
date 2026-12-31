// Complete sets at a writing position. The fixed fields are uint32_t in
// little-endian order. Higher support and earlier sites break remaining ties.
#pragma once
#include "../sensitivity/effect.hpp"

namespace mutual {
using namespace prose;

struct Header {
  Id number, row, cut, a, g, d, width, sites;
};

struct LiteralOffer {
  Id first, outside;
  Reply words;
};
struct AlignmentOffer {
  Id first;
  probe::Support support;
  Reply words;
};
static_assert(sizeof(Header) == 32 && sizeof(LiteralOffer) == 32 &&
              sizeof(AlignmentOffer) == 48);

struct Collection {
  Header h{};
  std::vector<LiteralOffer> a;
  std::vector<AlignmentOffer> g;

  void write(Binary &file) const {
    file.add(h);
    for (auto &x : a)
      file.add(x);
    for (auto &x : g)
      file.add(x);
  }

  bool read(std::ifstream &stream) {
    if (stream.peek() == std::char_traits<char>::eof())
      return false;
    stream.read(reinterpret_cast<char *>(&h), sizeof(h));
    require(h.a >= 2 && h.g >= 2 && h.d <= h.a && h.a <= h.sites &&
                h.width >= 3,
            "Bad co-leader counts");
    a.resize(h.a);
    g.resize(h.g);
    stream.read(reinterpret_cast<char *>(a.data()), h.a * sizeof(LiteralOffer));
    stream.read(reinterpret_cast<char *>(g.data()),
                h.g * sizeof(AlignmentOffer));
    return true;
  }
};
} // namespace mutual
