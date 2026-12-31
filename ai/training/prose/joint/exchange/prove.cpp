// Check the proposed six and every new displacement M(X,X) without
// consulting any withheld positions, even during the exposure check.
#include "proof.hpp"
#include <iostream>
#include <map>

namespace {
using namespace placement;
class Survey {
  Span text, offsets, positions;
  gap::Access index;
  using Distances = std::array<Id, gap::longest + horizon>;
  std::map<Id, Distances> questions;
  uint64_t pairs = 0, tuples = 0;

  Id six(const Reply &words) {
    if (!words.back())
      return missing;
    Span view(words);
    Id k = 0;
    Span sites;
    for (Id i = gap::depth; i <= horizon; ++i) {
      auto choice = index.ending(view.first(i))[gap::depth];
      if (!k || choice.size() < sites.size()) {
        k = i;
        sites = choice;
      }
    }
    for (Id p : sites) {
      ++tuples;
      if (p + 1 < k)
        continue;
      Id start = p + 1 - k;
      if (uint64_t(start) + horizon <= text.size() &&
          std::equal(words.begin(), words.end(), text.data() + start))
        return start;
    }
    return 0;
  }

public:
  Survey(Span raw, Span counts, Span posts)
      : text(raw), offsets(counts), positions(posts),
        index(raw, counts, posts) {}
  void ask(const File<Record> &records) {
    for (auto &a : records.view())
      if (a.accepted()) {
        auto &queries = questions[a.x];
        for (Id j = 0; j < horizon; ++j)
          if (a.mask & (1u << j))
            queries.at(a.d + j) = missing;
      }
  }
  void find_support() {
    for (auto &[x, row] : questions) {
      Id n = 0, through = 0;
      for (Id d = 1; d < row.size(); ++d)
        if (row[d]) {
          through = d;
          ++n;
          row[d] = 0;
        } else
          row[d] = missing;
      if (x >= offsets.size() - 1)
        continue;
      auto posts = positions.subspan(offsets[x], offsets[x + 1] - offsets[x]);
      for (Id p : posts) {
        ++pairs;
        for (Id j = 1; j <= through && text[p + j]; ++j)
          if (!row[j] && text[p + j] == x) {
            row[j] = p;
            --n;
          }
        if (!n)
          break;
      }
    }
  }
  void output(const File<Record> &records, const Path &dest) {
    Binary out(dest);
    for (auto &a : records.view()) {
      if (!a.accepted())
        continue;
      Proof q{a.number, six(a.transferred(text)), {}};
      auto &queries = questions.at(a.x);
      for (Id j = 0; j < horizon; ++j)
        if (a.mask & (1u << j)) {
          auto found = queries.at(a.d + j);
          if (found == missing)
            throw std::runtime_error("Missing distance");
          q.repeated[j] = found;
        }
      out.add(q);
    }
    out.close();
  }
  void report() const {
    std::cout << questions.size() << " recipients, " << pairs
              << " self-distance visits, " << tuples
              << " proposed six visits\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base work out");
  Path path = Source{argv[1], ""}.index(), work(argv[2]), out(argv[3]);
  File<Id> words(path / "text"), offsets(path / "counts"),
      sites(path / "positions");
  File<Record> first(work / "column"), sixes(work / "whole");
  Survey check(words.view(), offsets.view(), sites.view());
  check.ask(first);
  check.ask(sixes);
  check.find_support();
  check.output(first, out / "column.proof");
  check.output(sixes, out / "whole.proof");
  check.report();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
