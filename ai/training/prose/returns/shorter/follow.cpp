// On every potentially affected opening compare a fresh position search
// after six with continuing on the article that supplied the transfer.
#include "continue.hpp"
#include <iostream>
#include <map>
#include <set>

namespace {
using namespace shorter;
enum Way {
  prior,
  reopen,
  stay,
  recur,
  agreed,
  agreed_again,
  twelve,
  all_words,
  protect_six,
  protect_twelve,
  protect_twenty_four,
  protect_thirty_two,
  near,
  resume_x,
  resume_three,
  resume_origin,
  resume_cut,
  verify_x,
  verify_three,
  verify_origin,
  verify_cut,
  verify_twelve,
  require_x,
  require_three,
  require_origin,
  require_cut,
  ways
};
constexpr std::array<const char *, ways> names{
    "prior",         "reopen",     "stay",       "recur",     "agree",
    "agree_again",   "require_12", "require_24", "protect_6", "protect_12",
    "protect_24",    "protect_32", "near",       "resume_X",  "resume_3",
    "resume_origin", "resume_cut", "verify_X",   "verify_3",  "verify_origin",
    "verify_cut",    "verify_12",  "require_X",  "require_3", "require_origin",
    "require_cut"};
using Results = std::array<Id, ways>;
constexpr std::array<Id, 4> ends{6, 12, 18, 24};
enum Group {
  all,
  clear,
  changed,
  article,
  additional,
  used,
  first_use,
  groups
};
constexpr std::array<const char *, groups> subsets{
    "all", "clear", "changed", "article", "additional", "used", "first_use"};

Id same_gate(Id method) {
  if (method == verify_twelve)
    return twelve;
  if (method >= verify_x && method <= verify_cut)
    return method + require_x - verify_x;
  return method;
}

struct Counts {
  Id n = 0, original = 0, reask = 0, correct = 0, win = 0, loss = 0, better = 0,
     worse = 0;
  Id last = missing, up = 0, down = 0, starts = 0;
  int balance = 0;
  std::array<int, 10> largest{};
  Id from_wait = 0, against_wait = 0;
  void close() {
    up += balance > 0;
    down += balance < 0;
    if (balance > largest.back()) {
      largest.back() = balance;
      std::ranges::sort(largest, std::greater{});
    }
    balance = 0;
  }
  void add(Id page, Id need, const Results &r, Id method, bool applied) {
    if (page != last) {
      close();
      last = page;
    }
    bool a = r[prior] >= need, b = r[reopen] >= need, c = r[method] >= need;
    ++n;
    starts += applied;
    original += a;
    reask += b;
    correct += c;
    win += c && !a;
    loss += a && !c;
    better += c && !b;
    worse += b && !c;
    bool short_turn = r[same_gate(method)] >= need;
    from_wait += c && !short_turn;
    against_wait += !c && short_turn;
    balance += int(c) - int(a);
  }
  void report(Id sub, Id method, Id k, bool padded, Id total) {
    close();
    require(correct + loss == original + win &&
                correct + worse == reask + better,
            "Inconsistent paired totals");
    std::cout << subsets[sub] << '.' << (padded ? "end" : "real") << '\t'
              << names[method];
    for (auto x :
         {ends[k], total ? total : n, n, original, reask, correct, win, loss,
          better, worse, up, down, starts, from_wait, against_wait})
      std::cout << '\t' << x;
    int net = int(win) - int(loss);
    std::cout << '\t' << net - largest.front();
    for (int amount : largest)
      net -= amount;
    std::cout << '\t' << net;
    std::cout << '\n';
  }
};

struct Turn {
  Id width = 0, broad = 0;
  Reply basic{};
  const Trace *trace = nullptr;
  Id finish = 0, origin = 0;
  Span resume(Id method) const {
    if (method >= require_x) {
      auto answer = resume(method - require_x + verify_x);
      return answer.first(horizon);
    }
    Id n = 0;
    switch (method) {
    case resume_x:
    case verify_x:
      n = finish;
      break;
    case resume_three:
    case verify_three:
      n = finish + 3;
      break;
    case resume_origin:
    case verify_origin:
      n = finish + origin;
      break;
    case resume_cut:
    case verify_cut:
      n = origin;
      break;
    case verify_twelve:
      n = 12;
      break;
    default:
      throw std::runtime_error("Unknown handoff");
    }
    n = std::max(horizon, n);
    if (method >= verify_x && trace->common < n)
      return basic;
    return Span(trace->copy).first(std::min(length, n));
  }
  Span answer(Id method) const {
    if (!trace || method == prior)
      return basic;
    if (method >= resume_x)
      return resume(method);
    Id agree = trace->common;
    switch (method) {
    case stay:
      return trace->copy;
    case recur:
      return trace->substitute;
    case agreed:
      return Span(trace->copy).first(std::max(1u, agree / horizon) * horizon);
    case agreed_again:
      return Span(trace->substitute)
          .first(std::max(1u, trace->repeated / horizon) * horizon);
    case twelve:
      if (agree < 12)
        return basic;
      break;
    case all_words:
      if (agree < 24)
        return basic;
      break;
    case protect_six:
      if (width >= 6)
        return basic;
      break;
    case protect_twelve:
      if (width >= 12)
        return basic;
      break;
    case protect_twenty_four:
      if (width >= 24)
        return basic;
      break;
    case protect_thirty_two:
      if (width >= 32)
        return basic;
      break;
    case near:
      if (width > broad + 1)
        return basic;
      break;
    default:
      break;
    }
    return Span(trace->copy).first(horizon);
  }
};

struct Run {
  Text train, target;
  File<Id> page, overlap;
  File<Literal> one, three;
  File<Written> previous;
  File<Addition> additions;
  File<Trace> traces;
  std::map<Id, Turn> turns;
  Counts tally[groups][ways][4][2]{};
  Id eligible[2][4][2]{};
  Run(Source s, Path stem)
      : train(s.index()), target(s.target()), page(s.target() / "pages"),
        overlap(s.table("overlap", "rows")), one(s.table("literal", "one")),
        three(s.table("literal", "three")),
        previous(output(s) / "support" / (s.split + ".whole.replies")),
        additions(stem.string() + ".additions"),
        traces(stem.string() + ".trace") {}

