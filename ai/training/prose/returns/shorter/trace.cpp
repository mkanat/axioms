// Reuse a recorded placement and its outside witnesses. Only the supplied
// opening and the training paragraphs are read here.
#include "continue.hpp"
#include <iostream>

namespace {
using namespace shorter;

struct Draft {
  Continuation sequence{};
  Id more = 0;
  Draft(const Mark &m, Span x, Span t, bool repeat) {
    require(m.p && m.v && m.h < horizon && !x.empty(), "Invalid placement");
    auto y = t.subspan(m.z, m.v);
    auto found = [&](Id pos) {
      for (Id word : y)
        if (t[pos++] != word)
          return false;
      return true;
    };
    require(found(m.second()), "Incomplete repeated phrase");
    Id p = m.p + 1, k = 0;
    while (k < length && t[p]) {
      if (k == m.h || (repeat && k >= horizon && found(p))) {
        more += k >= horizon;
        for (Id i = 0; i < x.size() && k < length; ++i)
          sequence[k++] = x[i];
        p += m.v;
      } else
        sequence[k++] = t[p++];
    }
  }
};

struct Tracer {
  Text train;
  Open input;
  File<Addition> proposals;
  File<Record> original;
  File<Reopened> other;
  Tracer(Source s, Path stem)
      : train(s.index()), input(s), proposals(stem.string() + ".additions"),
        original(stem.string() + ".facts"), other(stem.string() + ".reopened") {
  }

  void run(Path file) {
    Binary out(file);
    Id i = 0, j = 0, extra = 0, twelve = 0, all = 0;
    auto t = train.words.view();
    for (auto &a : proposals.view()) {
      auto d = a.d;
      auto q = input.prompt(d.number);
      Id n = d.number;
      auto x = q.prefix.subspan(d.x, d.w);
      Mark m{d.p, d.y, d.v, d.h};
      Draft once(m, x, t, false), repeat(m, x, t, true);
      require(
          std::ranges::equal(a.proposal, Span(once.sequence).first(horizon)) &&
              std::ranges::equal(a.proposal,
                                 Span(repeat.sequence).first(horizon)),
          "Changed initial decision");
      Trace trace{n,  length, length,        repeat.more,
                  {}, {},     once.sequence, repeat.sequence};
      if (a.origin == longer_choice) {
        while (original[i].number < n)
          ++i;
        require(original[i].number == n, "Missing outside evidence");
        auto &r = original[i].visible;
        for (auto k : {frame, fit, gap, lead})
          if (r.has(k)) {
            trace.first = r[k].first;
            trace.second = r[k].second;
            break;
          }
      } else {
        while (other[j].by_reply.d.number < n)
          ++j;
        auto &r = other[j].by_reply;
        require(r.d.number == n && r.whole.varied(), "Missing variation");
        trace.first = r.whole.first;
        trace.second = r.whole.second;
      }
      require(trace.first.p, "No evidence for extended continuation");
      for (auto &v : {trace.first, trace.second}) {
        if (!v.p)
          continue;
        require(v.h == m.h, "Wrong displacement");
        auto check = [&](bool later, const Continuation &expected, Id &common) {
          Draft candidate(v, x, t, later);
          auto at = std::ranges::mismatch(expected, candidate.sequence).in1;
          common = std::min<Id>(common, at - expected.begin());
        };
        check(false, trace.copy, trace.common);
        check(true, trace.substitute, trace.repeated);
      }
      out.add(trace);
      extra += trace.more > 0;
      twelve += trace.common >= 12;
      all += trace.common == length;
    }
    out.close();
    std::cout << proposals.size() << " additions, " << extra
              << " further returns, " << twelve << " through twelve, " << all
              << " through twenty-four or End\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, study stem and output");
  Tracer({argv[1], argv[2]}, argv[3]).run(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
