// Descriptive comparisons on development prose only. The writers have
// already supplied every ballot; all filters below depend on visible
// positions and their witnesses.
#include "vote.hpp"
#include <iostream>
#include <map>

using namespace returns;
struct Score {
  Id n = 0, first = 0, before = 0, after = 0, six = 0, wins = 0, losses = 0,
     literal = 0, late = 0, chosen = 0, base = 0;
  void add(Id k, const Reply &truth, const Reply &old, const Result &a) {
    ++n;
    first += a.chosen.front() == truth.front();
    before += old.front() == truth.front();
    after += a.literal.front() == truth.front();
    if (k < horizon)
      return;
    ++six;
    bool now = a.chosen == truth;
    bool earlier = old == truth;
    wins += now && !earlier;
    losses += !now && earlier;
    literal += a.literal == truth;
    late += a.late == truth;
    chosen += now;
    base += earlier;
  }
  void show() const {
    std::cout << n << ' ' << before << ' ' << after << ' ' << first << ' '
              << int(first) - int(before) << ' ' << six << ' ' << base << ' '
              << literal << ' ' << late << ' ' << chosen << ' ' << wins << ' '
              << losses << ' ' << int(wins) - int(losses) << '\n';
  }
};

struct Compare {
  Source src;
  Text donor, target;
  File<Literal> one, three;
  explicit Compare(Source s)
      : src(s), donor(s.index()), target(s.target()),
        one(s.table("literal", "one")), three(s.table("literal", "three")) {}
  void check(const std::string &kind, const std::string &rule) const {
    File<Result> results(name(src, kind, rule));
    std::map<std::string, Score> scores;
    bool by_column = rule == "columns" || rule == "all_columns";
    Id row = 0;
    for (const auto &a : results.view()) {
      if (!a.moves())
        continue;
      auto &p = a.pair;
      Id i = p.number;
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id pos = i + row + 2;
      Id n = target.starts[row + 1] - 2 - pos;
      auto old = one[i].answer(donor.words.view(), by_column);
      auto truth = after(target.words.view(), pos);
      auto add = [&](const std::string &group) {
        scores[group].add(n, truth, old, a);
      };
      auto d = (kind == "one" ? one : three)[i];
      Id matched = p.left + p.right + p.start();
      Id extent = matched + d.width;
      bool ahead = extent > one[i].width;
      add("moves");
      add(p.x == 0 ? "opening" : "inside");
      add(a.votes > 1 ? "shared" : "single");
      add(a.tied() ? "tie" : "untied");
      add(p.joined() ? "joined" : "gap");
      add(p.start() ? "begin" : "elsewhere");
      add(p.h == 0 ? "now" : "later");
      add(p.w == p.v ? "equal" : "unequal");
      add(p.w == 1 ? "word" : "several");
      add(p.w + p.h <= 6 ? "full" : "part");
      if (!(a.flags & 4))
        add("unambiguous");
      if (ahead)
        add("longer");
      if (d.n == 1)
        add("unique");
      if (ahead && a.votes > 1)
        add("shared_longer");
      if (ahead && p.joined())
        add("joined_longer");
      if (ahead && p.x && p.joined())
        add("joined_inside");
      if (ahead && p.x && !p.joined())
        add("gap_inside");
      if (ahead && !a.tied() && !(a.flags & 4))
        add("unopposed");
      for (Id k : {3u, 5u, 8u})
        if (matched >= k && ahead)
          add("flanks" + std::to_string(k));
      for (Id k : {6u, 10u, 15u})
        if (extent >= k && ahead)
          add("extent" + std::to_string(k));
      if (p.start() || p.joined())
        add("edge");
    }
    for (auto &[s, v] : scores) {
      std::cout << kind << ' ' << rule << ' ' << s << ' ';
      v.show();
    }
  }
};
int main(int argc, char **argv) try {
  require(argc >= 3, "Expected base and one or both kinds of matching");
  Compare study({argv[1], "dev"});
  std::cout << "kind rule group openings before literal chosen first_change n6 "
               "base6 literal6 late6 chosen6 win loss change\n";
  for (int i = 2; i < argc; ++i)
    for (auto rule : {"joined", "columns", "ends", "all", "all_columns",
                      "minimal", "inherited"})
      study.check(argv[i], rule);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
