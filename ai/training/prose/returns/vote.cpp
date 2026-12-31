// Count the same rows before and after marking positions of a return.
#include "vote.hpp"
#include <iostream>

using namespace returns;

struct Votes {
  Text train, target;
  File<Literal> original;
  File<Id> sites;
  File<Pair> input;
  Binary joined, columns, ends, all, all_columns, minimal, inherited;
  Votes(Source s, const std::string &kind, Path dest)
      : train(s.index()), target(s.target()),
        original(s.table("literal", kind)),
        sites(s.table("literal", kind + ".witnesses")),
        input(name(s, kind, "pairs")), joined(dest / "joined"),
        columns(dest / "columns"), ends(dest / "ends"), all(dest / "all"),
        all_columns(dest / "all_columns"), minimal(dest / "minimal"),
        inherited(dest / "inherited") {
    require(target.tokens() == original.size(), "Mismatched queries");
  }

  void run() {
    Span text = train.words.view();
    Choice common, both, extended, bare, winning;
    size_t at = 0, z = 0, openings = 0;
    for (Id row = 0; row < target.rows(); ++row) {
      Span line = target.row(row);
      for (Id cut = 1; cut <= line.size(); ++cut) {
        Id i = target.starts[row] + cut - row - 3;
        const auto &d = original[i];
        if (z == input.size() || input[z].number != i) {
          at += d.count();
          continue;
        }
        auto prompt = line.first(cut);
        ++openings;
        common.clear();
        both.clear();
        extended.clear();
        bare.clear();
        winning.clear();
        for (Id j = 0; j < d.count(); ++j) {
          Id p = sites[at++];
          size_t a = z;
          while (z < input.size() && input[z].number == i && input[z].p == p)
            ++z;
          Ballot b{};
          if (a != z) {
            auto group = input.view().subspan(a, z - a);
            auto n = nomination(text, group, Filter::joined);
            b = n.ballot;
            both.consider(text, n);
            extended.consider(text, nomination(text, group, Filter::ends));
            bare.consider(text, nomination(text, group, Filter::minimal));
          } else {
            b.pair = {i, p, 0, 0, 0, 0, 0, 0, uint8_t(horizon), 0};
            b.key = after(text, p);
          }
          if (p == d.whole)
            winning.add(text, b);
          common.add(text, b);
        }
        auto ordinary = common.choose(prompt, Voice::whole);
        auto sequential = common.choose(prompt, Voice::column);
        if (ordinary.literal != d.answer(text, false) ||
            sequential.literal != d.answer(text, true))
          throw std::runtime_error("Original ballot disagrees");
        all.add(ordinary);
        all_columns.add(sequential);
        joined.add(both.choose(prompt, Voice::whole));
        columns.add(both.choose(prompt, Voice::column));
        ends.add(extended.choose(prompt, Voice::whole));
        minimal.add(bare.choose(prompt, Voice::whole));
        inherited.add(winning.choose(prompt, Voice::whole));
      }
    }
    require(z == input.size() && at == sites.size(),
            "Incomplete ballot stream");
    for (auto file :
         {&all, &all_columns, &joined, &columns, &ends, &minimal, &inherited})
      file->close();
    std::cout << openings << " openings with at least one pair\n";
  }
};
int main(int argc, char **argv) try {
  require(argc == 5, "Expected root, split, kind, output directory");
  Votes({argv[1], argv[2]}, argv[3], argv[4]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
