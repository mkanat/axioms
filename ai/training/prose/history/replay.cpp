// Score changes of origin in the two directions. Preserve the first reply
// on each side of a comparison whenever there is no new witness.
#include "evaluate.hpp"
#include "filter_scores.hpp"
#include "pivots.hpp"
#include "slot_scores.hpp"
using namespace history;

struct Replay {
  Report out;
  std::array<Id, PassCount> start;
  struct Fields {
    Id score, active, clear, supported, shifted, survivors;
  };
  std::array<Fields, PassCount> group;
  Id controls, conflict;
  std::array<Tail, PassCount> answers;
  Id directions;
  std::ofstream examples;
  std::array<std::array<Id, 3>, PassCount> page{};

  explicit Replay(const Files &f) : examples(f.path("examples.tsv")) {
    examples.exceptions(std::ios::badbit | std::ios::failbit);
    examples << "pass\teffect\tnumber\tposition\tproposal\tsecond\tj\twidth\n";
    for (Id k = 0; k < PassCount; ++k) {
      std::string label = names[k];
      auto &g = group[k];
      g.score = out.insert(label);
      g.active = out.insert(label + ".active");
      g.clear = out.insert(label + ".separate");
      g.supported = out.insert(label + ".supported");
      g.shifted = out.insert(label + ".shifted");
      g.survivors = out.insert(label + ".survived");
      start[k] = out.rows.size();
      for (int i = 3; i <= 5; ++i)
        out.insert(label + ".j" + std::to_string(i));
      for (int i = 2; i <= 4; ++i)
        out.insert(label + ".w" + std::to_string(i));
      page[k].fill(missing);
    }
    conflict = out.rows.size();
    for (std::string name : {"E", "P", "J"})
      out.insert("opposite." + name);
    controls = out.rows.size();
    for (std::string ctrl : {"S", "U", "P"}) {
      out.insert("T-E.over." + ctrl);
      out.insert("T-E.over." + ctrl + ".matched");
    }
    directions = out.rows.size();
    for (std::string local : {"E", "P", "J"})
      for (std::string rule : {"match", "longer", "pair"}) {
        out.insert(local + "." + rule + ".forward");
        out.insert(local + "." + rule + ".reverse");
        out.insert(local + "." + rule + ".both");
      }
  }

  void visit(Id n, Id p, Exposure e, const Target &t, const Alternatives &r,
             const std::array<Pivot, PassCount> &pivots,
             const Evaluation &input) {
    auto train = input.original.view();
    auto held = input.in.text.first(p + 1);
    auto shared = input.permuted.view().first(p - e.visible + 1);
    for (Id k = 0; k < PassCount; ++k) {
      auto &q = pivots[k];
      auto &g = group[k];
      auto &initial = k < ET    ? r.one
                      : k == ET ? r.prior
                      : k == PT ? r.same
                                : r.joint;
      auto text = k < TS ? held : k == TS ? shared : train;
      auto &answer = answers[k];
      answer = q.join(initial.column, text);
      Result a(initial.column, t), b(answer, t);
      out[g.score].add(t, a, b, q.origin);
      if (!q.origin)
        continue;
      out[g.active].add(t, a, b);
      out[start[k] + q.j - 3].add(t, a, b);
      out[start[k] + 3 + q.width - 2].add(t, a, b);
      if (q.votes >= 2 && 2 * q.votes > q.sites)
        out[g.supported].add(t, a, b);
      if (a.equal >= q.j)
        out[g.survivors].add(t, a, b);
      if (k >= ET) {
        Result control(q.join(initial.column, text, true), t);
        out[g.shifted].add(t, control, b);
        require(!(t.six() && t.training && b.equal == horizon),
                "Reverse pivot violates the training exposure check");
      }
      if (k <= TJ && t.six() && b.equal == horizon) {
        // Any complete matching six supplies the full proposed j-prefix
        // plus exactly the required 6-j positions, contradicting w < j.
        bool repeated = (k != TP && t.earlier) || (k != TE && t.same);
        require(!repeated, "Forward pivot violates the article exposure check");
      }
      if (e.clear && e.separate) {
        out[g.clear].add(t, a, b);
        if (t.six() && a.answer != b.answer &&
            (a.equal == horizon || b.equal == horizon)) {
          Id effect = a.equal == horizon ? 0 : t.novel() ? 2 : 1;
          if (page[k][effect] != t.page) {
            page[k][effect] = t.page;
            examples << names[k] << '\t' << effect << '\t' << n << '\t' << p
                     << '\t' << initial.reply.column << '\t' << q.origin << '\t'
                     << q.j << '\t' << q.width << '\n';
          }
        }
      }
    }
    for (Id k : {TE, TP, TJ}) {
      auto &a = pivots[k], &b = pivots[ET + k];
      if (!a.origin || !b.origin)
        continue;
      Result forward(answers[k], t), reverse(answers[ET + k], t);
      require(agreement(forward.answer, reverse.answer) < std::min(a.j, b.j),
              "Both fresh origins cannot have the same shorter opening");
      out[conflict + k].add(t, forward, reverse);
    }
    Id group_id = controls;
    for (Id c : {TS, TU, TP}) {
      auto &a = pivots[c], &b = pivots[TE];
      if (a.origin && b.origin) {
        Result ctrl(answers[c], t), proposed(answers[TE], t);
        out[group_id].add(t, ctrl, proposed);
        if (a.j == b.j && a.width == b.width && a.sites == b.sites)
          out[group_id + 1].add(t, ctrl, proposed);
      }
      group_id += 2;
    }
    Id id = directions;
    for (Id arm : {TE, TP, TJ}) {
      auto &source = arm == TE ? r.prior : arm == TP ? r.same : r.joint;
      for (Rule rule : {AtLeast, Longer, PairOnly}) {
        bool reverse = select(rule, source, r.one);
        Id which = reverse ? arm + ET : arm;
        if (pivots[which].origin) {
          Result a(reverse ? source.column : r.one.column, t);
          Result b(answers[which], t);
          out[id + reverse].add(t, a, b);
          out[id + 2].add(t, a, b);
        }
        id += 3;
      }
    }
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  File<Pivot> records(f.source("pivots"));
  Replay report(f);
  Slots slots(f);
  Filters filters(f);
  Evaluation input(f);
  size_t i = 0;
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &r, const Local &) {
    std::array<Pivot, PassCount> pivots{};
    while (i < records.size() && records[i].number == n) {
      auto &q = records[i++];
      require(q.pass < PassCount && q.origin && !pivots[q.pass].origin,
              "Invalid pivot record");
      pivots[q.pass] = q;
    }
    report.visit(n, p, e, t, r, pivots, input);
    slots.visit(n, p, e, t, r, input, pivots, report.answers);
    filters.visit(n, e, t, r.one, input.original.view(), input.in.letters);
  });
  require(i == records.size(), "Unscored pivot");
  report.examples.close();
  report.out.save(f.path("revisit.tsv"));
  slots.save(f);
  filters.save(f);
}
