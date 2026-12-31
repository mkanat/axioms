#include "screen.hpp"
#include <iostream>

using namespace revision;
namespace {
struct IssuedView {
  Id number, training = missing, old = missing, prefix = missing,
             shared = missing;
};
inline bool contains(Span words, Span pattern) {
  return std::search(words.begin(), words.end(), pattern.begin(),
                     pattern.end()) != words.end();
}
IssuedView screen(Id n, const Issued &ledger, const Exposure &check, Span old,
                  Span visible) {
  const auto &r = ledger.receipts[n].record;
  Span words = ledger.reply(n, marked);
  IssuedView item{n};
  if (words.back() && words.front() != missing) {
    item.training = !check.new_to_training(words);
    item.old = contains(old, words);
    item.prefix = contains(visible, words);
  }
  if (r.before < horizon) {
    Span tail = old.subspan(r.anchor);
    auto x = tail.first(std::min<size_t>(r.resume, tail.size()));
    std::vector<Id> y(visible.end() - r.gap, visible.end());
    y.insert(y.end(), words.begin(), words.begin() + r.before);
    require(!y.empty() && *std::ranges::min_element(y) && r.resume != missing,
            "Invalid proposal");
    item.shared = check.together(x, y);
  }
  return item;
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected training and question folders");
  Leads query(argv[2]);
  Path folder = Path(argv[2]) / "written";
  Exposure check(argv[1]);
  Issued ledger(folder);
  Binary outputs(folder / "issued6");
  Binary widths(folder / "widths"), rows(folder / "rows");
  Id n = 0, clean = 0, twice = 0;
  for (Id row = 0; row < query.current.rows(); ++row) {
    auto old = query.old.row(row), now = query.current.row(row);
    Page page{};
    // This broad check also covers older leads against the current
    // training set and current leads against older training pages.
    for (Id i = 1; i <= old.size(); ++i) {
      auto w = check.widths(old.first(i));
      page.past = std::max({page.past, w.old_train, w.current_train});
      if (page.past >= 32)
        break;
    }
    // Compare all non-overlapping earlier occurrences on this page.
    std::vector<Id> run(now.size() + 1);
    for (Id i = 1; i <= now.size(); ++i, ++n) {
      auto w = check.widths(now.first(i));
      page.current = std::max({page.current, w.old_train, w.current_train});
      for (Id j = i - 1; j; --j) {
        run[j] = now[i - 1] == now[j - 1] ? run[j - 1] + 1 : 0;
        w.earlier = std::max(w.earlier, std::min(run[j], i - j));
        // A join includes the final visible word. It may share that
        // single position with an earlier occurrence in the prefix.
        w.overlap_one = std::max(w.overlap_one, std::min(run[j], i - j + 1));
      }
      require(ledger.receipts[n].record.w == w.current_train,
              "Question and forecast indexing disagree");
      widths.add(w);
      if (ledger.receipts[n].record.flags & 1)
        outputs.add(screen(n, ledger, check, old, now.first(i)));
    }
    bool kept = page.current < std::min<size_t>(32, now.size());
    clean += kept;
    twice += kept && page.past < std::min<size_t>(32, old.size());
    rows.add(page);
    if ((row + 1) % 10000 == 0)
      std::cerr << row + 1 << " pages screened\n";
  }
  widths.close();
  rows.close();
  outputs.close();
  std::cout << n << " positions, " << clean << " current leads clear, " << twice
            << " both clear\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
