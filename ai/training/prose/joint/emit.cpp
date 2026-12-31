// Preserve the whole One-column reply if the next choice stays fixed.
// Otherwise retain the first winning training site's following words.
#include "select.hpp"
#include <iostream>

using namespace joint_writer;
int main(int argc, char **argv) try {
  require(argc == 6, "Expected base split answers rule output");
  Source s{argv[1], argv[2]};
  Text training(s.index());
  File<Literal> one(s.table("literal", "one"));
  File<Row> forecasts(argv[3]);
  Id rule = policy_index(argv[4]);
  Binary out(argv[5]);
  Id kept = 0, changed = 0, last = missing;
  auto text = training.words.view();
  for (const auto &r : forecasts.view()) {
    if (last != missing && r.request <= last)
      throw std::runtime_error("Out-of-order requests");
    last = r.request;
    auto a = one[last];
    Id at = apply(r, a)[rule];
    if (!at)
      continue;
    ++kept;
    if (a.column && text[a.column + 1] == text[at])
      continue;
    ++changed;
    out.add(Written{last, after(text, at - 1)});
  }
  out.close();
  std::cout << policies[rule] << ' ' << kept << " decisions " << changed
            << " changed from One column\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
