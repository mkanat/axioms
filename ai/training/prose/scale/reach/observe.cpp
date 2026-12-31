// Report only observations for fixed, already issued candidates.
#include "pairs.hpp"
#include "segments.hpp"

int main(int argc, char **argv) try {
  using namespace reach;
  require(argc == 6, "Usage: observe BASE SPLIT WORK pairs|segments CHUNK");
  Path root = argv[1], dir = argv[3];
  std::string split = argv[2], method = argv[4];
  const auto chunk = std::stoul(argv[5]);
  require(chunk >= 1 && chunk < missing, "Invalid chunk");
  Questions q(root / "prose" / split, dir);
  if (method == "pairs") {
    size_t n = std::filesystem::file_size(root / "prose" / "train" / "letters");
    require(n >= 2 && n < missing, "Invalid vocabulary");
    PairTable table(q, n);
    scan(root, table, chunk);
    publish(dir / method, table.answers(q));
  } else if (method == "segments") {
    Runs table(q);
    scan(root, table, chunk);
    publish(dir / method, table.answers(q));
  } else
    throw std::runtime_error("Expected pairs or segments");
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
