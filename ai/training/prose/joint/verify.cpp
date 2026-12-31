// Repeat the live decisions without giving the live reader the row number,
// article, unknown-token spellings, next word, or length of the omitted text.
#include "live.hpp"
#include <cstring>
#include <iostream>

using namespace joint_writer;
namespace {
template <class T> bool same(T a, T b) {
  a.request = 0;
  b.request = 0;
  return std::memcmp(&a, &b, sizeof(T)) == 0;
}

struct Check {
  Source s;
  Text train, target;
  File<Id> counts, positions;
  File<Literal> one;
  File<Row> rare;
  File<gap::Answer> gaps;
  File<uint8_t> widths;
  Live live;
  Check(const Path &base, const Path &rows, const Path &search,
        std::string split)
      : s{base, split}, train(s.index()), target(s.target()),
        counts(s.index() / "counts"), positions(s.index() / "positions"),
        one(s.table("literal", "one")), rare(rows), gaps(search / "forecasts"),
        widths(search / "widths"),
        live(train.words.view(), counts.view(), positions.view()) {
    require(widths.size() == target.tokens() && one.size() == target.tokens(),
            "Inconsistent cuts");
  }
  void run(Id spacing) {
    Id cursor = 0, at = 0, n = 0, rn = 0, gn = 0;
    for (Id r = 0; r < target.rows(); ++r) {
      auto row = target.row(r);
      for (Id cut = 1; cut <= row.size(); ++cut) {
        Id i = target.starts[r] + cut - r - 3;
        Row a{};
        if (cursor < rare.size() && rare[cursor].request == i)
          a = rare[cursor++];
        gap::Answer b{i, widths[i]};
        if (at < gaps.size() && gaps[at].request == i)
          b = gaps[at++];
        if ((uint64_t(i) * 2654435761u % spacing) != 0)
          continue;
        auto q = row.first(cut);
        auto literal = one[i];
        auto observed = live.rare_evidence(q, literal.width);
        auto free = live.gap_evidence(q, literal.width);
        if (!same(a, observed) || !same(b, free))
          throw std::runtime_error("Ballot disagreement at " +
                                   std::to_string(i));
        for (bool whole : {false, true}) {
          auto pick = whole ? selected_six : selected_next;
          auto old = apply(a, literal)[pick.anchored];
          auto p = gap::choose(b, literal, whole)[pick.single_gap];
          auto newer = p ? p + 1 : 0;
          auto expect =
              combine(train.words.view(), old, newer, pick.order, whole);
          auto output = live.complete(q, literal.width, literal.first_votes,
                                      literal.votes, literal.flags, whole);
          if (expect != output)
            throw std::runtime_error("Live disagreement at " +
                                     std::to_string(i));
          rn += old != 0;
          gn += newer != 0;
        }
        ++n;
      }
    }
    require(cursor == rare.size() && at == gaps.size(),
            "Unexpected extra requests");
    std::cout << n << " prefixes, " << 2 * n << " choices, " << rn
              << " anchor and " << gn << " single-gap assignments\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 6, "Expected base rare_rows gap_folder split spacing");
  Id spacing = std::stoul(argv[5]);
  require(spacing, "Use positive spacing");
  Check(argv[1], argv[2], argv[3], argv[4]).run(spacing);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
