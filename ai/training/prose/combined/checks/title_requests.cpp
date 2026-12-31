// Obtain full exchange strings from the position ledgers before reading links.
#include "counts.hpp"
#include "donor.hpp"
#include <map>
#include <set>
namespace {
using namespace audit;
using Display = std::array<Id, 5>;

struct Lexicon {
  std::map<Display, Id> numbers;
  std::vector<Display> displays;
  std::set<Id> excluded;
  Id identify(Words x) {
    need(!x.empty() && x.size() <= 5, "Invalid display length");
    Display words{};
    std::ranges::copy(x, words.begin());
    auto [it, inserted] = numbers.try_emplace(words, displays.size() + 1);
    if (inserted)
      displays.push_back(words);
    return it->second;
  }
  void save(const Path &file) const {
    Write selected(file);
    selected.add(Id(displays.size()));
    selected.add(Id(excluded.size()));
    for (auto &x : displays)
      selected.add(x);
    for (Id page : excluded)
      selected.add(page);
    selected.finish();
  }
};

void run(const Paths &p) {
  Evidence records(p);
  Table<Id> text(p.training() / "text");
  Table<NovelReply> proposed(p.output / "novel");
  Lexicon selected;
  auto rows = output(p.output / "title_pairs.tsv");
  rows << "cut\trow\tpage\tdonor_"
          "page\tdonor\tsource\th\tw\tv\tx\ty\texact\teligible\tclear\n";
  for (auto &q : proposed.view()) {
    auto m = records.selected(q, text.view());
    check(m, q, records.prefix(q).last(3), records.article(q), text.view());
    auto starts = records.train_starts.view();
    auto donor_row =
        std::ranges::upper_bound(starts, m.donor) - starts.begin() - 1;
    Id page = records.train_pages[donor_row];
    selected.excluded.insert(page);
    Id x = selected.identify(m.x), y = selected.identify(m.y);
    bool eligible = q.n + q.row + 2 + 6 < records.starts[q.row + 1] - 1;
    need(x != y && (!q.exact || eligible), "Invalid proposed reference pair");
    rows << q.n << '\t' << q.row << '\t' << q.page << '\t' << page << '\t'
         << m.donor << '\t' << names[q.method] << '\t' << m.h << '\t'
         << m.x.size() << '\t' << m.y.size() << '\t' << x << '\t' << y << '\t'
         << +q.exact << '\t' << eligible << '\t' << +q.clear << '\n';
  }
  rows.close();
  selected.save(p.output / "title.requests");
  std::cout << proposed.size() << " proposals, " << selected.numbers.size()
            << " displays, " << selected.excluded.size()
            << " excluded training articles\n";
}
} // namespace
int main(int argc, char **argv) try {
  run(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
