// Compare co-leaders and prepare one full override set. No reference text.
#include "choice.hpp"
#include <iostream>

namespace mutual {
void combine(const Path &offers, const Path &baseline, const Path &local,
             const Path &pending) {
  std::ifstream input(offers, std::ios::binary);
  input.exceptions(std::ios::badbit | std::ios::failbit);
  Binary table(local), updated(pending);
  File<Written> old(baseline);
  Collection c;
  size_t seen = 0, changed = 0, accepted = 0, k = 0;
  while (c.read(input)) {
    auto choice = choose(c);
    table.add(choice);
    while (k < old.size() && old[k].number < c.h.number)
      updated.add(old[k++]);
    require(k < old.size() && old[k].number == c.h.number &&
                old[k].proposal == reply(c, choice.labels[2]),
            "Wrong earlier continuation");
    auto &out = reply(c, choice.labels[4]);
    updated.add(Written{c.h.number, out});
    changed += out != old[k].proposal;
    accepted += choice.external == 6;
    ++seen;
    ++k;
  }
  while (k < old.size())
    updated.add(old[k++]);
  updated.close();
  table.close();
  std::cout << seen << " double ties " << accepted << " external exact "
            << changed << " changed\n";
}
} // namespace mutual
int main(int argc, char **argv) try {
  prose::require(
      argc == 5,
      "Expected offers, baseline overrides, decisions and new overrides");
  mutual::combine(argv[1], argv[2], argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
