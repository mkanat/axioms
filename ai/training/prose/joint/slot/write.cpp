// Recover X and Y only from the visible prefix and the chosen training row.
#include "../../literal/tables.hpp"
#include "slot.hpp"
#include <iostream>

namespace {
using namespace slot;
void run(Source source, const Path &input, const Path &out) {
  File<gap::Answer> gaps(input);
  Text held(source.target());
  literal::Training training(source.index(), source.dir() / "train" / "pages");
  auto locate = [&](Id p) { return training.pages.at(p); };
  Reader scan(training.text, training.counts, training.positions, locate);
  Binary output(out / "observations"), main(out / "exact"),
      moved(out / "other");
  Id row = 0, n = 0, principal = 0, additional = 0;
  for (auto &entry : gaps.view()) {
    auto &a = entry.choices[gap::joint];
    if (a.empty())
      continue;
    Id i = entry.request;
    while (held.starts[row + 1] - row - 3 <= i)
      ++row;
    auto prompt = held.row(row).first(i + row + 3 - held.starts[row]);
    Frame r;
    if (!scan.choose(i, prompt, a, r))
      continue;
    output.add(r);
    auto issue = [&](Name name, Binary &file, Id &count) {
      if (Id f = r.methods[name].f) {
        auto words = after(training.text, r.donor);
        words[0] = f;
        file.add(Written{i, words});
        ++count;
      }
    };
    issue(exact, main, principal);
    issue(other, moved, additional);
    if (++n % 50000 == 0)
      std::cout << n << " eligible\n" << std::flush;
  }
  output.close();
  main.close();
  moved.close();
  std::cout << n << " eligible, " << principal << " exact, " << additional
            << " other\n";
}
} // namespace
int main(int argc, char **argv) try {
  prose::require(argc == 5, "Expected base split forecasts folder");
  run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
