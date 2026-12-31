// Apply the writer's own controls on recorded sample ballots only.
#include "../select.hpp"
#include <iostream>

int main() try {
  using namespace joint_writer;
  for (auto policy : policies)
    std::cout << policy << ' ';
  std::cout << '\n';
  Row r;
  Literal one;
  while (std::cin.read(reinterpret_cast<char *>(&r), sizeof(r))) {
    require(bool(std::cin.read(reinterpret_cast<char *>(&one), sizeof(one))),
            "Missing literal ballot");
    std::cout << r.request;
    for (Id action : joint_writer::apply(r, one))
      std::cout << ' ' << action;
    std::cout << '\n';
  }
  require(std::cin.eof() && !std::cin.gcount(), "Incomplete row");
  require(bool(std::cout), "Incomplete control output");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
