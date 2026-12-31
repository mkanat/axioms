// All nonzero addresses in the common interface point at the first proposed
// Mass. A zero address keeps the caller's literal reply.
#pragma once
#include "gap/select.hpp"
#include "select.hpp"

namespace joint_writer {
enum Order {
  rare_only,
  gap_only,
  rare_first,
  gap_first,
  agree_both,
  accept_either,
  orders
};
constexpr std::array order_names{"rare_only", "gap_only",   "rare_first",
                                 "gap_first", "agree_both", "accept_either"};
struct Preference {
  Id anchored;
  Id single_gap;
  Order order;
};

inline bool compatible(Span data, Id a, Id b, bool whole) {
  if (!a || !b)
    return false;
  return whole ? after(data, a - 1) == after(data, b - 1) : data[a] == data[b];
}

inline Id combine(Span text, Id a, Id b, Order mode, bool whole) {
  if (mode == rare_only)
    return a;
  if (mode == gap_only)
    return b;
  if (mode == rare_first)
    return a ? a : b;
  if (mode == gap_first)
    return b ? b : a;
  if (!a || !b)
    return mode == accept_either ? (a ? a : b) : 0;
  return compatible(text, a, b, whole) ? b : 0;
}
} // namespace joint_writer
