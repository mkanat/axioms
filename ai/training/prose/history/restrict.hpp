#pragma once
#include "history.hpp"
namespace history {
enum Criterion {
  PhraseE,
  PhraseP,
  PhraseJ,
  PhraseS,
  PhraseU,
  MassE,
  MassU,
  AnyOrderE,
  RareE,
  RareP,
  RareJ,
  RareU,
  RareAll,
  PhraseETop,
  PhraseJTop,
  RareETop,
  RareJTop,
  Criteria
};
constexpr std::array<const char *, Criteria> criterion_names{
    "E.phrase",   "P.phrase",  "J.phrase",    "S.phrase",     "U.phrase",
    "E.first",    "U.first",   "E.unordered", "E.rare",       "P.rare",
    "J.rare",     "U.rare",    "T.rare",      "E.phrase.top", "J.phrase.top",
    "E.rare.top", "J.rare.top"};
struct Filter {
  Id number, origin;
  std::uint16_t retained, support;
  unsigned char method, evidence, kept, presence;
};
static_assert(sizeof(Filter) == 16);
} // namespace history
