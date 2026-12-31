#pragma once
#include "../rules.hpp"
namespace vary {
using namespace force;
struct Placement {
  Id p, s, row, page;
  Reply g;
  Part rest;
  std::array<Id, 25> gap;
};
static_assert(sizeof(Placement) == 38 * 4);
} // namespace vary
