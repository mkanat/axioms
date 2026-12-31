// One index per body of training paragraphs. It includes every position.
#include "positions.hpp"
using namespace movement;
int main(int argc, char **argv) try {
  require(argc == 2, "expected output directory");
  Path folder(argv[1]);
  for (std::string side : {"en", "simple"}) {
    Rows rows(folder / (side + ".text"));
    Words sites;
    sites.reserve(rows.tokens());
    for (Id i = 1; i < rows.text.size(); ++i)
      if (rows.text[i])
        sites.push_back(i);
    std::sort(sites.begin(), sites.end(),
              [&](Id i, Id j) { return rows.earlier(i, j); });
    Output dest(folder / (side + ".index"));
    Id previous = 0;
    for (Id p : sites) {
      if (previous)
        require(rows.earlier(previous, p), "unordered positions");
      dest.add(p);
      previous = p;
    }
    dest.close();
    std::cout << side << " ordered " << sites.size() << " positions in "
              << rows.pages() << " paragraphs\n";
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
