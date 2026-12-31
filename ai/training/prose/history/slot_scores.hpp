// Conditional scores for supplying one position inside a proposed opening.
#pragma once
#include "evaluate.hpp"
#include "pivots.hpp"
#include "slot.hpp"

namespace history {
struct Slots {
  enum Test {
    Active,
    Clear,
    Separate,
    TwoSided,
    Broad,
    Repeated,
    Confirmed,
    Internal,
    Initial,
    Rare,
    Covered,
    Panel,
    Varies,
    Neighbors,
    Unchanged,
    Rest,
    RestRepeated,
    OnlyOne,
    CountTests
  };
  std::array<std::string, CountTests> labels{
      "active",   "clear",         "separate", "two-sided", "broad",
      "repeated", "confirmed",     "internal", "initial",   "rare",
      "covered",  "panel",         "varies",   "neighbors", "no-neighbors",
      "rest",     "rest-repeated", "one-vote"};
  struct Group {
    Id first, left, right;
    std::array<Id, CountTests> tests;
  };
  Report out;
  std::array<Group, SourceCount> groups;
  Id controls;
  struct Check {
    Id accept, eligible, agreed, rejected, first, second, same, separate;
  };
  std::array<Check, 3> cross{};
  File<Id> offsets, mobility;
  File<Slot> entries;
  size_t index = 0;
  std::ofstream examples;
  std::array<std::array<Id, 3>, SourceCount> pages{};
  struct Word {
    Wide n = 0, old = 0, both = 0, l = 0, r = 0, neither = 0;
    void add(Id gold, Id base, Id answer, Id left, Id right) {
      ++n;
      old += base == gold;
      both += answer == gold;
      l += left == gold;
      r += right == gold;
      neither += answer == gold && left != gold && right != gold;
    }
  };
  std::array<std::array<Word, CountTests>, SourceCount> words{};
  explicit Slots(const Files &f)
      : offsets(f.index() / "counts"), mobility(f.source("mobility")),
        entries(f.source("slots")), examples(f.path("slot-examples.tsv")) {
    examples.exceptions(std::ios::badbit | std::ios::failbit);
    examples << "source\teffect\tnumber\tposition\tproposal\tdonor\tk\tleft\tri"
                "ght\n";
    for (Id k = 0; k < SourceCount; ++k) {
      pages[k].fill(missing);
      auto &g = groups[k];
      std::string label = source_names[k];
      g.first = out.insert(label);
      g.left = out.insert(label + ".over-left");
      g.right = out.insert(label + ".over-right");
      for (Id i = 0; i < CountTests; ++i)
        g.tests[i] = out.insert(label + "." + labels[i]);
    }
    for (Id k = 0; k <= Joint; ++k) {
      std::string name = std::string(source_names[k]) + ".check.";
      cross[k] = {
          out.insert(name + "use"),     out.insert(name + "opportunity"),
          out.insert(name + "agreed"),  out.insert(name + "rejected"),
          out.insert(name + "forward"), out.insert(name + "reverse"),
          out.insert(name + "same"),    out.insert(name + "different")};
    }
    controls = out.rows.size();
    for (std::string name : {"P", "S", "U"}) {
      out.insert("E.over." + name);
      out.insert("E.over." + name + ".matched");
    }
  }
  void visit(Id n, Id p, Exposure e, const Target &t, const Alternatives &a,
             const Evaluation &input,
             const std::array<Pivot, PassCount> &pivots,
             const std::array<Tail, PassCount> &replies) {
    Result base(a.one.column, t);
    std::array<Tail, SourceCount> generated;
    std::array<Slot, SourceCount> selected{};
    while (index < entries.size() && entries[index].number == n) {
      auto &s = entries[index++];
      require(s.source < SourceCount && !selected[s.source].donor && s.donor,
              "Invalid slot record");
      selected[s.source] = s;
    }
    for (Id k = 0; k < SourceCount; ++k) {
      auto &g = groups[k];
      auto &s = selected[k];
      if (!s.donor) {
        out[g.first].add(t, base, base, false);
        continue;
      }
      auto text = k == Outside ? input.original.view()
                  : k == Permuted
                      ? input.permuted.view().first(p + 1 - e.visible)
                      : input.in.text.first(p + 1);
      auto fill = [&](Id at) {
        return Result(s.put(base.answer, text, at), t);
      };
      auto answer = fill(s.donor), l = fill(s.left_only),
           r = fill(s.right_only);
      generated[k] = answer.answer;
      out[g.first].add(t, base, answer);
      out[g.left].add(t, l, answer);
      out[g.right].add(t, r, answer);
      Id x = base.answer[s.position];
      Id bits = mobility[n] >> s.position;
      bool panel = a.one.reply.count() >= 2;
      bool pair = bits & 32u, rest = bits & 1024u;
      std::array<bool, CountTests> flags{
          true,
          e.clear,
          e.clear && e.separate,
          s.left >= 2 && s.right >= 2,
          s.left + s.right >= 4,
          s.occurrences >= 2,
          s.votes >= 2,
          s.left <= s.position,
          !s.position,
          offsets[x + 1] - offsets[x] < 4096,
          s.left >= s.position && s.right >= horizon - 1 - s.position,
          panel,
          bool(bits & 1),
          pair,
          panel && !pair,
          rest,
          rest && s.occurrences >= 2,
          panel && !(bits & 32768u)};
      if (flags[Covered] && k <= Joint && t.six() && answer.equal == horizon)
        require((k != Within && t.earlier) || (k != Earlier && t.same),
                "Covered replacement must imply an exposed six");
      for (Id i = 0; i < CountTests; ++i) {
        if (!flags[i])
          continue;
        out[g.tests[i]].add(t, base, answer);
        if (t.remaining > s.position)
          words[k][i].add(t.gold[s.position], x, text[s.donor],
                          text[s.left_only], text[s.right_only]);
      }
      if (flags[Separate] && t.six() &&
          (answer.equal == horizon || base.equal == horizon)) {
        Id effect = base.equal == horizon ? 0 : t.novel() ? 2 : 1;
        if (pages[k][effect] != t.page) {
          pages[k][effect] = t.page;
          examples << source_names[k] << '\t' << effect << '\t' << n << '\t'
                   << p << '\t' << a.one.reply.column << '\t' << s.donor << '\t'
                   << s.position << '\t' << s.left << '\t' << s.right << '\n';
        }
      }
    }
    // A slot may be confirmed by either direction, never by both.
    for (Id k = 0; k <= Joint; ++k) {
      auto &g = cross[k];
      auto &s = selected[k];
      auto &f = pivots[k], &b = pivots[ET + k];
      if (!s.donor || (!f.origin && !b.origin)) {
        out[g.accept].add(t, base, base, false);
        continue;
      }
      Result revised(generated[k], t);
      out[g.eligible].add(t, base, revised);
      bool first = f.origin && generated[k] == replies[k];
      bool second = b.origin && generated[k] == replies[ET + k];
      if (!first && !second) {
        out[g.accept].add(t, base, base, false);
        out[g.rejected].add(t, base, revised);
        continue;
      }
      require(first ? !second && s.position >= f.j : s.position < b.j,
              "Confirmation at impossible position");
      auto origin = k == Earlier  ? a.prior.reply.column
                    : k == Within ? a.same.reply.column
                                  : a.joint.reply.column;
      Id donor =
          first ? f.origin + s.position + 1 - f.j : origin + s.position + 1;
      require(donor <= p && input.in.text[donor] == input.in.text[s.donor],
              "Differing role witnesses");
      out[g.accept].add(t, base, revised);
      out[g.agreed].add(t, base, revised);
      out[first ? g.first : g.second].add(t, base, revised);
      out[donor == s.donor ? g.same : g.separate].add(t, base, revised);
    }
    Id j = controls;
    auto &b = selected[Earlier];
    for (Id k : {Within, Permuted, Outside}) {
      auto &c = selected[k];
      if (b.donor && c.donor && b.position == c.position) {
        Result v(generated[k], t), w(generated[Earlier], t);
        out[j].add(t, v, w);
        if (b.left == c.left && b.right == c.right && b.sites == c.sites)
          out[j + 1].add(t, v, w);
      }
      j += 2;
    }
  }
  void save(const Files &f) {
    require(index == entries.size(), "Unscored slot");
    examples.close();
    out.save(f.path("slots.tsv"));
    std::ofstream table(f.path("mass.tsv"));
    table.exceptions(std::ios::badbit | std::ios::failbit);
    table << "source\tgroup\tcuts\told\tboth\tleft\tright\tneither\n";
    for (Id k = 0; k < SourceCount; ++k)
      for (Id i = 0; i < CountTests; ++i) {
        auto &w = words[k][i];
        table << source_names[k] << '\t' << labels[i] << '\t' << w.n << '\t'
              << w.old << '\t' << w.both << '\t' << w.l << '\t' << w.r << '\t'
              << w.neither << '\n';
      }
    table.close();
  }
};
} // namespace history
