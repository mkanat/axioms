// Cross-check held-out opportunities with the full 2026 prose experiment.
// Its own vocabulary need not have the same ID order as the paired leads.
#include "counts.hpp"
#include "screen.hpp"
#include <iostream>
#include <map>
#include <numeric>

using namespace revision;
namespace {
enum Kind {
  one,
  one_col,
  three_text,
  three_col,
  paired_new,
  paired_new_col,
  base_full,
  base_full_col,
  adopted,
  adopted_col,
  trial,
  trial_col,
  kinds
};
constexpr std::array<std::string_view, kinds> labels{
    "one",     "one_col",     "three",     "three_col",
    "leads",   "leads_col",   "base_full", "base_full_col",
    "adopted", "adopted_col", "marked",    "marked_col"};

struct CountRow {
  Occasions opportunities;
  std::array<Totals, kinds> totals{};
  PairCount a, b;
  void add(Id p, const Reply &y, const std::array<Hit, kinds> &votes) {
    opportunities.observe(p, y);
    for (Id k = 0; k < kinds; ++k)
      totals[k].add(votes[k]);
    a.add(p, votes[adopted_col].first, votes[base_full_col].first, false);
    if (y.back())
      b.add(p, votes[adopted].six, votes[base_full].six, false);
  }
  void print(std::string_view title) {
    a.end_page();
    b.end_page();
    for (Id k = 0; k < kinds; ++k) {
      std::cout << title << '\t' << labels[k];
      opportunities.print(std::cout);
      totals[k].print(std::cout);
      std::cout << '\t' << a.wins << '\t' << a.losses << '\t' << a.up << '\t'
                << a.down << '\t' << b.wins << '\t' << b.losses << '\t' << b.up
                << '\t' << b.down << '\n';
    }
  }
};
struct Chosen {
  Id source, destination;
  auto operator<=>(const Chosen &) const = default;
};
struct Reader {
  Reply target;
  std::array<Hit, 4> matches{};
  bool clear{}, width{}, absent{}, letters{};
};

struct Compare {
  std::string split;
  Leads pairs;
  Issued local;
  File<Seen> widths;
  Text prose_text;
  File<Id> train;
  File<prose::Literal> first, third;
  File<Id> overlap, six, leads;
  std::vector<Id> to_external, to_local;
  std::map<std::string_view, CountRow> report;
  std::vector<Reader> ballots;

