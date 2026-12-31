#pragma once
#include "evidence.hpp"
namespace support {
inline bool boundary(const Pair &d) {
  if (d.start() && d.joined())
    return true;
  return d.w == d.v && (d.start() || d.joined());
}
inline bool allow(const Pair &d, const Report &support) {
  return boundary(d) || support.place.exchanged();
}
} // namespace support
