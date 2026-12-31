// Recover the witnessed assignments after all placement flags are saved.
#include "assign.hpp"
#include <sstream>

using namespace movement;
namespace {
using Result = std::array<Id, rules>; // loss=0, tie=1, win=2
struct Summary {
  Id n = 0;
  std::array<std::array<Id, 3>, rules> counts{};
  std::array<std::array<Id, 9>, rules> changes{};
  std::array<Id, 9> sequential{};
  std::array<Id, 9> last{};
  void add(const Result &r) {
    ++n;
    for (Id i = 0; i < rules; ++i) {
      counts[i][r[i]]++;
      changes[i][r[i] * 3 + r[three]]++;
    }
    sequential[r[one] * 3 + r[two]]++;
    last[r[one_unpaired] * 3 + r[unpaired]]++;
  }
  void emit(const std::string &group, int d, std::ostream &rows,
            std::ostream &shifts) const {
    auto movement = [&](Id before, Id after, const std::array<Id, 9> &v) {
      shifts << group << '\t' << d << '\t' << rules_text[before] << '\t'
             << rules_text[after] << '\t' << n;
      for (Id j : v)
        shifts << '\t' << j;
      shifts << '\n';
    };
    for (Id i = 0; i < rules; ++i) {
      auto [loss, tie, win] = counts[i];
      rows << group << '\t' << d << '\t' << rules_text[i] << '\t' << n << '\t'
           << win << '\t' << tie << '\t' << loss << '\t' << win * 2 + tie
           << '\n';
      if (i != three)
        movement(i, three, changes[i]);
    }
    movement(one, two, sequential);
    movement(one_unpaired, unpaired, last);
  }
};
struct Page {
  bool clean = false, clear = false;
};
struct Group {
  Id n = 0;
  int edge = 0, extra = 0;
  void add(const Result &r) {
    n++;
    edge += int(r[three]) - 1;
    extra += int(r[three]) - int(r[one]);
  }
};
struct Tally {
  Rows prompts;
  std::vector<Page> pages;
  std::map<std::pair<std::string, int>, Summary> totals;
  std::array<std::map<Phrase, Group>, 8> origins;
  std::array<std::map<Id, Group>, 8> articles;
  explicit Tally(const Path &dir)
      : prompts(dir / "given"), pages(prompts.pages()) {
    std::ifstream labels(dir / "pages.tsv");
    std::string line;
    std::getline(labels, line);
    Id n = 0;
    while (std::getline(labels, line)) {
      std::istringstream reader(line);
      Id i, length, clean, short_only;
      require(bool(reader >> i >> length >> clean >> short_only) && i == n++ &&
                  prompts.row(i).size() == length,
              "invalid page screens");
      pages.at(i) = {bool(clean), bool(clean && short_only)};
    }
    require(n == prompts.pages(), "missing screens");
  }
  void check(const Question &q, const Solution &s, const Assignment &a) {
    int d = signed_distance(q.offset);
    Result r{};
    for (Id i = 0; i < rules; ++i) {
      int margin = a.difference(i) * (s.exchange ? -1 : 1);
      r[i] = margin > 0 ? 2 : margin == 0 ? 1 : 0;
    }
    auto add = [&](std::string group) {
      totals[{group, d}].add(r);
      totals[{group, 0}].add(r);
    };
    bool clean = true, clear = true, distinct_y = true, distinct_page = true;
    auto &by_y = origins.at(q.offset);
    auto &by_page = articles.at(q.offset);
    for (Id k : {0, 1}) {
      Id p = s.position[k];
      auto y = trim(q.y[k]);
      require(std::ranges::equal(
                  Text(prompts.text).subspan(p + 1 - y.size(), y.size()), y),
              "incorrect origin");
      Id z = 0;
      visit(prompts, p, y.size(), 3, [&](Id offset, Id value) {
        if (offset == q.offset)
          z = value;
      });
      require(z && q.z.at(k ^ s.exchange) == z, "incorrect assignment");
      Id page = prompts.page(p);
      clean &= pages.at(page).clean;
      clear &= pages.at(page).clear;
      distinct_y &= !by_y.contains(q.y[k]);
      distinct_page &= !by_page.contains(page);
      by_y[q.y[k]].add(r);
      by_page[page].add(r);
    }
    add("all");
    if (clean)
      add("clean");
    if (clear)
      add("clear");
    if (distinct_y)
      add("first_Y");
    if (distinct_page)
      add("first_page");
    if (!a.overlap)
      add("disjoint");
    if (a.direct == 3)
      add("both_first");
    else
      add("later_origin");
    if (!a.direct)
      add("both_later");
    if (trim(q.y[0]).size() == 1)
      add("single");
    else
      add("collection");
  }
  void save(const Path &dir) {
    std::ofstream positions(dir / "positions.tsv"),
        moves(dir / "transitions.tsv"), weight(dir / "influence.tsv");
    for (auto p : {&positions, &moves, &weight})
      p->exceptions(std::ios::badbit | std::ios::failbit);
    positions << "subset\toffset\tmethod\tn\twin\ttie\tloss\ttwice\n";
    moves << "subset\toffset\tbefore\tafter\tn\tll\tlt\tlw\ttl\ttt\ttw\twl\twt"
             "\tww\n";
    weight << "offset\tkind\torigin\tcount\tedge\textra\n";
    for (auto &[key, t] : totals)
      t.emit(key.first, key.second, positions, moves);
    for (Id i = 0; i < 8; ++i) {
      for (auto &[y, g] : origins[i]) {
        weight << signed_distance(i) << "\tY\t" << y[0] << ',' << y[1] << ','
               << y[2] << '\t' << g.n << '\t' << g.edge << '\t' << g.extra
               << '\n';
      }
      for (auto &[article, g] : articles[i]) {
        weight << signed_distance(i) << "\tpage\t" << article << '\t' << g.n
               << '\t' << g.edge << '\t' << g.extra << '\n';
      }
    }
    positions.close();
    moves.close();
    weight.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, folder, edition");
  Path dir(argv[2]);
  Tally tally(dir);
  auto questions = read<Question>(dir / "questions");
  auto solutions = read<Solution>(dir / "solutions");
  auto replies = read<Assignment>(dir / "choices");
  require(questions.size() == solutions.size() &&
              solutions.size() == replies.size(),
          "incomplete choices");
  for (Id i = 0; i < questions.size(); ++i)
    tally.check(questions[i], solutions[i], replies[i]);
  tally.save(dir);
  std::cout << questions.size() << " checked assignment pairs\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
