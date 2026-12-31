// Inspect the recorded constructions. The writer never receives the target
// after the cut.
#include "construct.hpp"
#include <sstream>
using namespace movement;
namespace {
struct Metric {
  Id next = 0, exact = 0, six = 0, matched = 0, full = 0, new_six = 0,
     new_correct = 0;
};
using Measures = std::array<Metric, trials>;
struct Count {
  Id next = 0, exact = 0, six = 0, matched = 0, full = 0, new_six = 0,
     new_correct = 0;
  Id changed = 0, gain = 0, loss = 0, move = 0, six_gain = 0, six_loss = 0,
     pages = 0, helped = 0, hurt = 0;
  int margin = 0;
  bool affected = false;
  void add(const Construction &c, const Measures &h, Id method, Id basis) {
    auto &a = h[method], &b = h[basis];
    next += a.next;
    exact += a.exact;
    six += a.six;
    matched += a.matched;
    full += a.full;
    new_six += a.new_six;
    new_correct += a.new_correct;
    bool different = c.replies[method][0] != c.replies[basis][0];
    changed += different;
    affected |= different;
    gain += a.next > b.next;
    loss += a.next < b.next;
    move += c.replies[method] != c.replies[basis];
    six_gain += a.six > b.six;
    six_loss += a.six < b.six;
    margin += int(a.next) - int(b.next);
  }
  void close() {
    helped += margin > 0;
    hurt += margin < 0;
    pages += affected;
    affected = false;
    margin = 0;
  }
};
constexpr std::array<Pair, 14> comparisons{
    Pair{terminal, repeated},    Pair{nearest, terminal},
    Pair{columns, terminal},     Pair{columns, nearest},
    Pair{columns, reverse_sign}, Pair{columns, further},
    Pair{round1, columns},       Pair{round2, round1},
    Pair{round3, columns},       Pair{round3, round1},
    Pair{round3, round2},        Pair{round3, wrong_sign},
    Pair{round3, skipping},      Pair{round3, rotating}};
struct Totals {
  Id n = 0, pages = 0, real = 0;
  bool active = false;
  std::array<Count, trials> literal{};
  std::array<Count, comparisons.size()> extra{};
  void add(const Construction &c, const Measures &h, const Reply &target) {
    ++n;
    real += target.back() != 0;
    active = true;
    for (Id j = 0; j < trials; ++j)
      literal[j].add(c, h, j, copying);
    for (Id j = 0; j < comparisons.size(); ++j)
      extra[j].add(c, h, comparisons[j][0], comparisons[j][1]);
  }
  void close() {
    pages += active;
    active = false;
    for (auto &row : literal)
      row.close();
    for (auto &row : extra)
      row.close();
  }
  void emit(std::ostream &o, const std::string &subset) const {
    auto show = [&](Id method, Id base, const Count &a) {
      o << subset << '\t' << trial_names[method] << '\t' << trial_names[base];
      for (Id x : {n, pages, real, a.next, a.exact, a.six, a.matched, a.full,
                   a.new_six, a.new_correct, a.changed, a.gain, a.loss, a.move,
                   a.six_gain, a.six_loss, a.pages, a.helped, a.hurt})
        o << '\t' << x;
      o << '\n';
    };
    for (Id i = 0; i < trials; ++i)
      show(i, copying, literal[i]);
    for (Id j = 0; j < comparisons.size(); ++j)
      show(comparisons[j][0], comparisons[j][1], extra[j]);
  }
};
Metric judge(const Reply &answer, const Reply &actual, const Sources &d) {
  Id matching = 0;
  for (Id j = 0; j < limit; ++j) {
    if (!actual[j] || actual[j] != answer[j])
      break;
    ++matching;
  }
  bool full = answer.back() != 0;
  bool novel = full && d.local.ending(answer).width < limit &&
               d.other.ending(answer).width < limit;
  bool exact = answer == actual;
  return {answer.front() == actual.front(),
          exact,
          exact && full,
          matching,
          full,
          novel,
          novel && exact};
}
struct Inspect {
  const Sources &data;
  const Rows &evaluation;
  std::map<std::string, Totals> groups;
  std::ofstream cases;
  Inspect(const Sources &d, const Rows &e, const Path &dir)
      : data(d), evaluation(e), cases(dir / "construction_cases.tsv") {
    cases.exceptions(std::ios::badbit | std::ios::failbit);
    cases << "page\tcut\tW\ttied\tavailable\tliteral_best\tjoint_"
             "best\tlast\tcolumns_minus_terminal\tthird_minus_columns\tthird_"
             "minus_first\tnovel\tcorrect\n";
  }
  void check(const Construction &c, Id page, bool clear, bool first) {
    auto target = evaluation.after(c.at);
    Measures h{};
    for (Id i = 0; i < trials; ++i) {
      Id j = 0;
      while (j < i && c.replies[i] != c.replies[j])
        ++j;
      h[i] = j == i ? judge(c.replies[i], target, data) : h[j];
    }
    require(!h[copying].new_six, "unseen literal answer");
    auto add = [&](const std::string &key) { groups[key].add(c, h, target); };
    add("eligible");
    if (clear)
      add("clear");
    if (first)
      add("first_page");
    if (c.available)
      add("origins");
    if (c.available == 4)
      add("four");
    if (c.available >= 2 && c.literal_best == c.available)
      add("all_met");
    if (c.available >= 2 && c.literal_best < c.available &&
        c.joint_best == c.available)
      add("restored");
    if (target.back())
      add("six_real");
    cases << page << '\t' << c.at + 1 - evaluation.starts[page] << '\t'
          << c.width << '\t' << c.eligible << '\t' << c.available << '\t'
          << c.literal_best << '\t' << c.joint_best << '\t'
          << evaluation.text.at(c.at) << '\t'
          << int(h[columns].next) - int(h[terminal].next) << '\t'
          << int(h[round3].next) - int(h[columns].next) << '\t'
          << int(h[round3].next) - int(h[round1].next) << '\t'
          << h[round3].new_six << '\t' << h[round3].new_correct << '\n';
  }
  void run(const Path &dir) {
    auto samples = read<Construction>(dir / "constructed");
    std::ifstream pages(dir / "pages.tsv");
    std::string line;
    std::getline(pages, line);
    Id j = 0;
    for (Id page = 0; page < evaluation.pages(); ++page) {
      std::getline(pages, line);
      Id row, n, clean, short_only;
      std::istringstream fields(line);
      require(bool(fields >> row >> n >> clean >> short_only) && row == page &&
                  n == evaluation.row(page).size(),
              "incorrect screen");
      Id first = j;
      while (j < samples.size() &&
             samples[j].at < evaluation.starts[page] + n) {
        require(samples[j].at >= evaluation.starts[page],
                "incorrect question order");
        check(samples[j], page, clean && short_only, j == first);
        ++j;
      }
      for (auto &[_, entry] : groups)
        entry.close();
    }
    require(j == samples.size(), "missing pages");
    cases.close();
    std::ofstream output(dir / "construction.tsv");
    output.exceptions(std::ios::badbit | std::ios::failbit);
    output << "subset\tmethod\tbase\tn\tpages\tsix_"
              "real\tnext\texact\tsix\tmatched\tfull\tnew_six\tnew_"
              "correct\tchanged\tgain\tloss\tmoves\tsix_gain\tsix_"
              "loss\tchanged_pages\thelped\thurt\n";
    for (auto &[key, totals] : groups)
      totals.emit(output, key);
    output.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, prompts and edition");
  Path dir(argv[2]);
  Sources data(argv[1], argv[3]);
  Rows prompts(dir / "given");
  Inspect reader(data, prompts, dir);
  reader.run(dir);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
