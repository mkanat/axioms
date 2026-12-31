// Score offers made after marking the positions eligible for transfer.
#include "evaluate.hpp"
#include "roles.hpp"
#include <map>
using namespace history;
using namespace history::roles;

struct Study {
  File<Placement> proposed;
  File<prose::Written> elected, previous, changes;
  File<Id> variation;
  size_t i = 0, j = 0, k = 0, l = 0;
  Pair cumulative;
  std::array<Pair, Rules> totals{};
  std::map<std::string, Pair> groups;
  std::array<Id, Rules> first{};
  explicit Study(const Files &f)
      : proposed(f.source("roles")), elected(f.source("J-full")),
        previous(f.source("J-rest")), changes(f.source("J-elected")),
        variation(f.source("mobility")) {
    first.fill(missing);
  }

  void dependence(Id n, const Target &t, const Result &base,
                  const Result &opening, const Result &revision,
                  const Result &mark,
                  const std::array<Placement, Rules> &sites) {
    const auto &q = sites[Elected];
    require(l < changes.size() && changes[l].number == n &&
                changes[l].proposal == revision.answer,
            "Elected placement ledger differs");
    ++l;
    Id slot = q.position;
    const auto &a = base.answer, &b = opening.answer;
    bool prior = agreement(a, b) < slot;
    auto label = "J.elected.k" + std::to_string(slot + 1);
    auto record = [&](const std::string &detail) {
      groups[label + detail].add(t, opening, revision);
    };
    record("");
    record(prior ? ".prior" : ".same-prefix");
    if (!prior)
      return;
    bool changed = false;
    for (Id d = 1; d <= std::min(slot, q.left); ++d)
      changed |= a[slot - d] != b[slot - d];
    if (changed)
      record(".aligned");
    if (a[slot - 1] != b[slot - 1])
      record(".adjacent");
    if (!std::equal(a.begin() + slot, a.end(), b.begin() + slot))
      return;
    record(".only-prior");
    bool repeated = sites[Article].donor && sites[Article].position == slot &&
                    mark.answer[slot] == revision.answer[slot];
    record(repeated ? ".same-placement" : ".dependent");
    if (!(variation[n] & (1u << (10 + slot)))) {
      require(!repeated, "Unmarked position selected");
      record(".new-mark");
    }
  }

  void observe(Id n, Id p, Exposure e, const Target &t, const Ballot &one,
               const Evaluation &input) {
    Result base(one.column, t);
    bool new_vote = j < elected.size() && elected[j].number == n;
    Result opening(new_vote ? elected[j++].proposal : base.answer, t);
    bool old = k < previous.size() && previous[k].number == n;
    Result post(old ? previous[k++].proposal : base.answer, t);
    std::array<Placement, Rules> sites{};
    std::array<Tail, Rules> answers{};
    while (i < proposed.size() && proposed[i].number == n) {
      auto &q = proposed[i++];
      require(q.rule < Rules && !sites[q.rule].donor &&
                  q.position + 1 < horizon && q.left && q.right && q.donor,
              "Invalid role observation");
      auto local = q.rule == Other ? input.original.view()
                   : q.rule == Shuffled
                       ? input.permuted.view().first(p + 1 - e.visible)
                       : input.in.text.first(p + 1);
      auto &answer = answers[q.rule];
      answer = q.rule == Elected ? opening.answer : base.answer;
      require(q.donor < local.size() && answer[q.position + 1] &&
                  answer[q.position] != local[q.donor],
              "Unobserved or unchanged donor");
      answer[q.position] = local[q.donor];
      sites[q.rule] = q;
    }
    for (Id m = 0; m < Rules; ++m) {
      auto &before = m == Elected ? opening : base;
      if (!sites[m].donor) {
        answers[m] = before.answer;
        totals[m].add(t, before, before, false);
        continue;
      }
      Result after(answers[m], t);
      totals[m].add(t, before, after);
      std::string name = names[m];
      groups[name + ".active"].add(t, before, after);
      if (e.clear && e.separate)
        groups[name + ".separate"].add(t, before, after);
      if (t.six() && first[m] != t.page) {
        groups[name + ".first"].add(t, before, after);
        first[m] = t.page;
      }
      if (m == Elected && new_vote)
        groups["J.elected.changed"].add(t, opening, after);
    }
    Result mark(answers[Article], t), revision(answers[Elected], t);
    cumulative.add(t, base, revision, base.answer != revision.answer);
    if (sites[Elected].donor)
      dependence(n, t, base, opening, revision, mark, sites);
    if (old)
      require(mark.answer == post.answer,
              "Preselecting the same winning role changed the answer");
    if (!new_vote)
      require(mark.answer == revision.answer,
              "Unchanged opening produced a different placement");
    if (sites[Article].donor && !old)
      groups["J.mark.additional"].add(t, post, mark);
    if (sites[Article].displaced || sites[Rotate].displaced)
      groups["J.mark.displaced"].add(t, Result(answers[Rotate], t), mark);
    if (sites[Article].donor || sites[Elected].donor)
      groups["J.elected.over-mark"].add(t, mark, revision);
    if (sites[Article].donor)
      for (Id m = 1; m < Rules; ++m) {
        auto &a = sites[Article], &b = sites[m];
        if (!b.donor)
          continue;
        Result other(answers[m], t);
        std::string label = "J.mark.over." + std::string(names[m]);
        groups[label].add(t, other, mark);
        if (a.position == b.position && a.left == b.left && a.right == b.right)
          groups[label + ".matched"].add(t, other, mark);
      }
  }
  void save(const Files &f) {
    require(i == proposed.size() && j == elected.size() &&
                k == previous.size() && l == changes.size(),
            "Unread placements");
    std::ofstream out(f.path("placed.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    for (Id m = 0; m < Rules; ++m)
      totals[m].print(out, names[m]);
    cumulative.print(out, "J.combined");
    for (auto &[name, group] : groups)
      group.print(out, name);
    out.close();
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Study study(f);
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &a,
                  const Local &) { study.observe(n, p, e, t, a.one, input); });
  study.save(f);
}
