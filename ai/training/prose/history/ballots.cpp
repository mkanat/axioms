// Score the late choices only after all column votes are sealed.
#include "evaluate.hpp"
#include "selection.hpp"
#include "tie.hpp"
#include <map>
using namespace history;
using namespace history::ties;

struct Dispute {
  Id cuts = 0, right = 0, before = 0, after = 0, stop = 0, reached = 0, won = 0,
     lost = 0;
  void count(Id k, const Target &t, const Result &old, const Result &y) {
    ++cuts;
    if (t.remaining < k)
      return;
    ++right;
    stop += t.remaining == k;
    before += old.answer[k] == t.gold[k];
    after += y.answer[k] == t.gold[k];
    reached += old.equal >= k;
    won += y.equal > k;
    lost += old.equal > k;
  }
};

struct Ballots {
  File<Pick> records;
  File<prose::Written> phrase;
  size_t at = 0, previous = 0;
  std::array<Pair, Methods> totals{};
  std::array<std::array<Dispute, horizon>, Methods> dispute{};
  std::array<Id, Methods> first;
  std::map<std::string, Pair> conditional;
  std::vector<Result> answers;
  static constexpr std::array<Id, 8> main_methods{
      Article, Frame, Frequency, JointCount, AllLocal, Global, Full, TrainAny};
  std::array<Pair, main_methods.size()> plus;
  std::array<std::array<Pair, Methods>, main_methods.size()> shared;
  static constexpr std::array<Id, 5> controls{TrainAny, PriorFull, WithinFull,
                                              ShuffleFull, OtherFull};
  std::array<Pair, controls.size()> complete;
  Pair residual;
  explicit Ballots(const Files &f)
      : records(f.source("ties")), phrase(f.source("J-phrase")) {
    first.fill(missing);
  }

  void observe(Id n, Exposure e, const Target &t, const Alternatives &a,
               View train) {
    Result base(a.one.column, t);
    Wide changed = 0;
    answers.assign(Methods, base);
    while (at < records.size() && records[at].number == n) {
      auto &v = records[at++];
      require(v.methods && (v.methods & all) == v.methods &&
                  !(changed & v.methods) && v.origin &&
                  a.one.reply.count() >= 2,
              "Invalid tied vote");
      Result pick(read(train, v.origin), t);
      Id k = agreement(base.answer, pick.answer);
      require(k < horizon && (base.answer[k] || v.methods == (1u << Allow)),
              "A tied End was not preserved");
      require(!t.six() || t.training || pick.equal < horizon,
              "Training reply missing from the overlap index");
      for (Wide m = v.methods; m; m &= m - 1) {
        Id j = std::countr_zero(m);
        answers[j] = pick;
        dispute[j][k].count(k, t, base, pick);
      }
      changed |= v.methods;
    }
    Id x = base.answer[0];
    if (previous < phrase.size() && phrase[previous].number == n)
      x = phrase[previous++].proposal[0];
    require(answers[Allow].answer[0] == x, "First columns disagree");
    bool active = applies(a.joint.reply, a.one.reply);
    Result local(active ? a.joint.column : a.one.column, t);
    for (Id j = 0; j < main_methods.size(); ++j) {
      Id arm = main_methods[j];
      plus[j].add(t, local, active ? local : answers[arm],
                  !active && (changed & (Wide{1} << arm)));
      if (changed & (Wide{1} << arm))
        for (Wide other = changed ^ (Wide{1} << arm); other;
             other &= other - 1) {
          Id i = std::countr_zero(other);
          shared[j][i].add(t, answers[i], answers[arm]);
        }
    }
    for (Id j = 0; j < controls.size(); ++j)
      complete[j].add(t, answers[controls[j]], answers[Full]);
    residual.add(t, active ? local : answers[TrainAny],
                 active ? local : answers[Full], !active);
    for (Id i = 0; i < Methods; ++i) {
      auto &y = answers[i];
      bool use = changed & (Wide{1} << i);
      totals[i].add(t, base, y, use);
      if (!use)
        continue;
      if (i == Article || i == Frame || i == Allow || i == JointCount ||
          i == Frequency || i == Full || i == TrainAny) {
        std::string label = ties::labels[i];
        conditional[label + ".active"].add(t, base, y);
        if (e.clear && e.separate)
          conditional[label + ".separate"].add(t, base, y);
        if (t.six() && t.page != first[i]) {
          conditional[label + ".first-cut"].add(t, base, y);
          first[i] = t.page;
        }
        Id k = agreement(base.answer, y.answer);
        conditional[label + ".k" + std::to_string(k + 1)].add(t, base, y);
      }
    }
  }
  void save(const Files &f) {
    require(at == records.size() && previous == phrase.size(),
            "Unread ties or first-column replies");
    std::ofstream out(f.path("ballots.tsv")), detail(f.path("disputes.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    detail.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    detail << "comparison\tk\tcuts\tavailable\tending\tbase\thits\treached\tgai"
              "ns\tlosses\n";
    for (Id i = 0; i < Methods; ++i) {
      totals[i].print(out, ties::labels[i]);
      for (Id k = 0; k < horizon; ++k) {
        auto &r = dispute[i][k];
        detail << ties::labels[i] << '\t' << k + 1 << '\t' << r.cuts << '\t'
               << r.right << '\t' << r.stop << '\t' << r.before << '\t'
               << r.after << '\t' << r.reached << '\t' << r.won << '\t'
               << r.lost << '\n';
      }
    }
    for (Id j = 0; j < main_methods.size(); ++j) {
      std::string label = ties::labels[main_methods[j]];
      plus[j].print(out, "history-plus-" +
                             (label[0] == 'J' ? label.substr(2) : label));
      for (Id i = 0; i < Methods; ++i)
        shared[j][i].print(out, label + ".over." + ties::labels[i]);
    }
    for (Id j = 0; j < controls.size(); ++j)
      complete[j].print(out, "J.full.minus." +
                                 std::string(ties::labels[controls[j]]));
    residual.print(out, "history-plus-full.minus.T.any");
    for (auto &[label, counts] : conditional)
      counts.print(out, label);
    out.close();
    detail.close();
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Ballots study(f);
  input.visit(
      [&](Id n, Id, Exposure e, const Target &t, const Alternatives &a,
          const Local &) { study.observe(n, e, t, a, input.original.view()); });
  study.save(f);
}
