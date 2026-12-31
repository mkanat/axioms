// One supplied old passage and one visible prefix per request. No held-out
// directory, receipt, page address, continuation or revision flag is read.
#include "writer.hpp"
#include <iostream>
#include <sstream>

using namespace revision;

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training folder");
  static_assert(sizeof(Record) == 38 * sizeof(Id) &&
                sizeof(Set) == 44 * sizeof(Reply));
  Archive archive(argv[1]);
  for (auto method : names)
    std::cout << method << "\t";
  std::cout << "\n" << std::flush;
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream input(line);
    Id count;
    require(bool(input >> count) && count, "Missing old lead");
    std::vector<Id> old, opening;
    Id w;
    while (input >> w) {
      require(w > 0 && w < marker, "Invalid Mass");
      (old.size() < count ? old : opening).push_back(w);
    }
    require(input.eof() && !opening.empty(), "Missing current prefix");
    Trace trace(old);
    for (Id x : opening)
      trace.add(x);
    auto result = ask(archive, old, opening, trace);
    std::cout.write(reinterpret_cast<const char *>(&result.record),
                    sizeof(Record));
    std::cout.write(reinterpret_cast<const char *>(&result.responses),
                    sizeof(Set));
    std::cout.flush();
  }
  require(std::cin.eof(), "Input failure");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
