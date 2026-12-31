// The full repeated-origin proposals precede any matching of later words.
// For a generated start, the inserted positions come only from the
// original transfer, up to and including its first return.
#include "../recur/record.hpp"
#include "collect.hpp"
#include <iostream>

namespace {
using namespace linked_positions;
constexpr Id sampled = 1, unknown = 2, generated = 4;
bool choose(Id page) { return !(page * 11400714819323198485ULL >> 58); }

struct Screen {
  Id n = 0, possible = 0, examined = 0, actual = 0, extra = 0;
  uint64_t visits = 0;
  void add(const Alignment &a) {
    n++;
    possible += a.nearest != 0;
    examined += a.minimum != 0;
    actual += a.length != 0;
    extra += !a.candidates[different].empty();
    visits += a.visits;
  }
};

void run(Source s, const Path &forecasts, const Path &drafts, bool pilot,
         const Path &dest) {
  File<gap::Answer> gaps(forecasts);
  File<reapply::Transcript> passages(drafts);
  File<Literal> one(s.table("literal", "one"));
  File<Id> pages(s.target() / "pages"), starts(s.index() / "starts"),
      articles(s.dir() / "train" / "pages");
  Text target(s.target());
  reapply::Reader reader(s.root);
  Search search(reader.words(), reader.counts(), reader.positions());
  auto page = [&](Id p) {
    auto list = starts.view();
    return articles[std::upper_bound(list.begin(), list.end(), p) -
                    list.begin() - 1];
  };
  std::array<Screen, 3> stats{};
  Binary out(dest);
  auto write = [&](Id i, Id extra, Id categories, Span prompt, Literal a,
                   gap::Decision last) {
    auto found = search.count(prompt, a.width, page);
    for (Id k = 0; k < stats.size(); ++k)
      if ((categories >> k) & 1u)
        stats[k].add(found);
    out.add(Record{i, extra, categories, prompt.back(), a, last, found});
  };

  size_t position = 0, at = 0;
  std::vector<Id> added;
  for (Id row = 0; row < target.rows(); ++row) {
    bool keep = pilot || choose(pages[row]);
    auto words = target.row(row);
    for (Id cut = 1; cut <= words.size(); ++cut) {
      Id i = target.starts[row] + cut - row - 3;
      Id categories = (keep ? sampled : 0) | (!one[i].width ? unknown : 0);
      if (categories) {
        while (position < gaps.size() && gaps[position].request < i)
          ++position;
        gap::Decision last{};
        if (position < gaps.size() && gaps[position].request == i)
          last = gaps[position].choices[gap::final];
        write(i, 0, categories, words.first(cut), one[i], last);
      }
      if (at == passages.size() || passages[at].number != i)
        continue;
      auto &record = passages[at++];
      if (!(record.groups & 2))
        continue;
      auto &reply = record.direct[reapply::move_whole];
      Id extra = std::countr_zero(record.mask) + 1;
      if (extra > horizon || reply[extra - 1] != record.x)
        throw std::runtime_error("Earlier first return missing");
      added.assign(words.begin(), words.begin() + cut);
      added.insert(added.end(), reply.begin(), reply.begin() + extra);
      auto current = reader.ask(added);
      write(i, extra, generated, added, current.one,
            search.last(added, current.one.width));
    }
  }
  require(at == passages.size(), "Extra starts");
  out.close();
  std::cout << "population\tn\tprevious\tsearched\tlinked\tother\tvisits\n";
  for (Id k = 0; k < stats.size(); ++k) {
    auto &c = stats[k];
    std::cout << std::array{"sample", "unknown", "generated"}[k] << '\t' << c.n
              << '\t' << c.possible << '\t' << c.examined << '\t' << c.actual
              << '\t' << c.extra << '\t' << c.visits << '\n';
  }
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 7, "Expected base split forecasts drafts pilot ledger");
  run({argv[1], argv[2]}, argv[3], argv[4], bool(std::stoul(argv[5])), argv[6]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