  Compare(const Path &folder, const Path &root)
      : split(folder.filename().string()), pairs(folder),
        local(folder / "written"), widths(folder / "written" / "widths"),
        prose_text(root / "prose" / split),
        train(root / "links" / "index" / "text"),
        first(root / "prose" / "literal" / (split + ".one")),
        third(root / "prose" / "literal" / (split + ".three")),
        overlap(root / "prose" / "overlap" / (split + ".rows")),
        six(root / "prose" / "overlap" / (split + ".six")),
        leads(folder / "written" / "external_rows"),
        to_external(
            std::filesystem::file_size(folder / "written" / "alphabetic")),
        to_local(
            std::filesystem::file_size(root / "prose" / split / "letters")),
        ballots(pairs.current.tokens()) {
    require(first.size() == prose_text.tokens() &&
                third.size() == first.size() && six.size() == first.size() &&
                overlap.size() == 2 * prose_text.rows() &&
                leads.size() == pairs.current.rows(),
            "Unexpected external file size");
  }
  void bind(Id x, Id y) {
    auto &p = to_external.at(x);
    auto &q = to_local.at(y);
    if (!x || !y || (p && p != y) || (q && q != x))
      throw std::runtime_error("Different visible texts");
    p = y;
    q = x;
  }
  void ordered(const Path &folder) {
    // Traverse the larger files in their own orders. Resolve each indicated
    // donor once per question without repeatedly paging the entire archive in.
    std::vector<Id> order(leads.size());
    std::iota(order.begin(), order.end(), 0);
    std::ranges::sort(order, {}, [&](Id i) { return leads[i]; });
    std::vector<Chosen> points;
    points.reserve(4 * size_t(pairs.current.tokens()));
    for (Id row : order) {
      Id index = leads[row];
      Span a = pairs.current.row(row), b = prose_text.row(index);
      require(a.size() == b.size(), "Different paragraph lengths");
      bool clean = !overlap[2 * index] && !overlap[2 * index + 1];
      for (Id cut = 1; cut <= a.size(); ++cut) {
        bind(a[cut - 1], b[cut - 1]);
        Id n = pairs.current.starts[row] + cut - row - 3;
        Id m = prose_text.starts[index] + cut - index - 3;
        Reader &r = ballots.at(n);
        r.target = take(b, cut);
        r.clear = clean;
        r.width = first[m].width;
        r.absent = !six[m];
        points.push_back({first[m].whole, 4 * n + one});
        points.push_back({first[m].column, 4 * n + one_col});
        points.push_back({third[m].whole, 4 * n + three_text});
        points.push_back({third[m].column, 4 * n + three_col});
      }
    }
    require(points.size() == 4 * ballots.size(), "Incomplete external table");
    std::ranges::sort(points);
    for (auto [site, id] : points) {
      Reader &r = ballots.at(id / 4);
      r.matches.at(id % 4) = match(prose::after(train.view(), site), r.target);
    }
    File<std::array<Id, 7>> checks(folder / "written" / "letter_checks");
    for (auto [n, k, issued, amount, old, prefix, exposed] : checks.view())
      if (k == 6 && !issued && !exposed) {
        require(amount >= 10 && !old && !prefix, "Invalid spelling screen");
        ballots.at(n).letters = true;
      }
  }
  void measure() {
    Id n = 0;
    for (Id row = 0; row < pairs.current.rows(); ++row) {
      Span a = pairs.current.row(row);
      bool changed = false, selected = false;
      for (Id cut = 1; cut <= a.size(); ++cut, ++n) {
        auto &read = ballots.at(n);
        bool clean = read.clear;
        auto x = take(a, cut);
        auto &r = local.receipts[n].record;
        std::array<Hit, kinds> hits{};
        std::ranges::copy(read.matches, hits.begin());
        hits[paired_new] = match(local.reply(n, literal), x);
        hits[paired_new_col] = match(local.reply(n, columns), x);
        hits[trial] = match(local.reply(n, marked), x);
        hits[trial_col] = match(local.reply(n, marked_col), x);
        bool old = r.old_width || !read.width;
        hits[base_full] = old ? match(local.reply(n, base), x) : hits[one];
        hits[base_full_col] =
            old ? match(local.reply(n, base_col), x) : hits[one_col];
        bool issued = r.flags & 1;
        hits[adopted] = issued ? hits[trial] : hits[base_full];
        hits[adopted_col] = issued ? hits[trial_col] : hits[base_full_col];
        auto add = [&](std::string_view key) { report[key].add(row, x, hits); };
        add("all");
        if (clean)
          add("clear");
        if (r.state) {
          add("visible");
          if (!changed)
            add("first_visible");
          changed = true;
        }
        if (!issued)
          continue;
        add("offered");
        if (!selected)
          add("first_offer");
        selected = true;
        if (clean)
          add("offered_clear");
        if (x.back() && read.absent) {
          add("unseen_target");
          if (widths[n + horizon].fresh(horizon) &&
              local.receipts[n + horizon].record.old_width < horizon) {
            add("unseen_everywhere");
            if (read.letters)
              add("unseen_everywhere_letters");
          }
        }
      }
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected questions and base corpus folders");
  Compare scan(argv[1], argv[2]);
  scan.ordered(argv[1]);
  scan.measure();
  std::cout << "group\trule\tpages\tn\tn2\tn3\tn6\tissued\tfirst\ttwo\tthree\ts"
               "ix\tfull"
            << "\twin1\tlose1\tup1\tdown1\twin6\tlose6\tup6\tdown6\n";
  for (auto &[k, v] : scan.report)
    v.print(k);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
