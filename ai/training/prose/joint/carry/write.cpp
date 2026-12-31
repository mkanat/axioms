// Recover the original one-difference witnesses and carry their marked
// positions beyond the first return without another authored Mass.
#include "read.hpp"
#include <iostream>

namespace {
using namespace carry;
void run(Source s, const Path &original, const Path &out) {
  Text train(s.index()), held(s.target());
  File<Id> counts(s.index() / "counts"), posts(s.index() / "positions"),
      pages(s.dir() / "train" / "pages");
  File<Literal> one(s.table("literal", "one"));
  File<placement::Record> selected(original);
  auto words = train.words.view();
  gap::Access index(words, counts.view(), posts.view());
  gap::Search search(words);
  Construct build{words, {}};
  Binary rows(out / "rows"), sites(out / "witnesses");
  auto page = [&](Id p) { return pages[train.row_at(p)]; };
  Id row = 0, total = 0;
  uint64_t visits = 0, witnesses = 0;
  for (auto &a : selected.view()) {
    if (!a.accepted())
      continue;
    ++total;
    Id i = a.number;
    while (held.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id cut = i + row + 3 - held.starts[row];
    auto prompt = held.row(row).first(cut);
    gap::Recent recent;
    Id m = std::min(gap::longest, a.length);
    for (Id p = cut - m; p < cut; ++p)
      recent.add(index.ending(prompt.first(p + 1)));
    auto bound = recent.project(m);
    require(bound.cost() <= gap::capacity, "Bad original projection");
    visits += bound.cost();
    std::vector<gap::Site> eligible;
    search.each(prompt, one[i].width, {m, bound}, [&](gap::Site site) {
      if (site.length == a.length && site.d >= 2)
        eligible.push_back(site);
    });
    auto reply = build.issue(a, prompt, eligible, page);
    rows.add(reply);
    for (auto &b : build.ledger)
      sites.add(b);
    witnesses += build.ledger.size();
  }
  rows.close();
  sites.close();
  std::cout << total << " transfers, " << visits << " postings, " << witnesses
            << " sites after the first return\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split whole output");
  run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
