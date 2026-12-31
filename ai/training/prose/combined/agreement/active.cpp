// A changed-replies ledger alone cannot tell whether an unchanged offer
// existed. Extract one eligibility bit for each direct rule. No reference.
#include "../../history/selection.hpp"
#include "../input.hpp"
#include <iostream>

int main(int argc, char **argv) try {
  using namespace combined;
  require(argc == 5, "Expected root split mode output");
  Config c(argv[1], argv[2], std::string_view(argv[3]) == "pilot");
  static_assert(!history::three_pages && !history::three_whole);
  File<Literal> baseline(c.source.table("literal", "one"));
  File<history::Local> local(c.study("history", "local"));
  require(baseline.size() == local.size(), "Missing article ballot");
  Binary out(argv[4]);
  Id next = 0, six = 0;
  for (Id i = 0; i < baseline.size(); ++i) {
    auto &b = local[i].both;
    bool x = history::applies(b, baseline[i], false),
         y = history::applies(b, baseline[i], true);
    next += x;
    six += y;
    out.add(uint8_t(x + 2 * y));
  }
  out.close();
  std::cout << baseline.size() << " openings with " << next
            << " active next and " << six << " active whole ballots\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
