// Condition on the same complete set of matching training alternatives.
#pragma once
#include "evaluate.hpp"
#include "restrict.hpp"

namespace history {
struct Filters {
  enum Field {
    Eligible,
    Active,
    Separate,
    Equal,
    Fewer,
    Kept,
    Removed,
    Same,
    EarlierMass,
    AbsentMass,
    End,
    FirstTie,
    FirstUnique,
    Indirect,
    Fields
  };
  struct Arm {
    Id first;
  };
  Report out;
  File<Filter> decisions;
  size_t at = 0;
  std::array<Arm, Criteria> groups{};
  Id pairs;
  static constexpr std::array<std::pair<Criterion, Criterion>, 10> contrasts{
      {{PhraseE, PhraseP},
       {PhraseE, PhraseS},
       {PhraseE, PhraseU},
       {PhraseE, AnyOrderE},
       {PhraseE, MassE},
       {RareE, RareP},
       {RareE, RareU},
       {RareE, RareAll},
       {PhraseJ, PhraseP},
       {RareJ, RareP}}};
  explicit Filters(const Files &f) : decisions(f.source("filters")) {
    for (Id i = 0; i < Criteria; ++i) {
      groups[i].first = out.rows.size();
      for (std::string label : {"eligible", "active", "separate", "equal",
                                "fewer", "kept", "removed", "same", "known",
                                "absent", "end", "tie", "unique", "indirect"})
        out.insert(criterion_names[i] + std::string(".") + label);
    }
    pairs = out.rows.size();
    for (auto [x, y] : contrasts) {
      std::string name =
          criterion_names[x] + std::string(".over.") + criterion_names[y];
      out.insert(name);
      out.insert(name + ".matched");
      out.insert(name + ".indirect");
    }
  }

  void visit(Id n, Exposure e, const Target &t, const Ballot &original,
             View training, Marks letters) {
    auto &a = original.reply;
    if (a.count() < 2)
      return;
    std::array<Filter, Criteria> selected{};
    while (at < decisions.size() && decisions[at].number == n) {
      auto &b = decisions[at++];
      require(b.method < Criteria && !selected[b.method].origin && b.origin &&
                  b.retained && b.retained < a.n && b.support <= a.first_votes,
              "Invalid filter ballot");
      selected[b.method] = b;
    }
    Result base(original.column, t);
    std::array<Tail, Criteria> answers;
    std::array<bool, Criteria> indirect{};
    for (Id k = 0; k < Criteria; ++k) {
      auto &b = selected[k];
      Id j = groups[k].first;
      auto &answer = answers[k];
      answer = b.origin ? read(training, b.origin) : base.answer;
      Result alt(answer, t);
      out[j + Eligible].add(t, base, alt, b.origin);
      if (!b.origin)
        continue;
      require(!(t.six() && alt.equal == horizon && !t.training),
              "A training witness must imply an exposed answer");
      out[j + Active].add(t, base, alt);
      if (e.clear && e.separate)
        out[j + Separate].add(t, base, alt);
      out[j + (b.support == a.first_votes ? Equal : Fewer)].add(t, base, alt);
      out[j + (b.kept ? Kept : Removed)].add(t, base, alt);
      auto kind = answer[0] == base.answer[0] ? Same
                  : !answer[0]                ? End
                  : (b.presence & 1)          ? EarlierMass
                                              : AbsentMass;
      out[j + kind].add(t, base, alt);
      if (kind == AbsentMass && !b.presence && letters[answer[0]]) {
        indirect[k] = true;
        out[j + Indirect].add(t, base, alt);
      }
      if (kind != Same)
        out[j + ((a.flags & 4) ? FirstTie : FirstUnique)].add(t, base, alt);
    }
    Id index = pairs;
    for (auto [x, y] : contrasts) {
      Result old(answers[y], t), revised(answers[x], t);
      out[index].add(t, old, revised);
      auto &u = selected[x], &v = selected[y];
      if (u.origin && v.origin && u.retained == v.retained &&
          u.support == v.support)
        out[index + 1].add(t, old, revised);
      if (indirect[x])
        out[index + 2].add(t, old, revised);
      index += 3;
    }
  }

  void save(const Files &f) {
    require(at == decisions.size(), "Unscored training alternative");
    out.save(f.path("filters.tsv"));
  }
};
} // namespace history
