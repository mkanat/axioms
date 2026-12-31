// Place author choices beside already completed replies. The only training
// lookup remaining asks whether each complete proposed six ever occurred.
#include "../../overlap/lookup.hpp"
#include "../gap/score.hpp"
#include "record.hpp"
#include <iostream>
#include <map>

namespace {
using namespace reapply;
using gap_scoring::Panel;
constexpr Id ways = methods * 2;
constexpr std::array names{
    "one_whole",      "one_column",      "gap_whole",       "gap_column",
    "move_whole",     "move_column",     "one_whole_each",  "one_column_each",
    "gap_whole_each", "gap_column_each", "move_whole_each", "move_column_each",
    "author"};
constexpr std::array panels{
    "sample",       "first_whole",       "first_column",
    "sample_clear", "first_whole_clear", "first_column_clear"};
constexpr std::array lengths{1u, 2u, 3u, 6u, 7u};
constexpr std::array ends{"one", "two", "three", "six", "through_end"};
static_assert(names.size() == ways + 1);
constexpr std::array<std::array<Id, 2>, 20> contrasts{
    {{0, 6}, {1, 7}, {2, 8}, {3, 9}, {4, 10}, {5, 11}, {0, 2},
     {1, 3}, {2, 4}, {3, 5}, {6, 8}, {7, 9},  {8, 10}, {9, 11},
     {0, 1}, {2, 3}, {4, 5}, {6, 7}, {8, 9},  {10, 11}}};

struct Observation {
  Reply path;
  Id right = 0;
  bool fresh = false, repeat = false;
  bool complete() const { return path.back() && path.back() != missing; }
  void measure(Reply gold, const joint::Lookup &db,
               std::map<Reply, bool> &memorized) {
    while (right < horizon && path[right] == gold[right])
      ++right;
    if (complete()) {
      auto [it, added] = memorized.try_emplace(path);
      if (added)
        it->second = !db.contains(path);
      fresh = it->second;
    }
    for (Id i = 0; i < horizon && path[i] && path[i] != missing; ++i)
      for (Id d = 1; i + 2 * d <= horizon; ++d)
        if (std::equal(path.begin() + i, path.begin() + i + d,
                       path.begin() + i + d))
          repeat = true;
  }
};

struct Totals {
  std::array<Id, lengths.size()> n{}, hits{};
  Id full = 0, fresh = 0, correct_fresh = 0, repeated = 0, silent = 0,
     earlier = 0, different = 0;
  void add(const Observation &x, Id left, const Reply &direct) {
    for (Id i = 0; i < lengths.size(); ++i) {
      Id k = lengths[i];
      if (k >= 2 && k <= horizon && left < k)
        continue;
      ++n[i];
      hits[i] += x.right >= std::min(k, horizon);
    }
    full += x.complete();
    fresh += x.fresh;
    correct_fresh += x.fresh && x.right == horizon;
    repeated += x.repeat;
    silent += x.path.back() == missing;
    earlier += x.path.back() == 0;
    different += x.path != direct;
  }
  static void header(std::ostream &out) {
    out << "group\tmethod";
    for (auto k : ends)
      out << "\tn_" << k << "\tright_" << k;
    out << "\twrote_six\tfresh\tcorrect_"
           "fresh\trepeated\tsilence\tend\tdifferent\n";
  }
  void report(std::ostream &out, Id g, Id j) const {
    out << panels[g] << '\t' << names[j];
    for (Id i = 0; i < lengths.size(); ++i)
      out << '\t' << n[i] << '\t' << hits[i];
    out << '\t' << full << '\t' << fresh << '\t' << correct_fresh << '\t'
        << repeated << '\t' << silent << '\t' << earlier << '\t' << different
        << '\n';
  }
};

struct Movement {
  Id n = 0, reached = 0, original = 0, stayed = 0, strong = 0, same = 0,
     matches = 0, position = 0;
  void add(const Transcript &t, Id j, const Reply &gold) {
    ++n;
    auto &current = t.again[move_whole];
    original += gold[j] == t.x;
    reached += current[j] != 0 && current[j] != missing;
    stayed += current[j] == t.x;
    strong += (t.current >> j) & 1;
    same += (t.same_place >> j) & 1;
    matches += current[j] == gold[j] && current[j] && current[j] != missing;
    position += gold[j] != 0;
    if ((t.same_place & (1u << j)) && current[j] != t.x)
      throw std::runtime_error("The marked Mass differs from the prompt");
  }
  static void header(std::ostream &out) {
    out << "group\tevent\topenings\treached\tauthor_x\twriter_x\t"
           "confirmed\tconfirmed_same\tright_here\tauthor_here\n";
  }
  void report(std::ostream &out, Id g, const char *name) const {
    out << panels[g] << '\t' << name << '\t' << n << '\t' << reached << '\t'
        << original << '\t' << stayed << '\t' << strong << '\t' << same << '\t'
        << matches << '\t' << position << '\n';
  }
};

using Set = std::array<Observation, ways + 1>;
struct Scope {
  std::array<Totals, ways + 1> totals{};
  std::array<std::array<Panel, lengths.size()>, contrasts.size()> pairs{};
  Movement immediate, later, fixed, changed, exact, varied, unknown;
  std::array<Movement, outcomes> status{};

