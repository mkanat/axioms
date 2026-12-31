// Read only the competing training alignments, with no future answers.
#include "../../literal/tables.hpp"
#include "evidence.hpp"
#include <iostream>

namespace {
using namespace support;
struct Recount {
  Text train;
  literal::Pages pages;
  File<Pair> pairs;
  File<Result> whole, columns;
  explicit Recount(Source s)
      : train(s.index()),
        pages(s.index(), s.dir() / "train" / "pages", train.words.view()),
        pairs(name(s, "one", "pairs")), whole(name(s, "one", "all")),
        columns(name(s, "one", "all_columns")) {}

  void run(Path a, Path b) {
    Binary six(a), first(b);
    require(whole.size() == columns.size(), "Ballot lengths");
    size_t cursor = 0;
    std::vector<Ballot> votes;
    auto text = train.words.view();
    auto page = [&](Id p) { return pages.at(p); };
    Id requests = 0;
    for (Id row = 0; row < whole.size(); ++row) {
      auto &w = whole[row], &c = columns[row];
      Id i = w.pair.number;
      require(c.pair.number == i && pairs[cursor].number == i,
              "Misaligned inputs");
      bool use = w.moves() || c.moves();
      votes.clear();
      while (cursor < pairs.size() && pairs[cursor].number == i) {
        size_t start = cursor++;
        Id p = pairs[start].p;
        while (cursor < pairs.size() && pairs[cursor].number == i &&
               pairs[cursor].p == p)
          ++cursor;
        if (use)
          votes.push_back(
              nomination(text, pairs.view().subspan(start, cursor - start),
                         Filter::joined)
                  .ballot);
      }
      if (w.moves())
        six.add(confirm(text, w, votes, page));
      if (c.moves())
        first.add(confirm(text, c, votes, page));
      requests += use;
    }
    require(cursor == pairs.size(), "Extra aligned sites");
    first.close();
    six.close();
    std::cout << requests
              << " openings with at least one exchange between votes\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected root split whole column");
  Recount({argv[1], argv[2]}).run(argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
