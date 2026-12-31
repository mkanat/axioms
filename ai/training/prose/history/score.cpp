// Quantify direct reuse, exposure, and what different visible histories add.
#include "evaluate.hpp"
using namespace history;

struct First {
  Result c, w;
  First(const Target &t, const Ballot &a) : c(a.column, t), w(a.whole, t) {}
};

struct Menu {
  Id first;
  explicit Menu(Report &out, std::string name) {
    first = out.insert(name + ".only");
    out.insert(name + ".whole");
    for (std::string comp : {"one", "three"})
      for (auto rule : labels)
        out.insert(name + "." + comp + "." + rule);
  }

  void visit(Report &out, const Target &t, const Alternatives &r,
             const First &one, const First &three, const Ballot &local) const {
    Id i = first;
    First proposal(t, local);
    out[i++].add(t, one.c, proposal.c);
    out[i++].add(t, one.w, proposal.w);
    auto adjust = [&](const Ballot &base, const First &literal) {
      for (Id j = 0; j < RuleCount; ++j) {
        bool active = select(static_cast<Rule>(j), local, base);
        out[i++].add(t, literal.c, active ? proposal.c : literal.c, active);
      }
    };
    adjust(r.one, one);
    adjust(r.three, three);
  }
};

struct Matched {
  Id first;
  explicit Matched(Report &out, const std::string &name) {
    first = out.rows.size();
    for (int i = 1; i <= 5; ++i) {
      auto key = name + ".w" + std::to_string(i);
      out.insert(key);
      out.insert(key + ".equal");
      out.insert(key + ".single");
    }
  }
  void visit(Report &out, const Target &t, const Ballot &base,
             const Ballot &a) const {
    if (!a.reply.width || a.reply.width != base.reply.width)
      return;
    Id index = first + (std::min(a.reply.width, 5u) - 1) * 3;
    Result x(base.column, t), y(a.column, t);
    out[index].add(t, x, y);
    if (base.reply.n == a.reply.n) {
      out[index + 1].add(t, x, y);
      if (a.reply.n == 1)
        out[index + 2].add(t, x, y);
    }
  }
};

struct Survey {
  Report out;
  Id whole = out.insert("one.whole"), third = out.insert("three"),
     third_whole = out.insert("three.whole");
  Menu prior{out, "earlier"}, same{out, "same"}, joint{out, "joint"},
      shuffle{out, "shuffle"}, other{out, "other"};
  Matched one_prior{out, "one-earlier"}, same_prior{out, "same-earlier"},
      shuffled_prior{out, "shuffle-earlier"},
      foreign_prior{out, "other-earlier"};
  Id same_first = out.insert("same.include-short"),
     both_first = out.insert("joint.include-short"),
     prior_only = out.insert("earlier.when-available"),
     both_only = out.insert("joint.when-available"),
     all_available = out.insert("earlier.shared-support"),
     all_available_other = out.insert("other.shared-support"),
     all_available_shuffle = out.insert("shuffle.shared-support");
  Id whole_rules, exposure;
  Survey() {
    whole_rules = out.rows.size();
    for (std::string comp : {"one", "three"})
      for (auto rule : labels)
        out.insert("joint." + comp + ".whole." + rule);
    exposure = out.rows.size();
    for (int i = 0; i < 8; ++i) {
      auto name = std::string("observed.") + (i & 1 ? "T" : "-") +
                  (i & 2 ? "E" : "-") + (i & 4 ? "P" : "-");
      out.insert(name);
      out.insert(name + ".clear");
      out.insert(name + ".separate");
    }
  }
  void visit(const Target &t, Exposure e, const Alternatives &r) {
    First a(t, r.one), b(t, r.three);
    Id line = whole_rules;
    Result proposal(r.joint.whole, t);
    for (auto *reference : {&r.one, &r.three}) {
      Result base(reference->whole, t);
      for (Id i = 0; i < RuleCount; ++i) {
        bool active = select(static_cast<Rule>(i), r.joint, *reference);
        out[line++].add(t, base, active ? proposal : base, active);
      }
    }
    out[whole].add(t, a.c, a.w);
    out[third].add(t, a.c, b.c);
    out[third_whole].add(t, a.c, b.w);
    prior.visit(out, t, r, a, b, r.prior);
    same.visit(out, t, r, a, b, r.same);
    joint.visit(out, t, r, a, b, r.joint);
    shuffle.visit(out, t, r, a, b, r.shuffle);
    other.visit(out, t, r, a, b, r.other);
    one_prior.visit(out, t, r.one, r.prior);
    same_prior.visit(out, t, r.same, r.prior);
    shuffled_prior.visit(out, t, r.shuffle, r.prior);
    foreign_prior.visit(out, t, r.other, r.prior);
    out[same_first].add(t, Result(r.same.column, t), Result({r.short_same}, t),
                        true, true);
    out[both_first].add(t, Result(r.joint.column, t),
                        Result({r.short_joint}, t), true, true);
    Result y(r.prior.column, t), z(r.joint.column, t);
    if (y.offered())
      out[prior_only].add(t, a.c, y);
    if (z.offered())
      out[both_only].add(t, a.c, z);
    if (y.offered() && r.other.reply.width && r.shuffle.reply.width) {
      out[all_available].add(t, a.c, y);
      out[all_available_other].add(t, a.c, Result(r.other.column, t));
      out[all_available_shuffle].add(t, a.c, Result(r.shuffle.column, t));
    }
    if (t.six()) {
      Id k = exposure + 3 * (t.training + 2 * t.earlier + 4 * t.same);
      out[k].add(t, a.c, z);
      if (e.clear) {
        out[k + 1].add(t, a.c, z);
        if (e.separate)
          out[k + 2].add(t, a.c, z);
      }
    }
  }
};
int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Survey survey;
  Evaluation input(f);
  input.visit([&](Id, Id, Exposure e, const Target &t, const Alternatives &r,
                  const Local &) { survey.visit(t, e, r); });
  survey.out.save(f.path("direct.tsv"));
}
