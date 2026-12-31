// Postcalibration test of the added evidence when Y's own positions tie.
#include "assign.hpp"
#include <sstream>

using namespace movement;
namespace {
using Outcomes = std::array<int, rules>;
struct Score {
  Id win = 0, tie = 0, loss = 0, negative = 0, positive = 0;
  void add(int a, int before) {
    win += a > 0;
    tie += !a;
    loss += a < 0;
    positive += a > before;
    negative += a < before;
  }
  void emit(std::ostream &out, const std::string &key, int sign,
            std::string_view method, std::string_view order) const {
    out << key << '\t' << sign << '\t' << order << '\t' << method << '\t'
        << win + tie + loss << '\t' << win << '\t' << tie << '\t' << loss
        << '\t' << positive << '\t' << negative << '\n';
  }
};
struct Summary {
  std::array<Score, rules> y_first, x_first;
  Score base;
  void add(const Outcomes &r) {
    int y = r[y_anywhere];
    base.add(y, y);
    for (Id j = 0; j < rules; ++j) {
      y_first[j].add(y ? y : r[j], y);
      x_first[j].add(r[j] ? r[j] : y, y);
    }
  }
  void emit(std::ostream &out, const std::string &key, int sign) const {
    base.emit(out, key, sign, "Y_any", "Y");
    for (Id j = 0; j < rules; ++j) {
      y_first[j].emit(out, key, sign, rules_text[j], "Y_then_X");
      x_first[j].emit(out, key, sign, rules_text[j], "X_then_Y");
    }
  }
};
struct Influence {
  Id questions = 0, wins = 0, losses = 0;
  int extra = 0;
  void add(const Outcomes &r) {
    ++questions;
    if (r[y_anywhere])
      return;
    wins += r[three] > 0;
    losses += r[three] < 0;
    extra += r[three] - r[one];
  }
  void emit(std::ostream &o, Id off, const std::string &kind,
            const std::string &key) const {
    o << signed_distance(off) << '\t' << kind << '\t' << key << '\t'
      << questions << '\t' << wins << '\t' << losses << '\t' << extra << '\n';
  }
};

struct Inspect {
  std::map<std::pair<int, std::string>, Summary> table;
  std::array<std::map<Phrase, Influence>, 8> origins;
  std::array<std::map<Id, Influence>, 8> pages;
  Rows prompts;
  std::vector<bool> clear;
  explicit Inspect(const Path &dir)
      : prompts(dir / "given"), clear(prompts.pages()) {
    std::ifstream file(dir / "pages.tsv");
    std::string line;
    std::getline(file, line);
    for (Id page = 0; page < prompts.pages(); ++page) {
      std::getline(file, line);
      std::istringstream fields(line);
      Id i, n, ok, short_only;
      require(bool(fields >> i >> n >> ok >> short_only) && i == page &&
                  n == prompts.row(i).size(),
              "invalid page");
      clear[i] = ok && short_only;
    }
  }
  void replay(const Question &q, const Solution &s, const Assignment &a) {
    Outcomes r{};
    for (Id i = 0; i < rules; ++i) {
      int gap = (s.exchange ? -1 : 1) * a.difference(i);
      r[i] = (gap > 0) - (gap < 0);
    }
    auto add = [&](const std::string &group) {
      table[{signed_distance(q.offset), group}].add(r);
      table[{0, group}].add(r);
    };
    bool fresh_y = true, fresh_pages = true, no_y = true, clean = true;
    for (Id i = 0; i < 2; ++i) {
      Id page = prompts.page(s.position[i]);
      auto &by_y = origins.at(q.offset)[q.y[i]];
      auto &by_page = pages.at(q.offset)[page];
      clean &= clear[page];
      fresh_y &= !by_y.questions;
      fresh_pages &= !by_page.questions;
      by_y.add(r);
      by_page.add(r);
      no_y &= !((a.flags[i][0] | a.flags[i][1]) & bit(y_anywhere));
    }
    add("all");
    if (fresh_y)
      add("first_Y");
    if (fresh_pages)
      add("first_page");
    if (clean)
      add("clear");
    if (no_y)
      add("none_Y");
    if (!r[y_anywhere])
      add("tie_Y");
    if (a.direct == 3)
      add("both_first");
    else
      add("later_origin");
  }
  void save(const Path &dir) {
    std::ofstream out(dir / "joint.tsv"), sources(dir / "concentration.tsv");
    out.exceptions(std::ios::badbit | std::ios::failbit);
    sources.exceptions(std::ios::badbit | std::ios::failbit);
    out << "subset\toffset\torder\tmethod\tn\twin\ttie\tloss\timproved\tworse"
           "\n";
    for (auto &[key, t] : table)
      t.emit(out, key.second, key.first);
    out.close();
    sources << "offset\tkind\tkey\tn\twin\tloss\textra\n";
    for (Id i = 0; i < 8; ++i) {
      for (auto &[y, g] : origins[i]) {
        auto k = std::to_string(y[0]) + "," + std::to_string(y[1]) + "," +
                 std::to_string(y[2]);
        g.emit(sources, i, "Y", k);
      }
      for (auto &[page, g] : pages[i])
        g.emit(sources, i, "page", std::to_string(page));
    }
    sources.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 2, "expected placements folder");
  Path dir(argv[1]);
  Inspect inspect(dir);
  auto questions = read<Question>(dir / "questions");
  auto solutions = read<Solution>(dir / "solutions");
  auto replies = read<Assignment>(dir / "choices");
  require(questions.size() == solutions.size() &&
              solutions.size() == replies.size(),
          "incomplete placements");
  for (Id j = 0; j < questions.size(); ++j)
    inspect.replay(questions[j], solutions[j], replies[j]);
  inspect.save(dir);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
