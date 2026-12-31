// Read saved alignment widths before comparing with any withheld answer.
// Record only training witnesses and positions. Article screens come later.
#include "interval.hpp"
#include <iostream>

namespace {
using namespace spacing;
void run(Source s, const Path &gapfile, const Path &directory,
         const Path &out) {
  Text train(s.index()), target(s.target());
  File<Id> counts(s.index() / "counts"), positions(s.index() / "positions"),
      pages(s.dir() / "train" / "pages");
  File<Literal> one(s.table("literal", "one"));
  File<gap::Answer> original(gapfile);
  File<Record> rows(directory / "rows");
  File<gap::Site> posts(directory / "sites");
  Binary issued(out / "intervals");
  auto page = [&](Id p) { return pages[train.row_at(p)]; };
  auto words = train.words.view();
  gap::Access index(words, counts.view(), positions.view());
  Id at = 0, row = 0, cursor = 0, offers = 0, higher = 0, same = 0;
  for (auto &a : rows.view()) {
    Id i = a.number;
    auto first = at + a.choices[replace].n;
    auto after = first + a.choices[prompt_longer].n;
    at += a.observations;
    auto &r = a.choices[shift];
    if (!r.n)
      continue;
    ++offers;
    while (cursor < original.size() && original[cursor].request < i)
      ++cursor;
    Id old = 0;
    if (cursor < original.size() && original[cursor].request == i)
      old = original[cursor].choices[gap::joint].depth();
    Id change = a.choices[replace].depth();
    require(!change || one[i].width == 31 || change == old,
            "Longer original replacement");
    Transfer result{i,
                    old,
                    change,
                    r.depth(),
                    Id(bool(approve(a, one[i], shift, false))),
                    Id(bool(approve(a, one[i], shift, true)))};
    higher += result.fixed > result.prior();
    same += result.fixed == result.prior();
    while (target.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id cut = i + row + 3 - target.starts[row];
    auto prompt = target.row(row).first(cut);
    for (Id j = 0; j < 2; ++j) {
      Id p = j ? r.whole : r.column;
      auto &answer = result.offer[j];
      for (auto way : {prompt_longer, source_longer}) {
        auto &c = a.choices[way];
        if (c.depth() != result.fixed)
          continue;
        auto source =
            posts.view().subspan(way == prompt_longer ? first : after, c.n);
        auto it = std::ranges::lower_bound(source, p, {}, &gap::Site::p);
        if (it == source.end() || it->p != p)
          continue;
        answer = inspect(prompt, words, *it, way, index, page);
        break;
      }
      require(answer.p == p, "Missing contributing site");
    }
    issued.add(result);
  }
  issued.close();
  require(at == posts.size(), "Extra sites");
  std::cout << offers << " offers, " << higher << " higher K and " << same
            << " tied\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 6, "Expected base split forecasts source output");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
