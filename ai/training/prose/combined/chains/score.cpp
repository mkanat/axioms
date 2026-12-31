#include "adaptive.hpp"
#include "ledger.hpp"
#include "reach.hpp"
#include "retain.hpp"
#include "revision.hpp"
#include "substitute.hpp"
#include <iostream>
namespace {
using namespace chains;
struct Repeat {
  Id supplied = 0, eligible = 0, actual = 0;
  struct Detail {
    Id attempted = 0, possible = 0, match = 0, restores = 0;
  };
  std::array<Detail, options> entries{};
  void record(const Observation &o, Span row, const Answers &answers,
              const Runs &r, Id total) {
    if (o.cut + 1 < horizon)
      return;
    ++supplied;
    bool enough = o.remaining >= horizon;
    eligible += enough;
    actual += o.echo;
    for (Id j = 0; j < total / 2; ++j) {
      auto &x = entries[j];
      auto &a = answers[j];
      if (!std::equal(a.begin(), a.end(), row.begin() + o.cut + 1 - horizon))
        continue;
      ++x.attempted;
      x.possible += enough;
      x.match += o.echo;
      // What if we accept only one word of this offer before reopening?
      x.restores += !o.echo && r[2 * j].real >= horizon;
    }
  }
  void publish(const Path &out, Id total) const {
    auto data = dest(out, "echo");
    data << "writer\ttrailing_six\tboth_sides\tactual\toffered\toffered_on_"
            "both\texact_six\trescued_by_stride_one\n";
    for (Id j = 0; j < total / 2; ++j) {
      auto &x = entries[j];
      data << names[j / 2] << '_' << voices[j % 2] << '\t' << supplied << '\t'
           << eligible << '\t' << actual << '\t' << x.attempted << '\t'
           << x.possible << '\t' << x.match << '\t' << x.restores << '\n';
    }
  }
};

struct Study {
  Text target;
  File<Id> pages, screens, sixes;
  File<Literal> literal;
  File<uint8_t> alpha, classes;
  Id known;
  Ledger claims;
  Seen prior;
  Summary results;
  Changes comparisons;
  Second next;
  Revision revision;
  Substitution substitute;
  adaptive::Study changing;
  reach::Study reachability;
  retain::Study retention;
  WordStudy words;
  Repeat echo;
  std::vector<Answers> answers;
  std::vector<Runs> runs;
  std::ofstream samples, events;
  Id sample;
  Study(Source source, bool pilot, Path out, Path extra, Path classes_file)
      : target(source.target()), pages(source.target() / "pages"),
        screens(source.table("overlap", "rows")),
        sixes(source.table("overlap", "six")),
        literal(source.table("literal", "one")),
        alpha(source.target() / "letters"), classes(classes_file),
        known(std::filesystem::file_size(source.index() / "counts") / 4 - 1),
        claims(source, pilot, extra), prior(target.words.view()),
        results(claims.total), comparisons(claims.total), next(claims.total),
        revision(source, target.tokens()), substitute(out, known, alpha.view()),
        changing(claims.total, out), reachability(claims.total, out),
        retention(claims.total, changing, reachability, out),
        samples(dest(out, "sample")), events(dest(out, "events")),
        sample(pilot ? 1 : 32771) {
    require(literal.size() == target.tokens() &&
                target.rows() == pages.size() &&
                screens.size() == 2 * pages.size() &&
                sixes.size() == target.tokens() &&
                classes.size() == alpha.size() && known <= alpha.size(),
            "Incoherent ledgers");
    for (auto *file : {&samples, &events}) {
      *file << "number\tpage\trow\tvisible\ttraining\tearlier\tprefix";
      for (Id j = 0; j < claims.total; ++j)
        *file << '\t' << title(j);
      *file << '\n';
    }
  }
  void row(Id i, Id start) {
    auto s = target.row(i);
    bool first = !i || pages[i - 1] != pages[i];
    bool clear = !screens[2 * i] && !screens[2 * i + 1];
    claims.read(start, s, first, answers);
    prior.paragraph(target.starts[i], s.size(), first);
    words.mark(s, known, classes.view(), first);
    measure(s, answers, runs, claims.total);
    verify(s, answers, runs, claims.total);
    changing.measure(s, answers, runs);
    reachability.measure(runs, changing.changed);
    auto widths = literal.view().subspan(start, s.size());
    for (Id cut = 0; cut < s.size(); ++cut) {
      Id n = start + cut;
      auto future = s.subspan(cut + 1);
      Id remaining = future.size();
      auto &r = runs[cut];
      for (Id m : {one, article}) {
        auto a = r[mode(m, 1, 0)], b = r[mode(m, 1, 1)];
        if (a.real != b.real || a.reason != b.reason)
          throw std::runtime_error("Reopening changed a plain column path");
      }
      auto seen = prior.query(cut, widths);
      if (remaining < horizon) {
        if (sixes[n] != missing)
          throw std::runtime_error("Invalid absent horizon");
      } else if (sixes[n] == missing || bool(sixes[n]) != (seen.t >= 6))
        throw std::runtime_error("Width and forward exposure disagree");
      Id check = 0;
      for (Id j = 0; j < claims.total; ++j) {
        if (r[j].real > remaining)
          throw std::runtime_error("Overrun");
        if (j < 4 && r[j].real &&
            (!widths[cut].width ||
             widths[cut + r[j].real].width != widths[cut].width + r[j].real))
          throw std::runtime_error("Literal width failed to grow");
        check = std::max(check, r[j].real);
      }
      // Internal piece counts are needed only for successful new runs.
      Gaps gaps(prior, widths.subspan(cut), check > seen.length() ? check : 0);
      bool repeated = cut + 1 >= 6 && remaining >= 6 &&
                      std::equal(future.begin(), future.begin() + 6,
                                 s.begin() + cut + 1 - 6);
      Id category = remaining ? classes[future.front()] : 0;
      if (remaining && (category >= kinds.size() ||
                        bool(alpha[future.front()]) != (category == 0)))
        throw std::runtime_error("Invalid spelling category");
      Observation o{pages[i],
                    i,
                    cut,
                    n,
                    remaining,
                    clear,
                    first,
                    repeated,
                    s[cut] >= known,
                    category,
                    seen,
                    gaps,
                    words.next[cut],
                    Span(words.letters).subspan(cut + 1)};
      results.take(o, r, future);
      comparisons.take(o, r, claims.total);
      next.take(cut, remaining, runs);
      revision.take(n, r);
      echo.record(o, s, answers[cut], r, claims.total);
      changing.take(o, r, n % sample == 17 % sample);
      reachability.take(s, o, n % sample == 17 % sample);
      retention.add(o, widths[cut].width, prior.aligned(),
                    n % sample == 17 % sample);
      auto write = [&](std::ostream &stream) {
        stream << n << '\t' << o.page << '\t' << i << '\t' << cut + 1 << '\t'
               << seen.t << '\t' << seen.e << '\t' << seen.p;
        for (Id j = 0; j < claims.total; ++j)
          stream << '\t' << r[j].real << '.' << r[j].reason;
        stream << '\n';
      };
      if (n % sample == 17 % sample)
        write(samples);
      if (check >= horizon && check > seen.length()) {
        write(events);
        substitute.accept(s, o, runs, revision, claims.total);
      }
    }
    retention.row(runs, changing, reachability);
  }
  void score(const Path &out) {
    Id n = 0;
    for (Id i = 0; i < target.rows(); ++i) {
      row(i, n);
      n += target.starts[i + 1] - target.starts[i] - 1;
      if (i && !(i % 50000))
        std::cout << i << " rows, " << n << " starts\n" << std::flush;
    }
    samples.close();
    events.close();
    claims.check(n);
    results.publish(out);
    comparisons.publish(out, results);
    next.publish(out, results);
    revision.publish(out, results);
    substitute.publish(out);
    changing.publish(out, results);
    reachability.publish(out, results, changing);
    retention.publish(out);
    echo.publish(out, claims.total);
    std::cout << n << " openings and " << claims.total
              << " modes checked in both directions\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 7, "Expected root, split, mode, output, optional extra stem "
                     "or -, spelling types");
  Path output = argv[4];
  Study work({argv[1], argv[2]}, std::string_view(argv[3]) == "pilot", output,
             argv[5], argv[6]);
  work.score(output);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
