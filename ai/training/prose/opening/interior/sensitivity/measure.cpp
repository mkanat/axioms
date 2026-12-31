// Only this pass reads the author's continuation. Edits are scored against
// the original reference to measure dependence on the original observation.
#include "format.hpp"
#include <iomanip>
#include <map>
#include <set>

namespace probe {
using Total = std::uint64_t;
constexpr const char *names[] = {"tie", "mass", "reverse", "equal"};

struct Replies {
  Header h{};
  std::vector<Reply> candidates;
  std::vector<Record> trials;

  void read(std::istream &f, const Original &o) {
    f.read(reinterpret_cast<char *>(&h), sizeof(h));
    require(h.number == o.number && h.n + h.start + o.z == o.cut &&
                (!h.n || h.start >= std::max(Id(5), o.width + o.a)) &&
                h.leaders >= 2 && h.leaders <= h.proposals,
            "Inconsistent header");
    candidates.resize(h.proposals);
    f.read(reinterpret_cast<char *>(candidates.data()),
           candidates.size() * sizeof(Reply));
    trials.resize(h.n);
    if (h.n)
      f.read(reinterpret_cast<char *>(trials.data()), h.n * sizeof(Record));
    for (Id k = 0; k < n_arms; ++k)
      require(h.original[k] < h.leaders &&
                  candidates[h.original[k]] == o.replies[arm[k]],
              "Different prior reply");
  }
};

struct Reference {
  Reply words{};
  bool six = false;
  Id page;
  bool first, clear, unseen, was_return, now_return, another;
  Reference(const Original &o, Span row, Id page, bool first, bool clear,
            Id exposed, bool was_return)
      : page(page), first(first), clear(clear), unseen(!exposed),
        was_return(was_return), now_return(o.step < horizon),
        another(o.best >= 2 && o.best > std::max(o.left, o.right)) {
    auto left = row.subspan(o.cut);
    six = left.size() >= horizon;
    require((exposed == missing) == !six, "Different reference length");
    for (Id i = 0; i < horizon && i < left.size(); ++i)
      words[i] = left[i];
  }
};

struct Ceiling {
  Total n = 0, any = 0, leading = 0, edge = 0, changed = 0, gained = 0,
        lost = 0, one = 0, edge_up = 0, edge_down = 0, tie_up = 0, tie_down = 0;
  std::array<Total, n_arms> correct{};
  std::map<Id, int> articles, frames;

  void add(const Original &o, const Reference &r, const Header &h, bool present,
           bool possible, bool literal) {
    ++n;
    any += present;
    leading += possible;
    bool old = o.replies[0] == r.words, now = o.replies[1] == r.words;
    edge += old;
    changed += o.replies[0] != o.replies[1];
    gained += now && !old;
    lost += old && !now;
    one += literal;
    edge_up += old && !literal;
    edge_down += literal && !old;
    tie_up += now && !literal;
    tie_down += literal && !now;
    int d = int(now) - int(old);
    if (d) {
      articles[r.page] += d;
      frames[h.frame] += d;
    }
    for (Id k = 0; k < n_arms; ++k)
      correct[k] += o.replies[arm[k]] == r.words;
  }
  void show(const std::string &name) const {
    require(correct[0] + lost == edge + gained && correct[0] <= leading &&
                correct[0] + tie_down == one + tie_up &&
                edge + edge_down == one + edge_up && edge <= leading &&
                leading <= any && any <= n,
            "Bad availability counts");
    std::cout << "offers " << name << ' ' << n << ' ' << any << ' ' << leading
              << ' ' << edge;
    for (auto z : correct)
      std::cout << ' ' << z;
    std::cout << ' ' << changed << ' ' << gained << ' ' << lost;
    for (auto group : {&articles, &frames}) {
      Id up = 0, down = 0;
      int highest = 0, lowest = 0;
      for (auto p : *group) {
        up += p.second > 0;
        down += p.second < 0;
        highest = std::max(highest, p.second);
        lowest = std::min(lowest, p.second);
      }
      std::cout << ' ' << up << ' ' << down << ' ' << highest << ' ' << lowest;
    }
    std::cout << ' ' << one << ' ' << edge_up << ' ' << edge_down << ' '
              << tie_up << ' ' << tie_down << '\n';
  }
};

// The same opening has many permitted edits. Retain counts before pooling.
struct Within {
  Id changed = 0, first = 0, first_gain = 0, first_loss = 0, gains = 0,
     losses = 0;
  void include(const Reply &a, const Reply &b, const Reference &r) {
    if (a == b)
      return;
    ++changed;
    if (a.front() != b.front()) {
      ++first;
      first_loss += a.front() == r.words.front();
      first_gain += b.front() == r.words.front();
    }
    if (r.six) {
      losses += a == r.words;
      gains += b == r.words;
    }
  }
};

struct Aggregate {
  Total edits = 0, cuts = 0, changed = 0, affected = 0, first = 0,
        any_first = 0, first_gain = 0, first_loss = 0, edits6 = 0, cuts6 = 0,
        correct6 = 0, changed6 = 0, affected6 = 0, gain6 = 0, loss6 = 0,
        possible = 0, fragile = 0;
  double avg_changed = 0, avg_gain = 0, avg_loss = 0;

