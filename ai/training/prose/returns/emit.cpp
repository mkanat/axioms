// Export only winning transfers. Other cuts keep the corresponding
// literal choice. This pass sees no outcomes or overlap files.
#include "controls.hpp"
#include <iostream>

using namespace returns;
struct Write {
  Text source, target;
  File<Result> choices;
  Binary main;
  Write(Source s, const std::string &kind, const std::string &rule, Path dest)
      : source(s.index()), target(s.target()), choices(name(s, kind, rule)),
        main(dest) {}
  void issue() {
    Id last = missing, row = 0, changed = 0, total = 0, movable = 0;
    for (const auto &a : choices.view()) {
      Id i = a.pair.number;
      if ((last != missing && last >= i) || i >= target.tokens())
        throw std::runtime_error("Unexpected request order");
      last = i;
      if (!a.moves())
        continue;
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id cut = i + 3 + row - target.starts[row];
      auto prefix = target.row(row).first(cut);
      Alternatives controls(source.words.view(), prefix, a);
      main.add(Written{i, a.chosen});
      ++total;
      changed += a.chosen != controls.donor;
      movable += controls.movable;
    }
    main.close();
    std::cout << total << " marked choices, " << changed
              << " different from donor, " << movable
              << " with real neighbor\n";
  }
};

int main(int argc, char **argv) try {
  require(argc == 6, "Expected root split kind rule output");
  Write({argv[1], argv[2]}, argv[3], argv[4], argv[5]).issue();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
