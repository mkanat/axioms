// Read the hidden choices only after issuing the full set of tied decisions.
#include "rank.hpp"
#include <iostream>
#include <map>

namespace {
using namespace shapes;
constexpr Id short_rule = methods, three_rule = methods + 1;
constexpr Id strong_rule = methods + 2, total = methods + 3;
using Results = std::array<Id, total>;
using Name = std::string_view;
Name label(Id j) {
  if (j < methods)
    return labels[j];
  return std::array{"short", "three", "strong"}[j - methods];
}

struct Result {
  Id correct = 0, changed = 0, gain = 0, loss = 0, up = 0, down = 0;
  int delta = 0, high = 0, low = 0;
  void close() {
    up += delta > 0;
    down += delta < 0;
    high = std::max(high, delta);
    low = std::min(low, delta);
    delta = 0;
  }
  void add(Id wanted, Id literal, Id y) {
    correct += y == wanted;
    if (literal == y)
      return;
    ++changed;
    gain += y == wanted;
    loss += literal == wanted;
    delta += int(y == wanted) - int(literal == wanted);
  }
};

struct Group {
  Id n = 0, pages = 0, prior = missing, base = 0, possible = 0;
  std::array<Result, total> rows;

  void add(Id page, Id truth, const Results &answers, bool feasible,
           Id reference = first) {
    ++n;
    if (prior != page) {
      prior = page;
      ++pages;
      for (auto &x : rows)
        x.close();
    }
    possible += feasible;
    base += answers[reference] == truth;
    for (Id i = 0; i < total; ++i)
      rows[i].add(truth, answers[reference], answers[i]);
  }
  void show(Name name, bool has_strong) {
    for (Id j = 0; j < total; ++j) {
      if (j == strong_rule && !has_strong)
        continue;
      auto &x = rows[j];
      x.close();
      require(x.correct + x.loss == base + x.gain, "Inconsistent counts");
      std::cout << name << '\t' << label(j) << '\t' << pages << '\t' << n
                << '\t' << possible << '\t' << base << '\t' << x.correct << '\t'
                << x.changed << '\t' << x.gain << '\t' << x.loss << '\t' << x.up
                << '\t' << x.down << '\t' << x.high << '\t' << x.low << '\n';
    }
  }
};

struct Data {
  Text train, target;
  File<Id> pages, overlap;
  File<uint8_t> alphabet;
  File<Literal> one, three;
  File<std::array<Id, 6>> ties;
  File<Written> strong;
  Reading all;
  File<Decisions> decisions;
  bool pilot, has_strong;

  Data(Source s, const Path &work, const Path &ref, bool small)
      : train(s.index()), target(s.target()), pages(s.target() / "pages"),
        overlap(s.table("overlap", "rows")), alphabet(s.target() / "letters"),
        one(s.table("literal", "one")), three(s.table("literal", "three")),
        ties(s.table("literal", "ties")), strong(ref), all(work),
        decisions(work / "choices"), pilot(small), has_strong(!small) {
    require(target.tokens() == one.size() && one.size() == three.size() &&
                ties.size() == one.size() && pages.size() == target.rows() &&
                overlap.size() == 2 * pages.size() &&
                all.requests.frames.size() == decisions.size(),
            "Inconsistent openings");
  }

  Id word(Id p) const { return p ? train.words[p + 1] : missing; }

  void run() const {
    std::map<Name, Group> report;
    auto &whole = report["all"];
    Id frame = 0, last = missing, lead = 0;
    auto frames = all.requests.frames.view();
    for (Id r = 0; r < target.rows(); ++r) {
      Id page = pages[r];
      if (!sample(page, pilot))
        continue;
      bool clear = !overlap[2 * r] && !overlap[2 * r + 1];
      auto row = target.row(r);
      for (Id cut = 1; cut <= row.size(); ++cut) {
        Id i = target.starts[r] + cut - r - 3;
        auto a = one[i];
        bool eligible = cut >= length && (a.flags & 4) && a.width &&
                        a.width < length && a.n <= cap;
        if (eligible != (frame < frames.size() && frames[frame].request == i))
          throw std::runtime_error("Different eligibility");
        Id literal = word(a.column), strong_y = literal;
        while (lead < strong.size() && strong[lead].number < i)
          ++lead;
        if (lead < strong.size() && strong[lead].number == i)
          strong_y = strong[lead].proposal.front();
        Results offered{};
        offered.fill(literal);
        offered[short_rule] = word(ties[i][1]);
        offered[three_rule] = word(three[i].column);
        offered[strong_rule] = strong_y;
        Id truth = cut == row.size() ? 0 : row[cut];
        if (!eligible) {
          whole.add(page, truth, offered, literal == truth);
          continue;
        }
        auto &f = frames[frame];
        if (!std::ranges::equal(f.visible, row.first(cut).last(length)))
          throw std::runtime_error("Incorrect prefix");
        auto choice = decisions[frame++];
        for (Id m = 0; m < methods; ++m) {
          if (choice[m] >= f.n)
            throw std::runtime_error("Invalid outcome");
          offered[m] = all.requests.options[f.begin + choice[m]].mass;
        }
        bool possible = false, contains_short = false, contains_strong = false;
        bool lexical =
            std::ranges::all_of(f.visible, [&](Id x) { return alphabet[x]; });
        bool pairs_ok = true, endpoints_ok = true, complete = true;
        for (Id j = f.begin; j < f.begin + f.n; ++j) {
          Id y = all.requests.options[j].mass;
          auto &e = all.evidence[j];
          possible |= y == truth;
          contains_short |= y == offered[short_rule];
          contains_strong |= y == strong_y;
          lexical &= bool(alphabet[y]);
          pairs_ok &= occupied(e.seen.single) == length;
          endpoints_ok &= e.seen.joint[0] > 0;
          complete &= occupied(e.seen.joint) == pairs;
        }
        if (!contains_short || offered[first] != literal)
          throw std::runtime_error("Wrong literal comparison");
        whole.add(page, truth, offered, possible);
        auto add = [&](Name name, Id reference = first) {
          report[name].add(page, truth, offered, possible, reference);
        };
        add("ties");
        add("ties_vs_singles", singles);
        add("ties_vs_short", short_rule);
        if (has_strong)
          add("ties_vs_strong", strong_rule);
        if (clear)
          add("clear");
        if (last != page) {
          last = page;
          add("first_on_page");
        }
        if (lexical)
          add("lexical");
        if (possible)
          add("answer_among_ties");
        if (contains_strong && has_strong)
          add("strong_among_ties", strong_rule);
        if (f.n == 2)
          add("two");
        if (a.first_votes >= 2)
          add("multiple_sites");
        if (pairs_ok && endpoints_ok) {
          add("pairs_and_adjacent");
          if (clear)
            add("pairs_and_adjacent_clear");
          if (lexical)
            add("pairs_and_adjacent_lexical");
        }
        if (complete)
          add("saturated");
        if (!complete && pairs_ok && endpoints_ok)
          add("unresolved_pairs");
        add(std::array{"zero", "w1", "w2", "w3", "w4"}[a.width]);
      }
    }
    require(frame == frames.size(), "Unassigned forecasts");
    std::cout << "group\tmethod\tpages\tn\tpossible\tbase\tcorrect\tchanged"
                 "\tgain\tloss\tpages_up\tpages_down\tmax_page\tmin_page\n";
    for (auto &[name, g] : report)
      g.show(name, has_strong);
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 6, "Expected base, split, working area, reference, pilot");
  Data({argv[1], argv[2]}, argv[3], argv[4], std::stoi(argv[5])).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
