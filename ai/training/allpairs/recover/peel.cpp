#include "rows.hpp"

int main(int argc, char **argv) try {
  bool trace = argc == 3 && std::string(argv[2]) == "--trace";
  bool save = argc == 4 && std::string(argv[2]) == "--save";
  if (argc != 2 && !trace && !save)
    return 2;
  Bag b(argv[1], trace);
  std::cout << "order\trows\ttypes\ttokens\tlongest\tmost_copies\tpasses\n";
  b.report();
  for (b.order = 2; b.types; ++b.order) {
    b.rounds = 0;
    if (b.order <= 3)
      b.singles();
    else
      b.several();
    b.report();
    if (save && b.order >= 4 && b.types) {
      std::ofstream residual(std::string(argv[3]) + std::to_string(b.order) +
                             ".rows");
      for (Id id : b.live()) {
        const auto &r = b.rows[id];
        residual << r.copies;
        for (Id i = 0; i < r.width; ++i)
          residual << ' ' << b.text[r.start + i];
        residual << '\n';
      }
      if (!residual)
        throw std::runtime_error("Cannot preserve residual");
    }
  }
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << std::endl;
  return 1;
}
