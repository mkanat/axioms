#pragma once
#include "../position.hpp"
namespace combined {
using namespace prose;
struct Prior {
  Reply one, column, earlier;
  Id first;
};
static_assert(sizeof(Prior) == 76);
} // namespace combined
