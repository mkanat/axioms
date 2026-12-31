// No hidden positions or scoring information enter these choices.
#include "rank.hpp"
#include <iostream>

using namespace shapes;

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, working area, output");
  auto index = Path(argv[1]) / "links" / "index";
  Reading data(argv[2]);
  File<Id> offsets(index / "counts");
  Id ends = std::filesystem::file_size(index / "starts") / sizeof(Id) - 1;
  Binary out(argv[3]);
  for (auto &f : data.requests.frames.view())
    out.add(choose(data, f, offsets.view(), ends));
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
