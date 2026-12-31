// Count how much of an aligned nomination depends on just one Mass.
// Suppressing that word removes every origin pair containing it.
#include "columns.hpp"
#include <map>

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected training folder");
  fs::path root(argv[1]);
  Matrix matrix(root / "near.groups", comparison(root).size());
  std::ifstream in(root / "open.pairs");
  auto out = create(root / "open.support");
  Id x, y;
  while (in >> x >> y) {
    auto &a = matrix.profile.at(x);
    auto &b = matrix.profile.at(y);
    std::map<Id, Id> uses;
    Id n = 0;
    size_t i = 0, j = 0;
    while (i < a.size() && j < b.size()) {
      if (a[i].group < b[j].group)
        i++;
      else if (a[i].group > b[j].group)
        j++;
      else {
        auto c = matrix.columns[a[i].group];
        if ((a[i].mask & b[j].mask) && c.stop - c.start <= 16) {
          uses[c.words.x]++;
          uses[c.words.y]++;
          n++;
        }
        i++;
        j++;
      }
    }
    Id most = 0;
    for (auto [word, count] : uses)
      most = std::max(most, count);
    out << x << ' ' << y << ' ' << n << ' ' << uses.size() << ' ' << n - most
        << '\n';
  }
  if (!in.eof())
    throw std::runtime_error("Incomplete request");
  out.close();
}
