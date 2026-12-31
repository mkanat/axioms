// Commit all answers before evaluating them. No screen and no author
// continuation are inputs to a decision.
#include "answers.hpp"
using namespace books;

namespace {
struct Transfer {
  File<prose::Written> ledger;
  Id next = 0;
  explicit Transfer(const Path &path) : ledger(path) {}
  Tail take(Id i, Tail original) {
    if (next == ledger.size() || ledger[next].number > i)
      return original;
    require(ledger[next].number == i, "Disordered transfer file");
    return ledger[next++].proposal;
  }
  void check() const {
    require(next == ledger.size(), "Unconsumed transfer file");
  }
};

void issue(const Files &f) {
  File<Id> training(f.index() / "text"), permuted(f.source("permuted"));
  File<Reply> one(f.table("literal", "one")),
      three(f.table("literal", "three"));
  File<Reply> earlier(f.source("e")), prefix(f.source("p")),
      joint(f.source("j")), shuffled(f.source("s"));
  File<Recent> recent(f.source("recent"));
  Input in(f);
  Transfer returns(f.table("returns", "primary")),
      columns(f.table("returns", "columns"));
  prose::Binary output(f.path("answers")), novel(f.path("questions"));
  require(one.size() == in.tokens() && three.size() == one.size() &&
              earlier.size() == one.size() && prefix.size() == one.size() &&
              joint.size() == one.size() && shuffled.size() == one.size() &&
              permuted.size() == in.text.size() && recent.size() == one.size(),
          "Missing decisions");
  Id i = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    for (Id p = in.first(r); p < in.stop(r); ++p, ++i) {
      auto visible = in.text.first(p + 1);
      Answers a;
      a[One] = one[i].answer(training.view(), false);
      a[OneCol] = one[i].answer(training.view(), true);
      a[Three] = three[i].answer(training.view(), false);
      a[ThreeCol] = three[i].answer(training.view(), true);
      a[Return] = returns.take(i, a[One]);
      a[ReturnCol] = columns.take(i, a[OneCol]);
      // The two rules and their training support come from Wikipedia dev.
      auto local = [&](Method whole, Method col, Reply d, View words) {
        a[whole] = applies(d, three_whole ? three[i] : one[i], true)
                       ? d.answer(words, false)
                       : a[fallback];
        a[col] = applies(d, three_pages ? three[i] : one[i])
                     ? d.answer(words, true)
                     : a[fallback_col];
      };
      auto previous = in.text.first(in.first(r));
      local(Earlier, EarlierCol, earlier[i], previous);
      local(Prefix, PrefixCol, prefix[i], visible);
      local(Joint, JointCol, joint[i], visible);
      local(Last1, Last1Col, recent[i].votes[0], visible);
      local(Last10, Last10Col, recent[i].votes[1], visible);
      local(Last100, Last100Col, recent[i].votes[2], visible);
      local(Shuffle, ShuffleCol, shuffled[i],
            permuted.view().first(in.first(r)));
      auto combine = [&](Method base, Method first, Method rfirst,
                         Method jfirst, bool col) {
        Tail j = applies(joint[i], one[i], !col) ? joint[i].answer(visible, col)
                                                 : a[base];
        a[rfirst] = a[first] != a[base] ? a[first] : j;
        a[jfirst] = j != a[base] ? j : a[first];
      };
      combine(One, Return, RFirst, JFirst, false);
      combine(OneCol, ReturnCol, RFirstCol, JFirstCol, true);
      output.add(a);
      for (auto method : {Return, ReturnCol})
        if (query(a, method))
          novel.add(a[method]);
    }
  }
  returns.check();
  columns.check();
  output.close();
  novel.close();
  std::cout << names[fallback] << ' ' << labels[collection] << ' '
            << names[fallback_col] << ' ' << labels[chosen] << '\n';
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split scratch destination");
  issue(Files(argv[1], argv[2], argv[3], argv[4]));
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