  void add(const Within &x, Id count, bool six, bool before) {
    ++cuts;
    edits += count;
    changed += x.changed;
    affected += !!x.changed;
    first += x.first;
    any_first += !!x.first;
    first_gain += x.first_gain;
    first_loss += x.first_loss;
    if (!six)
      return;
    ++cuts6;
    edits6 += count;
    correct6 += before;
    changed6 += x.changed;
    affected6 += !!x.changed;
    gain6 += x.gains;
    loss6 += x.losses;
    possible += !!x.gains;
    fragile += !!x.losses;
    // Sum the expectation under a uniform choice within each opening.
    avg_changed += double(x.changed) / count;
    avg_gain += double(x.gains) / count;
    avg_loss += double(x.losses) / count;
  }

  void show(const char *group, const char *name) const {
    if (!edits)
      return;
    require(fragile <= correct6 && correct6 + possible <= cuts6 &&
                changed <= edits && first <= changed,
            "Bad perturbation counts");
    std::cout << "edit " << group << ' ' << name;
    for (Total x : {cuts, edits, affected, changed, any_first, first,
                    first_gain, first_loss, cuts6, edits6, correct6, affected6,
                    changed6, possible, fragile, gain6, loss6})
      std::cout << ' ' << x;
    std::cout << ' ' << avg_changed << ' ' << avg_gain << ' ' << avg_loss
              << '\n';
  }
};

enum Kind : Id {
  all,
  first_page,
  beginning,
  later,
  clean,
  unseen,
  shifted,
  returning,
  letters,
  rare,
  far,
  once,
  many,
  unmatched,
  stable_mass,
  stable_ends,
  active_shift,
  word_shift,
  used_shift,
  active_clear,
  active_new,
  active_far,
  active_first,
  isolated,
  isolated_word,
  size
};
constexpr const char *keys[] = {
    "all",          "first_page", "first_row",    "later_row",
    "clear",        "new",        "new_origin",   "return",
    "letters",      "rare",       "far",          "once",
    "repeated",     "absent",     "stable_mass",  "stable_ends",
    "active_shift", "word_shift", "used_shift",   "active_clear",
    "active_new",   "active_far", "active_first", "isolated",
    "isolated_word"};
static_assert(std::size(keys) == Kind::size);
struct Totals {
  std::array<Within, n_arms> values{};
  Id n = 0;
  void add(const Original &o, const Reference &r,
           const std::vector<Reply> &candidates, const Record &trial) {
    ++n;
    for (Id k = 0; k < n_arms; ++k)
      values[k].include(o.replies[arm[k]], candidates[trial.choices[k]], r);
  }
};

struct Study {
  Text target, train;
  File<Literal> one;
  File<Id> pages, seen, screens;
  File<Original> original;
  File<opening::Site> sites;
  std::ifstream tracks;
  std::ofstream examples;
  std::map<std::string, Ceiling> offers;
  std::array<std::array<Aggregate, n_arms>, Kind::size> totals{};
  Id previous = missing, previous_active = missing;
  Study(Source source, const Path &folder, const Path &earlier, const Path &out)
      : target(source.target()), train(source.index()),
        one(source.table("literal", "one")), pages(source.target() / "pages"),
        seen(source.table("overlap", "six")),
        screens(source.table("overlap", "rows")),
        original(earlier / (source.split + ".ballots")),
        sites(folder / "sites"),
        tracks(out / (source.split + ".tracks"), std::ios::binary),
        examples(out / (source.split + ".changes")) {
    tracks.exceptions(std::ios::badbit | std::ios::failbit);
    examples.exceptions(std::ios::badbit | std::ios::failbit);
    require(pages.size() == target.rows() && seen.size() == target.tokens() &&
                screens.size() == 2 * pages.size(),
            "Wrong exposure tables");
    examples << "number row cut at flags before after gain loss\n";
  }

  void availability(const Original &o, const Reference &r, const Replies &b) {
    if (!r.six)
      return;
    bool any = false, leading = false;
    for (Id i = 0; i < b.candidates.size(); ++i) {
      if (b.candidates[i] != r.words)
        continue;
      any = true;
      leading |= i < b.h.leaders;
    }
    bool literal = one[o.number].answer(train.words.view(), false) == r.words;
    auto take = [&](const char *group) {
      offers[group].add(o, r, b.h, any, leading, literal);
    };
    take("all");
    take(r.first ? "first_row" : "later_row");
    if (r.clear)
      take("clear");
    if (r.unseen)
      take("new");
    if (r.another)
      take("new_origin");
    if (b.h.n)
      take("editable");
    take(r.was_return ? "edge_return" : "edge_literal");
    if (r.was_return)
      take(r.now_return ? "keep_return" : "to_literal");
    else
      take(r.now_return ? "to_return" : "keep_literal");
  }

