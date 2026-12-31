// Expose the two internal masks in training order for the small pilot only.
// The independent values come from distances between words in replay.py.
#include "../joint.hpp"
#include <iostream>
using namespace joint_writer;

struct Mask {
  Id request, address;
  Id ordinary, reflected;
};
static_assert(sizeof(Mask) == 16);

int main(int argc, char **argv) try {
  require(argc == 3, "Expected pilot base and output");
  Source s{argv[1], "dev"};
  Text train(s.index()), target(s.target());
  File<Id> offsets(s.index() / "counts"), positions(s.index() / "positions");
  File<Literal> literal(s.table("literal", "one"));
  require(train.tokens() < 2000000 && target.tokens() < 200000, "Pilot only");
  std::vector<Id> order(positions.view().begin(), positions.view().end());
  for (Id x = 1; x + 1 < offsets.size(); ++x)
    std::sort(order.begin() + offsets[x], order.begin() + offsets[x + 1]);
  Binary out(argv[2]);
  Id number = 0;
  for (Id i = 0; i < target.rows(); i++) {
    auto row = target.row(i);
    for (Id cut = 1; cut <= row.size(); ++cut, ++number) {
      auto a = visible(row.first(cut));
      auto [x, d] = choose(a, offsets.view(), literal[number].width);
      if (!x)
        continue;
      auto b = reverse_inner(a, d);
      for (Id j = offsets[x]; j < offsets[x + 1]; ++j) {
        Site site(train.words.view(), order[j]);
        if (site.through >= d)
          out.add(Mask{number, order[j] + d, site.matched(a, d),
                       site.matched(b, d)});
      }
    }
  }
  out.close();
} catch (const std::exception &ex) {
  std::cerr << ex.what() << '\n';
  return 1;
}
