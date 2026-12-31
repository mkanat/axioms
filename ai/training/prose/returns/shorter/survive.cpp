// Score exact continuations without consulting any original text once a
// writer goes wrong. Up to the first miss the writer has reached exactly
// the prefix for which the next saved ballot was prepared.
#include "proposal.hpp"
#include <iostream>
#include <map>
#include <set>

namespace {
using namespace shorter;
constexpr Id limit_steps = 24;
constexpr std::array<Id, 6> lengths{1, 3, 6, 12, 18, 24};
enum Policy { previous, once, repeated };
struct PathResult {
  Id matched = 0;
  Id second = missing;
};
struct RecordScore {
  Id n = 0, old = 0, first = 0, now = 0, win = 0, loss = 0, again = 0,
     against = 0;
  Id previous_page = missing, up = 0, down = 0, two = 0;
  int net = 0;
  void close() {
    up += net > 0;
    down += net < 0;
    net = 0;
  }
  void add(Id page, Id need, const PathResult &a, const PathResult &b,
           const PathResult &c) {
    if (previous_page != page) {
      close();
      previous_page = page;
    }
    ++n;
    bool before = a.matched >= need;
    bool initial = b.matched >= need;
    bool after = c.matched >= need;
    old += before;
    first += initial;
    now += after;
    win += after && !before;
    loss += !after && before;
    again += after && !initial;
    against += !after && initial;
    two += after && c.second <= need;
    net += int(after) - int(before);
  }
  void report(const std::string &key, Id step, Id needed, Id denominator) {
    close();
    require(old + win == now + loss && first + again == now + against,
            "Unpaired continuations");
    std::cout << key;
    for (auto x : {step, needed, denominator, n, old, first, now, win, loss,
                   again, against, two, up, down})
      std::cout << '\t' << x;
    std::cout << '\n';
  }
};
struct Run {
  Text train, target;
  File<Id> page, overlap;
  File<Literal> one;
  File<Written> guard;
  File<Addition> additions;
  using Key = std::tuple<std::string, Id, Id>;
  std::map<Key, RecordScore> counts;
  std::array<Id, limit_steps + 1> eligible{};

  Run(Source s, Path stem)
      : train(s.index()), target(s.target()), page(s.target() / "pages"),
        overlap(s.table("overlap", "rows")), one(s.table("literal", "one")),
        guard(output(s) / "support" / (s.split + ".whole.replies")),
        additions(stem.string() + ".additions") {
    for (Id r = 0; r < target.rows(); ++r) {
      Id n = target.starts[r + 1] - target.starts[r] - 1;
      for (Id need : lengths)
        if (n > need)
          eligible[need] += n - need;
    }
  }

  Reply prior(Id i) const {
    auto list = guard.view();
    auto p = std::ranges::lower_bound(list, i, {}, &Written::number);
    return p != list.end() && p->number == i
               ? p->proposal
               : one[i].answer(train.words.view(), false);
  }
  const Addition *extra(Id i) const {
    auto list = additions.view();
    auto p = std::ranges::lower_bound(
        list, i, {}, [](const Addition &a) { return a.d.number; });
    return p == list.end() || p->d.number != i ? nullptr : &*p;
  }

  PathResult walk(Id i, Span answer, Id step, Policy policy) const {
    PathResult result;
    Id uses = 0;
    while (result.matched < answer.size() && result.matched < limit_steps) {
      Id j = i + result.matched;
      auto more = (policy == repeated || (policy == once && j == i)) ? extra(j)
                                                                     : nullptr;
      auto original = prior(j);
      Reply reply = more ? more->proposal : original;
      bool used = false;
      for (Id k = 0; k < step && result.matched < limit_steps; ++k) {
        Id truth = answer[result.matched];
        if (reply[k] != truth)
          return result;
        ++result.matched;
        if (!used && original[k] != reply[k]) {
          used = true;
          if (++uses == 2)
            result.second = result.matched;
        }
        if (!truth)
          return result;
      }
    }
    return result;
  }

  void batch(Id step) {
    // A changed ballot can matter only at an opening reaching it within
    // the next 24 positions at this stride. Other openings have exactly
    // equal paired scores and add no net gains or losses.
    Id r = 0;
    std::vector<Id> starts;
    for (auto &a : additions.view()) {
      Id i = a.d.number;
      auto base = prior(i);
      if (std::equal(a.proposal.begin(), a.proposal.begin() + step,
                     base.begin()))
        continue;
      while (target.starts[r + 1] - r - 3 <= i)
        ++r;
      Id first = target.starts[r] - r - 2;
      for (Id offset = 0; offset < limit_steps && first + offset <= i;
           offset += step)
        starts.push_back(i - offset);
    }
    std::ranges::sort(starts);
    starts.erase(std::unique(starts.begin(), starts.end()), starts.end());
    r = 0;
    Id seen = missing;
    std::set<Wide> placed;
    for (Id i : starts) {
      while (target.starts[r + 1] - r - 3 <= i)
        ++r;
      Id pos = i + r + 2;
      auto answer =
          target.words.view().subspan(pos + 1, target.starts[r + 1] - pos - 1);
      auto a = walk(i, answer, step, previous);
      auto b = walk(i, answer, step, once);
      auto c = walk(i, answer, step, repeated);
      auto p = extra(i);
      auto base = prior(i);
      bool changed = p && !std::equal(p->proposal.begin(),
                                      p->proposal.begin() + step, base.begin());
      bool first = changed && seen != page[r];
      if (first)
        seen = page[r];
      bool site =
          changed && placed.insert((Wide(r) << 32) | (pos + p->d.h)).second;
      bool clear = !overlap[2 * r] && !overlap[2 * r + 1];
      for (Id n : lengths) {
        auto row = [&](std::string key, bool end = false) {
          if (end || answer.size() > n)
            counts[{key + (end ? ".end" : ".real"), step, n}].add(
                page[r], std::min<Id>(n, answer.size()), a, b, c);
        };
        row("all");
        row("all", true);
        if (!changed)
          continue;
        row("changed");
        row("changed", true);
        if (clear)
          row("clear");
        if (first)
          row("article");
        if (site)
          row("site");
      }
    }
  }

  void run() {
    batch(1);
    batch(horizon);
    std::cout << "group\tstride\tlength\tdenominator\tchecked\tprior\tinitial\t"
                 "repeated"
                 "\tgain\tloss\tagain\tagainst\ttwo\tup\tdown\n";
    for (auto &[label, score] : counts) {
      auto &[name, step, n] = label;
      Id total = name.starts_with("all.")
                     ? (name.ends_with(".end") ? target.tokens() : eligible[n])
                     : score.n;
      score.report(name, step, n, total);
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split and output stem");
  Run({argv[1], argv[2]}, argv[3]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
