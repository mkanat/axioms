#include "exchanges.hpp"
#include <iostream>

using namespace revision;

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training folder");
  Path folder(argv[1]);
  Leads train(folder);
  File<Id> next(folder / "next");
  File<Byte> states(folder / "states");
  require(next.size() == train.current.words.size() &&
              states.size() == next.size(),
          "Training pointers disagree");
  std::vector<Observation> all;
  std::array<Id, 9> sizes{};
  for (Id row = 0; row < train.current.rows(); ++row) {
    auto old = train.old.row(row), now = train.current.row(row);
    for (Id j = 0; j < now.size(); ++j) {
      Id p = train.current.starts[row] + j;
      if (states[p] < 2 || states[p] > 4)
        continue;
      Id w = states[p] - 1;
      Id a = next[p] - train.old.starts[row];
      Id b = j + 1 - w;
      Id d = exchange(old, now, a, b, w);
      if (!d)
        continue;
      auto x = phrase(old.subspan(a, d));
      auto y = phrase(now.subspan(b, w));
      auto boundary = edges(old, a, d);
      all.push_back({x, y, row, boundary, 0});
      all.push_back({y, x, row, boundary, 1});
      ++sizes[(d - 1) * 3 + w - 1];
    }
  }
  std::sort(all.begin(), all.end());
  Binary out(folder / "exchanges");
  for (const auto &w : all)
    out.add(w);
  out.close();
  std::cout << "old current pairs\n";
  for (Id i = 0; i < sizes.size(); ++i)
    std::cout << i / 3 + 1 << ' ' << i % 3 + 1 << ' ' << sizes[i] << '\n';
  std::cout << all.size() / 2 << " substitutions\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
