// One nonempty prompt per line. Only training observations are opened.
#include "record.hpp"
#include <iostream>
#include <sstream>

namespace {
using namespace reapply;
void print(const std::optional<placement::Record> &x) {
  if (x && x->accepted())
    std::cout << ' ' << x->x << ' ' << x->y << ' ' << x->d << ' ' << x->mask
              << ' ' << x->place.count << ' ' << x->site;
  else
    std::cout << " 0 0 0 0 0 0";
}
void inspect(Writer &reader, Span prefix) {
  auto first = reader.begin(prefix);
  auto output = reader.continue_from(0, 0, first);
  std::cout << first.one.width << ' ' << first.one.n << ' ' << first.gap.length
            << ' ' << first.gap.n;
  print(first.marked.whole);
  print(first.marked.column);
  for (const auto &election : {output.direct, output.again})
    for (auto &reply : election)
      for (Id word : reply)
        std::cout << ' ' << word;
  std::cout << '\n' << std::flush;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 2, "Expected training base");
  Writer reader(argv[1]);
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    std::vector<Id> prefix;
    Id x;
    while (in >> x)
      prefix.push_back(x);
    require(in.eof(), "Expected space-separated word numbers");
    inspect(reader, prefix);
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