  Turn &at(Id i) {
    auto [p, inserted] = turns.try_emplace(i);
    if (inserted) {
      auto &d = one[i];
      p->second = {d.width, three[i].width, d.answer(train.words.view(), false),
                   nullptr};
    }
    return p->second;
  }
  Id score(Id i, Span truth, Id method) {
    Id done = 0;
    while (done < length) {
      auto reply = at(i + done).answer(method);
      for (Id word : reply) {
        if (truth[done] != word)
          return done;
        ++done;
        if (!word || done == length)
          return done;
      }
    }
    return done;
  }
  void run() {
    require(traces.size() == additions.size(), "Trace length");
    for (auto &w : previous.view())
      turns[w.number].basic = w.proposal;
    Id row = 0;
    std::set<Id> openings;
    for (Id k = 0; k < traces.size(); ++k) {
      auto &r = traces[k];
      auto &a = additions[k];
      Id i = r.number;
      require(
          i == a.d.number &&
              std::ranges::equal(Span(r.copy).first(horizon), a.proposal) &&
              std::ranges::equal(Span(r.substitute).first(horizon), a.proposal),
          "Changed initial words");
      auto &t = at(i);
      if (t.basic == a.proposal)
        continue;
      t.trace = &r;
      t.finish = a.d.h + a.d.w;
      t.origin = a.origin == longer_choice ? t.width : t.broad;
      require(t.origin >= 3, "Missing alignment width");
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id initial = target.starts[row] - row - 2;
      for (Id b = 0; b < length && initial + b <= i; b += horizon)
        openings.insert(i - b);
    }

    for (Id r = 0; r < target.rows(); ++r) {
      Id n = target.starts[r + 1] - target.starts[r] - 1;
      for (Id sub = 0; sub < 2; ++sub) {
        if (sub == clear && (overlap[2 * r] || overlap[2 * r + 1]))
          continue;
        for (Id k = 0; k < 4; ++k) {
          eligible[sub][k][0] += n > ends[k] ? n - ends[k] : 0;
          eligible[sub][k][1] += n;
        }
      }
    }

    row = 0;
    Id seen = missing;
    Results first_article{};
    first_article.fill(missing);
    for (auto i : openings) {
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id start = i + row + 3;
      auto truth =
          target.words.view().subspan(start, target.starts[row + 1] - start);
      auto t = at(i).trace;
      bool first = t && seen != page[row];
      if (first)
        seen = page[row];
      bool member[groups] = {
          true,         !overlap[2 * row] && !overlap[2 * row + 1],
          t != nullptr, first,
          t && t->more, true,
          true};
      Results r{};
      bool uses[ways]{};
      bool initial_use[ways]{};
      for (Id method = 0; method < ways; ++method) {
        r[method] = score(i, truth, method);
        auto &initial = at(i);
        uses[method] = initial.answer(method).data() != initial.basic.data();
        if (uses[method] && first_article[method] != page[row]) {
          first_article[method] = page[row];
          initial_use[method] = true;
        }
      }
      for (Id sub = 0; sub < groups; ++sub) {
        if (!member[sub])
          continue;
        for (Id k = 0; k < 4; ++k) {
          Id n = ends[k];
          for (Id method = 1; method < ways; ++method) {
            if ((sub == used && !uses[method]) ||
                (sub == first_use && !initial_use[method]))
              continue;
            if (truth.size() > n)
              tally[sub][method][k][0].add(page[row], n, r, method,
                                           uses[method]);
            tally[sub][method][k][1].add(page[row],
                                         std::min<Id>(n, truth.size()), r,
                                         method, uses[method]);
          }
        }
      }
    }
    std::cout
        << "group\trule\tlength\tdenominator\tchecked\tprior\treopen\tcorrect"
           "\tgain\tloss\tbetter\tworse\tup\tdown\tstarts\twait_gain\twait_loss"
           "\tnet_without_best\tnet_without_ten_best\n";
    for (Id sub = 0; sub < groups; ++sub)
      for (Id method = 1; method < ways; ++method)
        for (Id k = 0; k < 4; ++k)
          for (Id e = 0; e < 2; ++e)
            tally[sub][method][k][e].report(sub, method, k, e,
                                            sub < 2 ? eligible[sub][k][e] : 0);
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split, and stem");
  Run({argv[1], argv[2]}, argv[3]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
