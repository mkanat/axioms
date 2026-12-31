// Export one compact step per distinct row. The independent checker reads
// these in reverse order and knows nothing about the search data structures.
#include "../rows.hpp"
int main(int argc, char **argv) try {
  if (argc != 3)
    return 2;
  Bag b(argv[1], false);
  std::ofstream out(argv[2], std::ios::binary);
  b.receipt = &out;
  std::cout << "order\trows\ttypes\ttokens\tlongest\tmost_copies\tpasses\n";
  b.report();
  for (b.order = 2; b.order <= 4 && b.types; ++b.order) {
    b.rounds = 0;
    if (b.order <= 3)
      b.singles();
    else
      b.several();
    b.report();
  }
  for (Id id : b.live()) {
    const auto &r = b.rows[id];
    Id record[] = {0, r.start, r.width, r.copies, 0, 0};
    out.write(reinterpret_cast<const char *>(record), sizeof(record));
  }
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete step file");
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << std::endl;
  return 1;
}