  void score(const Original &o, const Reference &r, const Replies &b) {
    if (!b.h.n)
      return;
    bool first = r.page != previous;
    previous = r.page;
    std::array<Totals, Kind::size> groups{};
    bool stored = false;
    for (Id j = 0; j < b.h.n; ++j) {
      auto &trial = b.trials[j];
      Id f = trial.flags;
      for (Id k : trial.choices)
        require(k < b.h.leaders, "Reply outside the co-leaders");
      auto take = [&](Kind key) { groups[key].add(o, r, b.candidates, trial); };
      take(all);
      if (first)
        take(first_page);
      take(r.first ? beginning : later);
      if (r.clear)
        take(clean);
      if (r.unseen)
        take(unseen);
      if (r.another)
        take(shifted);
      if (r.was_return)
        take(returning);
      if (f & alphabetic)
        take(letters);
      if (f & uncommon)
        take(rare);
      if (f & distant)
        take(far);
      take((f & repeated) ? many : once);
      if (!(f & shared)) {
        require(trial.choices == b.h.original,
                "An unused word changed a choice");
        take(unmatched);
      }
      if (!(f & mass)) {
        require(trial.choices[1] == b.h.original[1] &&
                    trial.choices[3] == b.h.original[3],
                "Unchanged multiset altered a Mass decision");
        take(stable_mass);
      }
      if (!(f & (forward | left | right)))
        require(trial.choices[0] == b.h.original[0],
                "Fixed evidence changed the vote");
      if (f & (mass | left | right))
        continue;
      take(stable_ends);
      if (!(f & forward))
        continue;
      require(f & repeated, "A single occurrence lost a match at fixed Mass");
      take(active_shift);
      if (r.clear)
        take(active_clear);
      if (r.unseen)
        take(active_new);
      if (f & distant)
        take(active_far);
      if (r.page != previous_active)
        take(active_first);
      if (!(f & (backward | from_left | from_right))) {
        require(trial.choices[2] == b.h.original[2],
                "Fixed reversed evidence changed a vote");
        take(isolated);
        if (f & alphabetic)
          take(isolated_word);
      }
      if (f & alphabetic)
        take(word_shift);
      if (f & selected)
        take(used_shift);
      auto &old = o.replies[1];
      auto &after = b.candidates[trial.choices[0]];
      if (old != after && r.six &&
          (old == r.words || after == r.words ||
           (!stored && (f & alphabetic)))) {
        examples << o.number << ' ' << o.row << ' ' << o.cut << ' '
                 << b.h.start + j << ' ' << f << ' ' << b.h.original[0] << ' '
                 << trial.choices[0] << ' ' << (after == r.words) << ' '
                 << (old == r.words) << '\n';
        stored |= bool(f & alphabetic);
      }
    }
    if (groups[active_shift].n)
      previous_active = r.page;
    for (Id g = 0; g < Kind::size; ++g)
      if (groups[g].n)
        for (Id k = 0; k < n_arms; ++k)
          totals[g][k].add(groups[g].values[k], groups[g].n, r.six,
                           o.replies[arm[k]] == r.words);
  }

  void run() {
    Replies b;
    for (auto &o : original.view()) {
      b.read(tracks, o);
      Id page = pages[o.row];
      Reference r(o, target.row(o.row), page,
                  !o.row || pages[o.row - 1] != page,
                  !screens[2 * o.row] && !screens[2 * o.row + 1],
                  seen[o.number], sites[o.winners[0]].step < horizon);
      availability(o, r, b);
      score(o, r, b);
    }
    require(tracks.peek() == std::char_traits<char>::eof(),
            "Unused interventions");
    examples.close();
    std::cout << "offers group n6 any leading edge tie mass reverse equal "
                 "changed6 gains6 losses6 plus_page minus_page max_page "
                 "min_page plus_frame minus_frame max_frame min_frame "
                 "one edge_gain_one edge_loss_one tie_gain_one tie_loss_one\n";
    for (auto &[key, v] : offers)
      v.show(key);
    std::cout
        << "edit group method cuts edits affected changes affected1 changes1 "
           "gains1 losses1 cuts6 edits6 exact6 affected6 changes6 any_gain6 "
           "any_loss6 gains6 losses6 mean_changes6 mean_gains6 mean_losses6\n";
    std::cout << std::fixed << std::setprecision(5);
    for (Id g = 0; g < Kind::size; ++g)
      for (Id k = 0; k < n_arms; ++k)
        totals[g][k].show(keys[g], names[k]);
  }
};
} // namespace probe

int main(int argc, char **argv) try {
  prose::require(argc == 6, "Expected corpus, split, opening tables, original "
                            "ballots and intervention folder");
  probe::Study s({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  s.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
