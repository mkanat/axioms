// Read only the winning ballot, positions of X in the prompt and the
// training text. In particular there are no target comparisons in this pass.
#include "evidence.hpp"
#include <chrono>
#include <iostream>

int main(int argc, char **argv) try {
  using namespace fixed;
  require(argc == 6, "Expected root, split, source, ballot, output");
  Source s{argv[1], argv[2]};
  Source observation{s.root, "train"};
  literal::Training train(s.index(), observation.target() / "pages");
  Spellings spell(s);
  Earlier index(observation);
  Positions positions{train, index, spell, {}};
  File<Result> choices(name(s, argv[3], argv[4]));
  Text target(s.target());
  Binary output(argv[5]);
  Id row = 0, n = 0;
  auto start = std::chrono::steady_clock::now();
  for (auto &a : choices.view()) {
    if (!a.moves())
      continue;
    const auto &d = a.pair;
    while (target.starts[row + 1] - row - 3 <= d.number)
      ++row;
    auto prefix =
        target.row(row).first(d.number + row + 3 - target.starts[row]);
    output.add(positions.check(prefix, d));
    if ((++n) % 100000 == 0)
      std::cerr << n << " decisions in "
                << std::chrono::duration<double>(
                       std::chrono::steady_clock::now() - start)
                       .count()
                << " seconds\n";
  }
  output.close();
  std::cout << n << " marked, " << positions.frequencies.size()
            << " distinct known Collections\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
