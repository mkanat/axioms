// Extend the published One support decision. A changed position on a
// shorter opening never overrules a decision on the longer opening.
#include "decide.hpp"
#include <iostream>
#include <map>

namespace {
using namespace shorter;
struct Writer {
  File<Written> prior;
  File<Result> raw;
  File<Report> report;
  File<Record> facts;
  File<fixed::Record> outside;
  File<Reverse> reverse;
  File<Reopened> reopened;
  std::map<Id, Addition> changes, independent;

  Writer(Source s, Path directory)
      : prior(output(s) / "support" / (s.split + ".whole.replies")),
        raw(name(s, "one", "all")),
        report(output(s) / "support" / (s.split + ".whole")),
        facts(directory / (s.split + ".facts")),
        outside(output(s) / "fixed" / (s.split + ".whole.facts")),
        reverse(directory / (s.split + ".reverse")),
        reopened(directory / (s.split + ".reopened")) {}

  void longer() {
    Id k = 0, j = 0;
    for (auto &a : raw.view()) {
      if (!a.moves())
        continue;
      auto i = k++;
      auto &d = a.pair;
      auto &r = facts[i];
      auto &s = outside[i];
      auto &m = reverse[i];
      require(d.number == r.number && d.number == report[i].number &&
                  s.number == d.number && m.number == d.number,
              "Unpaired observations");
      if (allow(d, report[i])) {
        require(prior[j].number == d.number && prior[j].proposal == a.chosen,
                "Original guard changed");
        ++j;
        continue;
      }
      require(m.visible[back] == r.visible[lead].pages,
              "Different recurrence counts");
      Longer choice(r, s, m);
      if (choice.take())
        changes.emplace(d.number,
                        Addition{d, a.chosen, longer_choice, choice.flags(a)});
    }
    require(j == prior.size() && k == report.size() && k == facts.size() &&
                k == outside.size() && k == reverse.size(),
            "Unused observations");
  }

  void shorter(Source s) {
    Text train(s.index());
    Open input(s);
    File<Literal> three(s.table("literal", "three"));
    auto text = train.words.view();
    Id j = 0, k = 0, both = 0, different = 0;
    for (auto &r : reopened.view()) {
      auto &x = r.by_reply;
      if (!x.whole.varied())
        continue;
      auto &d = x.d;
      Id i = d.number;
      while (j < prior.size() && prior[j].number < i)
        ++j;
      if (j < prior.size() && prior[j].number == i)
        continue;
      auto q = input.prompt(i);
      auto &a = input.one[i], &b = three[i];
      require(a.width > b.width && d.x + d.w + b.width <= q.cut,
              "Not a shorter proposal");
      auto reply = spell(moved(text, d), q.prefix);
      Shorter choice(a, b, x, q, a.answer(text, false), reply);
      if (!choice.take())
        continue;
      while (k < raw.size() && raw[k].pair.number < i)
        ++k;
      bool marked = k < raw.size() && raw[k].pair.number == i && raw[k].moves();
      Addition extra{d, reply, shorter_choice, choice.flags(marked)};
      auto [at, fresh] = changes.emplace(i, extra);
      if (!fresh) {
        ++both;
        different += at->second.proposal != reply;
        at->second.flags |= 128;
        extra.flags |= 128;
      }
      independent.emplace(i, extra);
    }
    std::cout << independent.size() << " independent, " << both << " common, "
              << different << " conflicts\n";
  }

  void save(Path stem) {
    Binary issued(stem.string() + ".replies"),
        extra(stem.string() + ".additions"),
        second(stem.string() + ".independent");
    Id j = 0;
    for (auto &[i, r] : changes) {
      while (j < prior.size() && prior[j].number < i)
        issued.add(prior[j++]);
      require(j == prior.size() || prior[j].number > i, "Conflicting issuers");
      issued.add(Written{i, r.proposal});
      extra.add(r);
    }
    while (j < prior.size())
      issued.add(prior[j++]);
    for (auto &[_, r] : independent)
      second.add(r);
    issued.close();
    extra.close();
    second.close();
    std::cout << prior.size() << " previous replies and " << changes.size()
              << " additions\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5,
          "Expected base, split, evidence directory and output stem");
  Source s{argv[1], argv[2]};
  Writer w(s, argv[3]);
  w.longer();
  w.shorter(s);
  w.save(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
