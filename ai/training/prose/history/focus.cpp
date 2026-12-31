// Verify the exchange ledger, separate the two article sources and measure
// literal recurrence for generated positions as well as for author positions.
#include "evaluate.hpp"
#include "selection.hpp"
#include <unordered_set>
using namespace history;

struct Hash {
  size_t operator()(const Tail &v) const {
    Wide h = 0;
    for (Id x : v)
      h = h * 1000003 + x;
    return mix(h);
  }
};

struct Events {
  struct Counts {
    Wide total = 0, reached = 0, reference = 0, issued = 0, correct = 0;
    void add(bool complete, bool expected, bool offered) {
      ++total;
      reached += complete;
      reference += expected;
      issued += offered;
      correct += expected && offered;
    }
  };
  std::array<std::array<Counts, 4>, 9> rows{};
  void observe(const Input &in, Id p, Exposure e, const Target &t,
               const std::array<const Result *, 4> &candidates) {
    for (Id j = 0; j < 4; ++j) {
      const auto &x = *candidates[j];
      rows[0][j].add(x.offered(), !t.remaining, !x.answer[0]);
    }
    Id group = 0;
    for (Id k : {1, 2, 3, 6}) {
      if (e.visible < k || t.remaining < k)
        break;
      ++group;
      auto before = in.text.subspan(p + 1 - k, k);
      auto same = [&](const Tail &x) {
        return std::equal(before.begin(), before.end(), x.begin());
      };
      bool all = std::all_of(before.begin(), before.end(),
                             [&](Id x) { return in.letters[x]; });
      bool expected = same(t.gold);
      for (Id j = 0; j < 4; ++j) {
        const auto &x = *candidates[j];
        bool full = x.offered() && x.answer[k - 1], repeated = same(x.answer);
        rows[group][j].add(full, expected, repeated);
        if (all)
          rows[group + 4][j].add(full, expected, repeated);
      }
    }
  }
  void print(std::ostream &out, const char *kind) const {
    const char *names[] = {"stop",   "1",      "2",      "3",     "6",
                           "alpha1", "alpha2", "alpha3", "alpha6"};
    const char *methods[] = {"T", "E", "P", "J"};
    for (Id i = 0; i < rows.size(); ++i)
      for (Id j = 0; j < 4; ++j) {
        auto &x = rows[i][j];
        out << kind << '\t' << names[i] << '\t' << methods[j] << '\t' << x.total
            << '\t' << x.reached << '\t' << x.reference << '\t' << x.issued
            << '\t' << x.correct << '\n';
      }
  }
};

struct Returns {
  struct Row {
    Wide emitted = 0, real = 0, hits = 0, clear = 0;
  };
  std::array<std::array<Row, 8>, 4> rows{};
  std::array<const char *, 4> methods{"literal", "joint", "whole.literal",
                                      "whole.joint"};
  std::unordered_set<Tail, Hash> prior, within;
  std::vector<unsigned char> known;
  explicit Returns(const Input &in) : known(in.text.size()) {}
  void enter(const Input &in, Id p, Exposure e, const Alternatives &r) {
    if (e.visible == 1) {
      if (e.initial)
        prior.clear();
      else
        prior.insert(within.begin(), within.end());
      within.clear();
    }
    known[p] = r.one.reply.width >= horizon;
    if (e.visible >= horizon)
      within.insert(read(in.text, p - horizon));
  }
  void count(Id method, const Target &t, Exposure e, const Result &result,
             Id article_origin) {
    const Tail &x = result.answer;
    if (!result.offered() || !x.back())
      return;
    bool training = !article_origin || known.at(article_origin + horizon);
    Id k = training + 2 * prior.contains(x) + 4 * within.contains(x);
    require(k && (result.equal < horizon ||
                  k == t.training + 2u * t.earlier + 4u * t.same),
            "Inconsistent source for written six");
    auto &row = rows[method][k];
    ++row.emitted;
    row.real += t.six();
    row.hits += result.equal == horizon;
    row.clear += e.clear && e.separate;
  }
  void save(Path path) {
    std::ofstream out(path);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "method\tT\tE\tP\temitted\treal\thits\tseparate\n";
    for (Id m = 0; m < methods.size(); ++m)
      for (Id k = 0; k < 8; ++k) {
        auto &r = rows[m][k];
        out << methods[m] << '\t' << (k & 1) << '\t' << ((k >> 1) & 1) << '\t'
            << (k >> 2) << '\t' << r.emitted << '\t' << r.real << '\t' << r.hits
            << '\t' << r.clear << '\n';
      }
    out.close();
  }
};

