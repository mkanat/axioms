// Write all assignments, including those that agree with a literal answer.
// This program has no access to held-out text or the literal overrides.
#include "records.hpp"
#include "selected.hpp"
#include <iostream>

namespace {
using namespace joint_writer;

class Ledgers {
  Binary rare, gap, both;
  const Preference use;
  Span text;
  const bool whole;
  std::array<Id, 3> totals{};

public:
  Ledgers(const Path &out, bool w, Span input)
      : rare(out / (w ? "rare_six" : "rare_next")),
        gap(out / (w ? "gap_six" : "gap_next")),
        both(out / (w ? "six" : "next")), use(w ? selected_six : selected_next),
        text(input), whole(w) {}
  void add(Id i, const Literal &one, Facts facts) {
    auto options = facts.proposals(one, whole);
    Id x = options.rare.at(use.anchored), y = options.gap.at(use.single_gap);
    Id z = combine(text, x, y, use.order, whole);
    auto record = [&](Binary &f, Id site, Id column) {
      if (site) {
        f.add(Written{i, after(text, site - 1)});
        ++totals[column];
      }
    };
    record(rare, x, 0);
    record(gap, y, 1);
    record(both, z, 2);
  }
  void close() {
    rare.close();
    gap.close();
    both.close();
    std::cout << (whole ? 6 : 1) << ' ' << totals[0] << " rare, " << totals[1]
              << " single gap, " << totals[2] << " combined\n";
  }
};

void run(Source s, const Path &r, const Path &g, const Path &out) {
  File<Id> text(s.index() / "text");
  File<Literal> one(s.table("literal", "one"));
  Ballots input(r, g);
  Ledgers col(out, false, text.view()), six(out, true, text.view());
  for (Id i = input.next(); i != missing; i = input.next()) {
    auto facts = input.read(i);
    if (input.next() <= i)
      throw std::runtime_error("Duplicate or unordered request");
    col.add(i, one[i], facts);
    six.add(i, one[i], facts);
  }
  input.finish();
  col.close();
  six.close();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 6, "Expected base split rows forecasts out");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
