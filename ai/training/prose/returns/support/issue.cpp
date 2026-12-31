// Apply the declared decision without opening the target paragraphs.
#include "decide.hpp"
#include <iostream>
using namespace support;

int main(int argc, char **argv) try {
  require(argc == 6, "Expected root, split, ballot, support and output");
  Source s{argv[1], argv[2]};
  File<Result> choices(name(s, "one", argv[3]));
  File<Report> info(argv[4]);
  Binary output(argv[5]);
  Id i = 0, taken = 0;
  for (auto &a : choices.view()) {
    if (!a.moves())
      continue;
    auto &r = info[i++];
    require(r.number == a.pair.number && r.same.sites == a.votes,
            "Unmatched votes");
    if (allow(a.pair, r)) {
      output.add(Written{r.number, a.chosen});
      ++taken;
    }
  }
  require(i == info.size(), "Excess records");
  output.close();
  std::cout << taken << " selected of " << i << "\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
