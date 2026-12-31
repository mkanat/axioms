// Save all scores before learning which spellings have an outside reference.
#include "usage.hpp"
using namespace edits;

int main(int argc, char **argv) try {
  check(argc == 2, "Supply the observations folder");
  Path folder = argv[1];
  Usage u(folder);
  Compare compare;
  for (auto name : {"arcs", "pathways"}) {
    Path source = folder / name;
    File out(source.string() + ".positions");
    Wide n = 0, nonzero = 0, immediate = 0, both = 0;
    auto add = [&](const auto &rows) {
      for (const auto &row : rows) {
        auto r = compare.count(u, row.x, row.y);
        out.put(r);
        ++n;
        nonzero += r.signed_count > 0;
        immediate += r.inner > 0;
        both += r.left_cells > 0 && r.right_cells > 0;
      }
    };
    if (Text(name) == "arcs")
      add(read<Arc>(source));
    else
      add(read<Pathway>(source));
    out.close();
    std::cout << name
              << " pairs both_covered shared_positions shared_neighbors\n"
              << n << ' ' << both << ' ' << nonzero << ' ' << immediate << '\n';
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
