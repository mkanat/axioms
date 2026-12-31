// Evaluate all necessary conditions on known targets. The writer is unchanged.
#include "bound.hpp"

namespace {
using namespace audit;
constexpr std::array scopes{"all", "clear", "letters", "unknown"};
constexpr std::array states{"fresh",
                            "available",
                            "two_or_three",
                            "separate",
                            "attached",
                            "recipient",
                            "slot",
                            "screen",
                            "returned",
                            "possible",
                            "slot_only",
                            "return_only",
                            "both",
                            "with_B",
                            "no_B",
                            "requires_B",
                            "only_without_B",
                            "permits_equal",
                            "permits_narrower_Y",
                            "permits_wider_Y",
                            "must_shift",
                            "must_shift_with_B",
                            "only_narrower_Y_with_B",
                            "only_wider_Y_with_B"};

struct Tally {
  Id n = 0, exact = 0, pages = 0, hit_pages = 0, last = pass, positive = pass;
  void add(Id page, bool hit) {
    ++n;
    pages += page != last;
    last = page;
    if (hit) {
      ++exact;
      hit_pages += page != positive;
      positive = page;
    }
  }
};

struct Report {
  std::array<std::array<Tally, states.size()>, scopes.size()> records{};
  void add(const Screen &s, const Open &q, const Facts &f, bool hit,
           bool include) {
    Id yes = s.supported();
    bool b = s.slot || s.flank;
    bool shift = yes && !(yes & audit::equal);
    std::array<bool, states.size()> rules{true,
                                          s.known,
                                          s.cover,
                                          s.separate,
                                          s.attached,
                                          bool(s.returns),
                                          bool(s.slot),
                                          s.restricted(),
                                          bool(s.repeated()),
                                          bool(yes),
                                          s.slot && !s.repeated(),
                                          s.repeated() && !s.slot,
                                          s.repeated() && s.slot,
                                          b,
                                          bool(s.edge),
                                          b && !s.edge,
                                          s.edge && !b,
                                          bool(yes & audit::equal),
                                          bool(yes & narrower),
                                          bool(yes & wider),
                                          shift,
                                          shift && !s.edge,
                                          yes == narrower && !s.edge,
                                          yes == wider && !s.edge};
    bool alpha = true, unseen = false;
    for (auto x : q.truth) {
      alpha &= bool(f.data.letters[x]);
      unseen |= x >= f.unknown;
    }
    std::array active{true, f.clear, alpha, unseen};
    for (Id i = 0; i < scopes.size(); ++i)
      if (active[i])
        for (Id j = 0; j < (include ? states.size() : 8u); ++j)
          if (rules[j])
            records[i][j].add(q.page, hit);
  }
  void show(std::ostream &out, bool exact, bool sample) const {
    out << "scope\tcondition\ttrials\thits\tpages\thit_pages\n";
    for (Id i = 0; i < scopes.size(); ++i)
      for (Id j = 0; j < (exact ? states.size() : 8u); ++j) {
        auto &a = records[i][j];
        if (j >= 8 && sample)
          out << "sample_";
        out << scopes[i] << '\t' << states[j] << '\t' << a.n << '\t' << a.exact
            << '\t' << a.pages << '\t' << a.hit_pages << '\n';
      }
  }
};

void run(const Paths &p, std::string_view mode) {
  bool sample = mode == "sample", strict = mode != "screen";
  need(!strict || sample || mode == "all", "Expected screen, sample or all");
  Input input(p);
  Table<Id> starts(p.targets() / "starts");
  Facts facts(p, input);
  Allowed valid(p, input);
  Supplied article(input.text.view());
  Ledger answers(p.output / "replay.six");
  std::optional<Passage> search;
  if (strict)
    search.emplace(p, valid);
  bool detail = input.one_record.size() <= 1500000;
  std::string stem =
      mode == "all" ? "bound" : std::string("bound_") + std::string(mode);
  auto file = output(p.output / (stem + "_cases.tsv"));
  file << "cut\thit\tavailable\tcover\tseparate\tattached\trecipient\tslot\tche"
          "cked\tflank\tedge\n";
  Report report, subset;
  for (Id row = 0; row < input.pages.size(); ++row) {
    Id start = starts[row], end = starts[row + 1] - 1;
    facts.start(row, start, end);
    for (Id pos = start; pos < end; ++pos) {
      article.advance(pos, pos == start && facts.initial);
      Open q(facts, pos, end);
      auto reply = answers.get(q.n, input.limit());
      if (!q.available || facts.prior.get(pos - start, 6).sources(6))
        continue;
      bool hit = reply && *reply == q.truth;
      Screen s(q, facts, article, valid);
      need(!hit || s.restricted(),
           "A verified hit failed the preliminary screen");
      bool include = strict && (!sample || q.n % 101 == 0);
      if (include || (strict && hit)) {
        s.verify(*search, input.text.view(), q);
        need(!hit || s.supported(), "A verified hit lacks support");
      }
      if (detail || hit)
        s.report(file, q, hit);
      report.add(s, q, facts, hit, include);
      if (sample && include)
        subset.add(s, q, facts, hit, true);
    }
    if ((row + 1) % 100000 == 0)
      std::cerr << row + 1 << " rows processed, " << report.records[0][0].n
                << " absent targets\n";
  }
  answers.finish();
  file.close();
  auto table = output(p.output / (stem + ".tsv"));
  report.show(table, strict, sample);
  table.close();
  if (sample) {
    auto comparison = output(p.output / "bound_subset.tsv");
    subset.show(comparison, true, false);
    comparison.close();
  }
  if (search)
    std::cout << search->queries << " queries, " << search->probes
              << " inspected postings, " << search->checks
              << " matching frames\n";
}
} // namespace

int main(int argc, char **argv) try {
  auto p = audit::arguments(argc - 1, argv);
  run(p, argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