template <bool whole> struct Focus {
  enum Cohort {
    All,
    Clear,
    Separate,
    Initial,
    Later,
    ShortHistory,
    LongHistory,
    Substantial,
    Alphabetic,
    Middle,
    Interior,
    Pair,
    Active,
    Supplied,
    Withheld,
    Known,
    Unknown,
    Absent,
    Reappears,
    FromE,
    FromP,
    NoShared,
    Unfamiliar,
    EarlierOrigin,
    CurrentOrigin,
    Stronger,
    Tied,
    Narrower,
    First,
    Cohorts
  };
  std::array<std::string, Cohorts> names{
      "all",          "clear",           "separate",
      "first",        "later",           "prior.1-63",
      "prior.64-511", "prior.512+",      "alpha",
      "middle",       "interior",        "visible.pair",
      "active",       "literal",         "silent",
      "known",        "unknown",         "unknown.new",
      "unknown.seen", "unknown.earlier", "unknown.within",
      "no-local-six", "unfamiliar-six",  "origin.E",
      "origin.P",     "stronger",        "tied",
      "narrower",     "article.first"};
  Report out;
  Id controls;
  Returns &copied;
  Events events;
  File<prose::Written> change;
  size_t index = 0;
  Id vocabulary, start = 0, selected_page = missing;
  std::vector<Id> last;
  Focus(const Files &f, const Input &in, Returns &reuse)
      : copied(reuse), change(f.source(whole ? "sixchange" : "change")),
        vocabulary(std::filesystem::file_size(f.index() / "counts") / 4 - 1),
        last(in.letters.size()) {
    for (auto &name : names) {
      out.insert(name);
      out.insert(name + ".over-P");
    }
    controls = out.rows.size();
    for (std::string label : {"all", "clear", "interior"})
      for (std::string name : {"E", "P", "S", "U", "J.over-E", "E.over-S",
                               "E.over-U", "short-P", "short-J"})
        out.insert(label + "." + name);
  }
  void visit(Id n, Id p, Exposure e, const Target &t, const Alternatives &a,
             const Local &l, const Input &in) {
    if (e.initial && e.visible == 1)
      start = p;
    last[in.text[p]] = p;
    auto &original = (whole ? three_whole : three_pages) ? a.three : a.one;
    Result base(whole ? original.whole : original.column, t);
    auto use_local = [&](Reply r) { return applies(r, original.reply, whole); };
    auto choose = [&](const Ballot &b) {
      return use_local(b.reply) ? Result(whole ? b.whole : b.column, t) : base;
    };
    bool active = use_local(a.joint.reply);
    Id witness = whole ? a.joint.reply.whole : a.joint.reply.column;
    Result y = choose(a.joint), within = choose(a.same),
           older = choose(a.prior);
    events.observe(in, p, e, t, {&base, &older, &within, &y});
    if (y.answer != base.answer) {
      require(index < change.size() && change[index].number == n &&
                  change[index].proposal == y.answer,
              "Exchange ledger mismatch");
      ++index;
    }
    copied.count(whole ? 2 : 0, t, e, base, 0);
    copied.count(whole ? 3 : 1, t, e, y, active ? witness : 0);
    auto record = [&](Cohort group) {
      out[2 * group].add(t, base, y, active);
      out[2 * group + 1].add(t, within, y);
    };
    record(All);
    if (e.clear) {
      record(Clear);
      if (e.separate)
        record(Separate);
    }
    if (e.initial)
      record(Initial);
    else {
      record(Later);
      record(e.earlier < 64    ? ShortHistory
             : e.earlier < 512 ? LongHistory
                               : Substantial);
    }
    Id x = t.gold[0], begin = p + 1 - e.visible;
    bool middle = e.visible >= 8 && t.remaining >= 8 && in.letters[x];
    bool interior = middle && in.letters[in.text[p - 1]] &&
                    in.letters[in.text[p]] && !e.centered;
    if (in.letters[x])
      record(Alphabetic);
    if (middle)
      record(Middle);
    if (interior)
      record(Interior);
    if (e.visible >= 2)
      record(Pair);
    if (active) {
      record(Active);
      record(witness < begin ? EarlierOrigin : CurrentOrigin);
      record(l.both.width > original.reply.width    ? Stronger
             : l.both.width == original.reply.width ? Tied
                                                    : Narrower);
      if (t.six() && t.page != selected_page) {
        record(First);
        selected_page = t.page;
      }
    }
    record(base.offered() ? Supplied : Withheld);
    if (x && x < vocabulary)
      record(Known);
    if (x >= vocabulary) {
      record(Unknown);
      if (last[x] < start)
        record(Absent);
      else {
        record(Reappears);
        record(last[x] < begin ? FromE : FromP);
      }
    }
    if (t.six()) {
      if (!t.earlier && !t.same)
        record(NoShared);
      if (std::any_of(t.gold.begin(), t.gold.end(),
                      [&](Id z) { return z >= vocabulary; }))
        record(Unfamiliar);
    }
    Result s = choose(a.shuffle), u = choose(a.other);
    // Use one fixed gate on both sides of the visibility comparison.
    // A partial ballot records an origin and width, not support counts.
    auto short_test = [&](Id row, const Ballot &full, Next q, Id mass) {
      auto regular =
          select(PairOnly, full, original) ? Result(full.column, t) : base;
      auto partial = use(PairOnly, q.width, original.reply.width)
                         ? Result({mass}, t)
                         : base;
      out[row].add(t, regular, partial, true, true);
    };
    Id j = controls;
    for (bool include : {true, e.clear, interior}) {
      if (include) {
        out[j].add(t, base, older, use_local(l.prior));
        out[j + 1].add(t, base, within, use_local(l.same));
        out[j + 2].add(t, base, s, use_local(l.shuffled));
        out[j + 3].add(t, base, u, use_local(l.foreign));
        out[j + 4].add(t, older, y);
        out[j + 5].add(t, s, older);
        out[j + 6].add(t, u, older);
        if (!whole) {
          short_test(j + 7, a.same, l.short_same, a.short_same);
          short_test(j + 8, a.joint, l.short_both, a.short_joint);
        }
      }
      j += 9;
    }
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Returns copied(input.in);
  Focus<false> study(f, input.in, copied);
  Focus<true> six(f, input.in, copied);
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &a, const Local &l) {
    copied.enter(input.in, p, e, a);
    study.visit(n, p, e, t, a, l, input.in);
    six.visit(n, p, e, t, a, l, input.in);
  });
  require(study.index == study.change.size() && six.index == six.change.size(),
          "Unscored changes");
  study.out.save(f.path("focus.tsv"));
  six.out.save(f.path("sixfocus.tsv"));
  copied.save(f.path("returns.tsv"));
  std::ofstream out(f.path("events.tsv"));
  out.exceptions(std::ios::badbit | std::ios::failbit);
  out << "ballot\tevent\tmethod\tcuts\treached\treference\tissued\tcorrect\n";
  study.events.print(out, "column");
  six.events.print(out, "whole");
  out.close();
}
