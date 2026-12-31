// Check all changed replies, including wrong proposals. A first proposal
// is evaluated with the last visible Mass, a whole proposal on its own.
#include "counts.hpp"
#include "presence.hpp"

namespace {
using namespace audit;
struct Totals {
  Id real = 0, withheld = 0, exact = 0, prior = 0, new_answer = 0, new_hit = 0;
  void record(bool eligible, bool right, bool fresh) {
    ++real;
    withheld += eligible;
    exact += right;
    prior += !fresh;
    new_answer += fresh;
    new_hit += fresh && right;
  }
  void print(std::ostream &out, std::string_view trial,
             std::string_view method) {
    out << trial << '\t' << method << '\t' << real << '\t' << withheld << '\t'
        << exact << '\t' << prior << '\t' << new_answer << '\t' << new_hit
        << '\n';
  }
};
struct Question {
  bool six;
  std::string mode;
  Ledger stronger, earlier, replay;
  std::array<Totals, 3> checked{};
  explicit Question(const Paths &p, bool whole)
      : six(whole), mode(six ? "six" : "next"), stronger(p.strong(six)),
        earlier(p.file("history", six ? "sixchange" : "change")),
        replay(p.output / ("replay." + mode)) {}
  void run(Id n, Id row, Id pos, Id page, Id stop, Writer name, const Direct &d,
           Words text, std::span<const std::uint8_t> letters, bool clean,
           std::ostream &out, Write &fresh_sixes) {
    Id limit = letters.size();
    std::array<std::optional<Six>, 3> offers{
        stronger.get(n, limit), earlier.get(n, limit), replay.get(n, limit)};
    Id length = six ? 6 : 1;
    bool eligible = pos + length < stop;
    for (Id i = 0; i < offers.size(); ++i) {
      if (!offers[i] || *offers[i] == blank || !offers[i].value()[length - 1])
        continue;
      const Six &x = *offers[i];
      std::array<Id, 7> full{text[pos], x[0], x[1], x[2], x[3], x[4], x[5]};
      Words seq = Words(full).first(length + 1);
      Words phrase = six ? seq.subspan(1) : seq;
      bool right = eligible &&
                   !std::memcmp(&text[pos + 1], x.data(), length * sizeof(Id));
      bool fresh = false;
      if (i == 0)
        need(d.t.contains(phrase), "Strong answer absent from training");
      else if (i == 1)
        need(d.prior.contains(phrase),
             "Article ballot absent from the supplied article");
      else if (x != offers[0] && x != offers[1])
        fresh = !d.seen(phrase);
      checked[i].record(eligible, right, fresh);
      if (!fresh)
        continue;
      need(i == 2 && name > strong && name != history,
           "Unexpected source of an unattested proposal");
      if (six)
        fresh_sixes.add(NovelReply{n, row, page, name, std::uint8_t(right),
                                   std::uint8_t(clean), 0, x});
      auto evidence = d.read(seq);
      Id parts = six ? evidence.parts() : 1;
      need(six ? (parts > 1 && evidence.longest < 6) : evidence.missing == 1,
           "Repeated novel proposal");
      bool unknown = false, alpha = true;
      for (Id word : phrase) {
        unknown |= word >= d.t.unknown();
        alpha &= bool(letters[word]);
      }
      Id right_before_error = 0;
      while (right_before_error < length &&
             pos + right_before_error + 1 < stop &&
             text[pos + right_before_error + 1] == x[right_before_error])
        ++right_before_error;
      out << mode << '\t' << n << '\t' << row << '\t' << page << '\t'
          << names[name] << '\t' << clean << '\t' << unknown << '\t' << alpha
          << '\t' << evidence.longest << '\t' << parts << '\t'
          << evidence.crossed << '\t' << evidence.missing << '\t' << eligible
          << '\t' << right << '\t' << right_before_error << '\t'
          << evidence.reverse_t << '\t' << evidence.reverse_local << '\t'
          << d.prior.initial(text[pos]) << '\n';
    }
  }
  void finish(std::ostream &out) {
    for (auto l : {&stronger, &earlier, &replay})
      l->finish();
    for (Id j = 0; j < 3; ++j)
      checked[j].print(out, mode, labels[j + 1]);
  }
};

void run(const Paths &p) {
  Table<Id> starts(p.targets() / "starts"), pages(p.targets() / "pages"),
      words(p.targets() / "text");
  Table<std::uint8_t> letters(p.targets() / "letters");
  Table<std::array<Id, 2>> screen(p.file("overlap", "rows"));
  Table<Routes> routes(p.output / "routes");
  Training training(p);
  Supplied current(words.view());
  Direct queries{training, current};
  Question next(p, false), six(p, true);
  Write fresh_sixes(p.output / "novel");
  auto report = output(p.output / "issued.tsv");
  report << "trial\tcut\trow\tpage\tsource\tclear\tunknown\tletters\tlongest\tp"
            "ieces\tcrossed\tabsent_pairs\teligible\texact\tprefix\treverse_"
            "t\treverse_local\tleft_initial\n";
  Id n = 0;
  for (Id row = 0; row < pages.size(); ++row) {
    Id page = pages[row], stop = starts[row + 1] - 1;
    bool clean = !screen[row][0] && !screen[row][1];
    for (Id pos = starts[row]; pos < stop; ++pos) {
      current.advance(pos,
                      pos == starts[row] && (!row || page != pages[row - 1]));
      const auto &r = routes[n];
      next.run(n, row, pos, page, stop, r[0].source, queries, words.view(),
               letters.view(), clean, report, fresh_sixes);
      six.run(n, row, pos, page, stop, r[1].source, queries, words.view(),
              letters.view(), clean, report, fresh_sixes);
      ++n;
    }
    if ((row + 1) % 50000 == 0)
      std::cerr << row + 1 << " rows, " << n << " cuts\n";
  }
  need(n == routes.size(), "Different task size");
  report.close();
  fresh_sixes.finish();
  auto counts = output(p.output / "coverage.tsv");
  counts << "trial\tmethod\tissued_real\teligible\texact\tseen\tnew\tnew_hit\n";
  next.finish(counts);
  six.finish(counts);
  counts.close();
}
} // namespace

int main(int argc, char **argv) try {
  run(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
