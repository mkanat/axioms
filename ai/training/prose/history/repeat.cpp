// Effects of a single return to the visible opening, plus stops and one-step
// alternatives. The supplied opening resets after every request.
#include "evaluate.hpp"
#include "selection.hpp"
#include <map>
using namespace history;

struct Duration {
  Id cuts = 0, shorter = 0, matching = 0, longer = 0, correct = 0;
  void add(const Target &t, const Result &r, Id n) {
    ++cuts;
    if (!r.offered())
      return;
    Id actual = std::min(horizon, t.remaining);
    shorter += n < actual;
    matching += n == actual;
    longer += n > actual;
    correct += r.equal == horizon;
  }
};

struct Stops {
  static constexpr Id number = horizon + 2;
  Duration rows[4][number]{};
  void visit(const Target &t, const Result &original, const Result &older,
             const Result &within, const Result &joint) {
    Id group = 0;
    for (auto *r : {&original, &older, &within, &joint}) {
      Id n = 0;
      while (n < horizon && r->answer[n])
        ++n;
      n += !r->offered();
      rows[group++][n].add(t, *r, n);
    }
  }
  void save(const Files &f) {
    std::ofstream out(f.path("stops.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "method\tlength\tcuts\tshorter\tmatching\tlonger\tcorrect\n";
    for (Id i = 0; i < 4; ++i)
      for (Id n = 0; n < number; ++n) {
        auto &r = rows[i][n];
        out << "TEPJ"[i] << '\t' << n << '\t' << r.cuts << '\t' << r.shorter
            << '\t' << r.matching << '\t' << r.longer << '\t' << r.correct
            << '\n';
      }
    out.close();
  }
};

struct Progress {
  Id n = 0, repeated = 0, before = 0, after = 0;
  Tail base{}, changed{}, exact{};
  void add(const Target &t, const Result &old, const Result &y, bool true_copy,
           bool original_copy, bool offered_copy) {
    if (!t.six())
      return;
    ++n;
    repeated += true_copy;
    before += original_copy;
    after += offered_copy;
    for (Id i = 0; i < horizon; ++i) {
      base[i] += old.answer[i] == t.gold[i];
      changed[i] += y.answer[i] == t.gold[i];
      exact[i] += y.equal > i;
    }
  }
};

bool repeats(View prefix, const Tail &reply) {
  return prefix.size() >= horizon && reply.back() &&
         std::equal(reply.begin(), reply.end(), prefix.end() - horizon);
}

// The alignment and the continuation use positions distance d apart. Once
// they supply d consecutive equalities they exhibit two adjacent equal runs.
void verify(View prefix, const Tail &reply, Id d, Id w) {
  Id z = d > w ? d - w : 0;
  require(z <= horizon && 2 * d <= prefix.size() + z, "Invalid return width");
  auto at = [&](size_t i) {
    return i < prefix.size() ? prefix[i] : reply[i - prefix.size()];
  };
  for (Id j = 0; j < d; ++j) {
    size_t p = prefix.size() + z - 2 * d + j;
    require(at(p) == at(p + d), "An aligned recurrence failed");
  }
}

struct Study {
  std::map<std::string, Pair> groups;
  std::map<std::string, Progress> progress;
  static constexpr std::array<const char *, 8> rules{
      "edge",       "within-six", "within-one", "literal",
      "single-end", "equal-end",  "added-end",  "removed-end"};
  std::array<Pair, rules.size()> interventions{};
  Stops stops;

  void visit(Id p, Exposure e, const Target &t, const Alternatives &a,
             const Local &l, const Input &in) {
    auto prefix = in.text.subspan(p + 1 - e.visible, e.visible);
    const auto &r = l.both;
    Result old(a.one.column, t);
    auto choose = [&](const Ballot &b) {
      return applies(b.reply, a.one.reply) ? Result(b.column, t) : old;
    };
    auto y = choose(a.joint), older = choose(a.prior);
    stops.visit(t, old, older, choose(a.same), y);
    bool active = applies(r, a.one.reply);
    bool within = active && r.column >= p + 1 - e.visible;
    bool added = active && old.offered() && old.answer[0] && !y.answer[0];
    bool removed = active && !old.answer[0] && y.answer[0];
    bool conflict = added || removed;
    bool issued = repeats(prefix, y.answer);
    Id d = within ? p - r.column : missing;
    bool near = within && d <= r.width + horizon;
    bool step = within && d <= r.width + 1;
    if (near)
      verify(prefix, y.answer, d, r.width);
    if (within)
      require(d >= horizon && (d != horizon || issued), "Bad terminal vote");
    std::array<bool, rules.size()> acts{d == horizon,
                                        near,
                                        step,
                                        issued && active,
                                        conflict && r.n == 1,
                                        conflict &&
                                            r.width == a.one.reply.width,
                                        added,
                                        removed};
    for (Id i = 0; i < acts.size(); ++i)
      interventions[i].add(t, y, acts[i] ? (i < 3 ? older : old) : y, acts[i]);

    if (!active && !issued)
      return;
    bool author = repeats(prefix, t.gold), prior = repeats(prefix, old.answer);
    auto record = [&](const std::string &label) {
      groups[label].add(t, old, y, active);
      progress[label].add(t, old, y, author, prior, issued);
    };
    if (issued) {
      record("restart");
      record(!active ? "restart.T" : within ? "restart.P" : "restart.E");
      record(l.prior.width >= horizon || l.same.width >= horizon
                 ? "restart.earlier"
                 : "restart.once");
      record(y.answer.front() == y.answer.back() ? "restart.same-edges"
                                                 : "restart.different-edges");
      bool first = in.letters[y.answer.front()],
           last = in.letters[y.answer.back()];
      record(first ? (last ? "restart.AA" : "restart.AX")
                   : (last ? "restart.XA" : "restart.XX"));
      if (std::all_of(y.answer.begin(), y.answer.end(),
                      [&](Id x) { return in.letters[x]; }))
        record("restart.alpha");
    }
    if (!active)
      return;
    if (within) {
      std::string range = d == horizon ? "P.edge" : near ? "P.close" : "P.far";
      record(range);
      if (step)
        record("P.step");
      if (d == r.width + 1)
        record("P.first-step");
      if (r.width >= d)
        record("P.existing");
      record(range + (r.first_votes == 1 ? ".one-vote" : ".several-votes"));
      record(range + (r.width > a.one.reply.width ? ".wider" : ".equal"));
      record(range + ".w" + std::to_string(std::min(r.width, 4u)) + ".n" +
             std::to_string(std::min(r.n, 4u)));
      if (d <= 12)
        record("P.distance" + std::to_string(d));
    } else {
      record("origin.E");
    }
    if (conflict) {
      std::string label = added ? "stop.add" : "stop.remove";
      record(label);
      record(label + (within ? ".P" : ".E"));
      record(label + (r.n == 1 ? ".single" : ".multiple"));
      record(label + (r.first_votes == 1 ? ".one-vote" : ".several-votes"));
      record(label + (r.width > a.one.reply.width ? ".wider" : ".equal"));
      record(label + (e.visible <= horizon ? ".short" : ".long"));
      record(label + (in.letters[prefix.back()] ? ".alpha" : ".other"));
      record(label + ".w" + std::to_string(std::min(r.width, 4u)));
    }
  }

  void save(const Files &f) {
    std::ofstream out(f.path("period.tsv")), detail(f.path("progress.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    detail.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    for (Id i = 0; i < rules.size(); ++i)
      interventions[i].print(out, "guard." + std::string(rules[i]));
    for (auto &[name, pair] : groups)
      pair.print(out, name);
    detail << "comparison\tcuts\treference\tT\tJ";
    for (std::string name : {"t", "j", "exact"})
      for (Id i = 1; i <= horizon; ++i)
        detail << '\t' << name << i;
    detail << '\n';
    for (auto &[name, v] : progress) {
      detail << name << '\t' << v.n << '\t' << v.repeated << '\t' << v.before
             << '\t' << v.after;
      for (auto a : {v.base, v.changed, v.exact})
        for (Id x : a)
          detail << '\t' << x;
      detail << '\n';
    }
    out.close();
    detail.close();
    stops.save(f);
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Study study;
  input.visit([&](Id, Id p, Exposure e, const Target &t, const Alternatives &a,
                  const Local &l) { study.visit(p, e, t, a, l, input.in); });
  study.save(f);
}
