// Run only after the replay and its official counterpart have been sealed.
#include "outcomes.hpp"
namespace {
using namespace audit;
enum Trial {
  first,
  two,
  three,
  whole,
  through,
  early,
  automatic_end,
  ordinary,
  trials
};
constexpr std::array task{"next",    "two",   "three",    "six",
                          "through", "short", "terminal", "ordinary"};

struct Output {
  Id cuts = 0, none = 0, stop = 0, full = 0, shorter = 0, eligible = 0,
     not_end = 0;
  void offered(const Six &a, const Open &q) {
    ++cuts;
    none += a == blank;
    stop += !a[0];
    if (a != blank && a[5]) {
      ++full;
      eligible += q.available;
    }
    shorter += a != blank && a[0] && !a[5];
    not_end += a != blank && a[0] && q.left;
  }
  void row(std::ostream &out, std::string_view ballot, Id i) {
    need(cuts == none + stop + full + shorter, "Missing offer");
    out << ballot << '\t' << labels[i] << '\t' << cuts << '\t' << none << '\t'
        << stop << '\t' << shorter << '\t' << full << '\t' << eligible << '\t'
        << not_end << '\n';
  }
};

struct Study {
  bool six;
  Ledger expected, received, better, direct, rival;
  Panels<trials> reports{};
  std::array<Challenges, 3> ties{};
  std::array<Output, methods> outputs{};
  Id count = 0;
  explicit Study(const Paths &p, bool full)
      : six(full), expected(p.output / (six ? "replay.six" : "replay.next")),
        received(p.file("combined", six ? "six" : "next")),
        better(p.strong(six)),
        direct(p.file("history", six ? "sixchange" : "change")),
        rival(p.output / (six ? "runner.six" : "runner.next")) {}
  void add(const Facts &f, const Open &q, const Route &r, Exposure &facts) {
    auto &literal = f.data.one_record[q.n];
    Id origin = literal[six ? 3 : 5], limit = f.data.limit();
    if (origin)
      need(f.data.train[origin] == f.data.text[q.p], "Wrong literal origin");
    Six one_answer = after(f.data.train.view(), origin);
    Answers a{one_answer, better.resolve(q.n, limit, one_answer),
              direct.resolve(q.n, limit, one_answer),
              expected.resolve(q.n, limit, one_answer)};
    need(a[combined] == received.resolve(q.n, limit, one_answer),
         "Primary reply differs from reconstruction");
    need((r.source == one && a[combined] == a[original]) ||
             (r.source == strong && a[combined] == a[best]) ||
             (r.source > strong && (r.eligible & (1u << r.source)) &&
              a[best][0]),
         "Inconsistent priority");
    ++count;
    for (Id k = 0; k < methods; ++k)
      outputs[k].offered(a[k], q);
    Scores one_score(1, a, q.truth), all(6, a, q.truth);
    reports[first].add(q.page, one_score);
    reports[through].add(q.page, all);
    reports[q.left ? ordinary : automatic_end].add(q.page, one_score);
    reports[q.available ? whole : early].add(q.page, all);
    if (q.left >= 2)
      reports[two].add(q.page, Scores(2, a, q.truth));
    if (q.left >= 3)
      reports[three].add(q.page, Scores(3, a, q.truth));
    auto runner = rival.get(q.n, limit);
    need(bool(runner) == (r.other != one), "Missing or spurious rival");
    if (runner) {
      need((r.eligible & (1u << r.other)) && *runner != a[combined] &&
               (six || runner->front() != a[combined][0]),
           "False conflict");
      ties[0].add(q.page, r, 1, *runner, a[combined], q.truth);
      if (q.available)
        ties[1].add(q.page, r, 6, *runner, a[combined], q.truth);
      ties[2].add(q.page, r, 6, *runner, a[combined], q.truth);
    }
    if (six && q.available)
      facts.six(f, q, all, r);
    if (!six)
      facts.first(f, q, one_score, r);
  }
  void finish(std::ostream &out, std::ostream &compare, std::ostream &size) {
    for (auto l : {&expected, &received, &better, &direct, &rival})
      l->finish();
    const auto mode = six ? "six" : "next";
    for (Id i = 0; i < trials; ++i)
      reports[i].emit(out, mode, "all", task[i]);
    ties[0].emit(compare, std::string(mode) + "_first");
    ties[1].emit(compare, std::string(mode) + "_six");
    ties[2].emit(compare, std::string(mode) + "_through");
    for (Id k = 0; k < methods; ++k)
      outputs[k].row(size, mode, k);
    std::cout << mode << '\t' << count << " verified\n";
  }
};

void run(const Paths &p) {
  Input data(p);
  Table<Id> starts(p.targets() / "starts");
  Table<Routes> routes(p.output / "routes");
  need(routes.size() == data.one_record.size() &&
           starts.size() == data.pages.size() + 1 && starts[0] == 2 &&
           starts[starts.size() - 1] == data.text.size(),
       "Mismatched tables");
  Facts records(p, data);
  Exposure observations(p);
  Study column(p, false), whole(p, true);
  for (Id r = 0; r < data.pages.size(); ++r) {
    Id start = starts[r], end = starts[r + 1] - 1;
    need(!r || data.pages[r] >= data.pages[r - 1], "Unsorted article");
    records.start(r, start, end);
    for (Id j = start; j < end; ++j) {
      Open q(records, j, end);
      column.add(records, q, routes[q.n][0], observations);
      whole.add(records, q, routes[q.n][1], observations);
    }
  }
  auto totals = output(p.output / "scores.tsv"),
       conflicts = output(p.output / "conflicts.tsv"),
       size = output(p.output / "offers.tsv");
  Panel::header(totals);
  conflicts << "trial\twinner\tchallenger\t";
  Pair::header(conflicts);
  size << "ballot\tmethod\tcuts\tpasses\tstops\tshort\tfull\tfull_with_six_"
          "left\tnext_with_one_left\n";
  column.finish(totals, conflicts, size);
  whole.finish(totals, conflicts, size);
  totals.close();
  conflicts.close();
  size.close();
  observations.emit_table(p);
}
} // namespace
int main(int argc, char **argv) try {
  run(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
