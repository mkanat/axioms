// Use only the visible prefix, saved alignment ballot and training index.
// A singleton already names its site. Recover other complete electorates.
#include "transfer.hpp"
#include <iostream>

namespace {
using namespace placement;

struct Files {
  Binary evidence, issued;
  Id n = 0, changes = 0;
  Span text;
  Files(const Path &work, const std::string &mode, Span words)
      : evidence(work / mode), issued(work / (mode + ".replies")), text(words) {
  }
  void record(const std::optional<Record> &row) {
    if (!row)
      return;
    ++n;
    evidence.add(*row);
    if (row->accepted()) {
      ++changes;
      issued.add(Written{row->number, row->transferred(text)});
    }
  }
  void close(const char *name) {
    evidence.close();
    issued.close();
    std::cout << name << ' ' << n << " marked, " << changes
              << " different articles and Ys\n";
  }
};

void run(Source s, const Path &source, const Path &out) {
  Text train(s.index()), held(s.target());
  File<Id> counts(s.index() / "counts"), posts(s.index() / "positions"),
      pages(s.dir() / "train" / "pages");
  File<Literal> one(s.table("literal", "one"));
  File<gap::Answer> forecasts(source);
  require(one.size() == held.tokens() && pages.size() == train.rows(),
          "Wrong number of observations");
  auto words = train.words.view();
  Vote vote(words, counts.view());
  Election choices;
  gap::Access index(words, counts.view(), posts.view());
  gap::Search search(words);
  Files columns(out, "column", words), sixes(out, "whole", words);
  auto page = [&](Id p) { return pages[train.row_at(p)]; };
  Id row = 0, openings = 0, multiple = 0;
  uint64_t visited = 0;
  for (auto &x : forecasts.view()) {
    auto &a = x.choices[gap::joint];
    if (a.empty())
      continue;
    Id i = x.request;
    while (held.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id cut = i + row + 3 - held.starts[row];
    auto prompt = held.row(row).first(cut);
    ++openings;
    choices.clear();
    if (a.n == 1) {
      choices.sites.push_back({a.column, a.length, a.d});
    } else {
      // The original complete tally implies no longer alignment. The
      // maximal minimum width is at least as cheap as the smaller one.
      ++multiple;
      gap::Recent recent;
      Id m = std::min(gap::longest, a.length);
      for (Id k = cut - m; k < cut; ++k)
        recent.add(index.ending(prompt.first(k + 1)));
      auto bound = recent.project(m);
      if (bound.cost() > gap::capacity)
        throw std::runtime_error("Wider alignment exceeds original budget");
      visited += bound.cost();
      search.each(prompt, one[i].width, {m, bound}, [&](Site p) {
        if (p.length == a.length && p.d >= 2)
          choices.sites.push_back(p);
      });
    }
    auto result = vote.decide(i, prompt, a, choices, page);
    columns.record(result.column);
    sixes.record(result.whole);
    if (openings % 500000 == 0)
      std::cout << openings << " gaps\n" << std::flush;
  }
  std::cout << openings << " gaps, " << multiple << " with multiple votes, "
            << visited << " visits\n";
  columns.close("column");
  sixes.close("whole");
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split gap_forecasts work");
  run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
