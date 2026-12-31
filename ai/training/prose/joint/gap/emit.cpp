// One file holds all assigned alternatives. A second holds the sparse
// changes relative to One column or One whole, for the common scorer.
#include "select.hpp"
#include <iostream>

using namespace gap;
int main(int argc, char **argv) try {
  require(argc == 8, "Expected base split forecasts policy whole full changes");
  Source s{argv[1], argv[2]};
  File<Literal> one(s.table("literal", "one"));
  File<Id> text(s.index() / "text");
  File<Answer> forecasts(argv[3]);
  Id rule = lookup(argv[4]);
  bool whole = std::stoi(argv[5]);
  Binary all(argv[6]), changes(argv[7]);
  Id last = missing, issued = 0, changed = 0;
  for (const auto &a : forecasts.view()) {
    if (last != missing && a.request <= last)
      throw std::runtime_error("Unordered forecasts");
    last = a.request;
    auto &old = one[last];
    auto p = choose(a, old, whole)[rule];
    if (!p)
      continue;
    ++issued;
    auto reply = after(text.view(), p);
    all.add(Written{last, reply});
    if (reply != old.answer(text.view(), !whole)) {
      changes.add(Written{last, reply});
      ++changed;
    }
  }
  all.close();
  changes.close();
  std::cout << labels[rule] << " issued " << issued << " changed " << changed
            << "\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
