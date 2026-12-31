// At each cut save two answers already written, whether there are
// preceding paragraphs, and (when supplied) the last six visible positions.
// No row length, number remaining, or later positions are saved.
#include "prior.hpp"
#include <iostream>
int main(int argc, char **argv) try {
  using namespace combined;
  require(argc == 4, "Expected data folder, split, output");
  Source s{argv[1], argv[2]};
  Text train(s.index()), given(s.target());
  File<Literal> earlier(s.table("literal", "one"));
  File<Id> pages(s.target() / "pages");
  require(given.tokens() == earlier.size() && pages.size() == given.rows(),
          "Mismatched rows");
  Binary out(argv[3]);
  Id n = 0;
  for (Id r = 0; r < given.rows(); ++r) {
    auto row = given.row(r);
    Id first = !r || pages[r] != pages[r - 1];
    for (Id cut = 1; cut <= row.size(); ++cut) {
      auto &l = earlier[n++];
      Prior next{l.answer(train.words.view(), false),
                 l.answer(train.words.view(), true), abstention(), first};
      if (cut >= horizon)
        std::ranges::copy(row.first(cut).last(horizon), next.earlier.begin());
      out.add(next);
    }
  }
  out.close();
  std::cout << n << " independent openings\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