  void add(Id page, Id left, const Transcript &t, const Set &all,
           const Trace &trace) {
    for (Id k = 0; k <= ways; ++k)
      totals[k].add(all[k], left,
                    k == ways ? all[ways].path : t.direct[k % methods]);
    for (Id b = 0; b < contrasts.size(); ++b) {
      auto [before, after] = contrasts[b];
      auto &a = all[before], &z = all[after];
      for (Id s = 0; s < lengths.size(); ++s) {
        Id k = lengths[s];
        if (k >= 2 && k <= horizon && left < k)
          continue;
        k = std::min(k, horizon);
        bool difference =
            !std::equal(a.path.begin(), a.path.begin() + k, z.path.begin());
        pairs[b][s].add(page, a.right >= k, z.right >= k, difference);
      }
    }
    if (!t.mask)
      return;
    Id j = std::countr_zero(t.mask);
    auto &prior = t.direct[move_whole];
    if (j >= horizon || prior[j] != t.x)
      throw std::runtime_error("Bad marker");
    auto &truth = all[ways].path;
    if (!j) {
      immediate.add(t, j, truth);
      return;
    }
    later.add(t, j, truth);
    status.at(trace.status).add(t, j, truth);
    (trace.exact ? exact : varied).add(t, j, truth);
    if (trace.unknown)
      unknown.add(t, j, truth);
    auto agrees = std::equal(prior.begin(), prior.begin() + j,
                             t.again[move_whole].begin());
    (agrees ? fixed : changed).add(t, j, truth);
  }

  static void titles(std::ostream &overview, std::ostream &paired,
                     std::ostream &events) {
    Totals::header(overview);
    Movement::header(events);
    paired << "group\tbefore\tafter\thorizon\tn\tpages\tchanged\told\tnew\tgain"
              "\tloss\tup\tdown\tmax\tmin\n";
  }
  void report(std::ostream &summary, std::ostream &out, std::ostream &place,
              Id g) {
    for (Id k = 0; k <= ways; ++k)
      totals[k].report(summary, g, k);
    for (Id b = 0; b < contrasts.size(); ++b) {
      auto [a, z] = contrasts[b];
      for (Id i = 0; i < lengths.size(); ++i) {
        auto &p = pairs[b][i];
        p.close();
        require(p.n == totals[a].n[i] && p.before == totals[a].hits[i] &&
                    p.after == totals[z].hits[i] &&
                    p.before + p.gain == p.after + p.loss &&
                    p.changed >= p.gain + p.loss,
                "Totals disagree");
        out << panels[g] << '\t' << names[a] << '\t' << names[z] << '\t'
            << ends[i] << '\t' << p.n << '\t' << p.pages << '\t' << p.changed
            << '\t' << p.before << '\t' << p.after << '\t' << p.gain << '\t'
            << p.loss << '\t' << p.ahead << '\t' << p.behind << '\t' << p.high
            << '\t' << p.low << '\n';
      }
    }
    immediate.report(place, g, "immediate");
    later.report(place, g, "later");
    fixed.report(place, g, "later_same_prefix");
    changed.report(place, g, "later_changed_prefix");
    exact.report(place, g, "later_full_support");
    varied.report(place, g, "later_position_only");
    unknown.report(place, g, "later_unknown");
    for (Id k = 1; k < outcomes; ++k)
      status[k].report(place, g, descriptions[k]);
  }
};

void run(Source s, const Path &ledger, const Path &out) {
  Text actual(s.target());
  File<Id> pages(s.target() / "pages"), screen(s.table("overlap", "rows")),
      exposure(s.table("overlap", "six")), text(s.index() / "text"),
      counts(s.index() / "counts"), posts(s.index() / "positions");
  joint::Lookup db(text.view(), counts.view(), posts.view());
  File<Transcript> replies(ledger);
  File<Trace> traces(ledger.string() + ".trace");
  require(replies.size() == traces.size(), "Missing diagnostics");
  size_t at = 0;
  std::array<Scope, panels.size()> scopes{};
  Id r = 0;
  for (auto &item : replies.view()) {
    Id i = item.number;
    const auto &trace = traces[at++];
    require(trace.number == i && bool(item.mask) == bool(trace.status),
            "Different initial proposals");
    while (actual.starts[r + 1] - (r + 1) - 2 <= i)
      ++r;
    Id p = i + r + 2, left = actual.starts[r + 1] - p - 2;
    auto truth = after(actual.words.view(), p);
    bool clear = !screen[2 * r] && !screen[2 * r + 1];
    Set readings{};
    std::map<Reply, bool> memory;
    for (Id k = 0; k < methods; ++k) {
      if (item.direct[k][0] != item.again[k][0])
        throw std::runtime_error("First decision changed");
      readings[k].path = item.direct[k];
      readings[k + methods].path = item.again[k];
      if (k < move_whole)
        memory[item.direct[k]] = false;
    }
    readings[ways].path = truth;
    for (auto &choice : readings)
      choice.measure(truth, db, memory);
    if (readings[ways].fresh != (!exposure[i]) ||
        (left >= horizon) != readings[ways].complete())
      throw std::runtime_error("Independent exposure check differs");
    for (Id g = 0; g < 3; ++g)
      if (item.groups & (1u << g)) {
        scopes[g].add(pages[r], left, item, readings, trace);
        if (clear)
          scopes[g + 3].add(pages[r], left, item, readings, trace);
      }
  }

  std::ofstream summary(out / "summary"), events(out / "events"),
      pairs(out / "pairs");
  for (auto f : {&summary, &events, &pairs})
    f->exceptions(std::ios::badbit | std::ios::failbit);
  Scope::titles(summary, pairs, events);
  for (Id g = 0; g < scopes.size(); ++g)
    scopes[g].report(summary, pairs, events, g);
  summary.close();
  pairs.close();
  events.close();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split ledger out");
  run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
