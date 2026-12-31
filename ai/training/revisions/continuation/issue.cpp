#include "ledger.hpp"
#include <iostream>
using namespace revision;

int main(int argc, char **argv) try {
  require(argc == 4, "Expected training folder, query folder, output folder");
  Archive archive(argv[1]);
  Leads query(argv[2]);
  Issue ledger(argv[3]);
  std::ofstream methods(Path(argv[3]) / "methods");
  methods.exceptions(std::ios::badbit | std::ios::failbit);
  for (auto name : names)
    methods << name << '\n';
  methods.close();
  for (Id row = 0; row < query.current.rows(); ++row) {
    auto old = query.old.row(row), now = query.current.row(row);
    Trace trace(old);
    for (Id i = 0; i < now.size(); ++i) {
      trace.add(now[i]);
      ledger.add(ask(archive, old, now.first(i + 1), trace));
    }
    if ((row + 1) % 5000 == 0)
      std::cerr << row + 1 << " pages issued\n";
  }
  ledger.close();
  std::cout << query.current.tokens() << " positions on "
            << query.current.rows() << " leads, " << rules
            << " replies per position\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
