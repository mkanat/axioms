// Export the writer's two chosen intervals and *every* candidate before
// discarding weaker alignments. The audit rebuilds the expected rows in Python.
#include "../match.hpp"
#include <iostream>

using namespace gap;

int main(int argc, char **argv) try {
  require(argc == 3, "Expected pilot root and output");
  Source s{argv[1], "dev"};
  Text train(s.index()), prompt(s.target());
  File<Id> offsets(s.index() / "counts"), positions(s.index() / "positions");
  File<Literal> one(s.table("literal", "one"));
  require(one.size() == prompt.tokens(), "Inconsistent request count");
  Access reader(train.words.view(), offsets.view(), positions.view());
  Search search(train.words.view());
  Binary out(argv[2]);
  std::vector<Site> found;
  for (Id r = 0; r < prompt.rows(); ++r) {
    Recent recent;
    auto row = prompt.row(r);
    for (Id n = 1; n <= row.size(); ++n) {
      auto prefix = row.first(n);
      Id i = prompt.starts[r] + n - r - 3;
      Id width = one[i].width;
      recent.add(reader.ending(prefix));
      auto work = plan(recent, width, n);
      auto &a = work.projection.near;
      auto &b = work.projection.far;
      found.clear();
      search.each(prefix, width, work, [&](Site s) { found.push_back(s); });
      out.add(std::array<Id, 8>{
          width, work.lower, a.offset, a.width, b.offset, b.width,
          Id(a.positions.size() + b.positions.size()), Id(found.size())});
      for (auto s : found)
        out.add(std::array<Id, 3>{s.p, s.length, s.d});
    }
  }
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
