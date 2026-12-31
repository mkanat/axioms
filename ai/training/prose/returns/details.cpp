// Measure the fixed choices and their counterfactuals, including the votes
// they would have received after restoring the original donor words.
#include "controls.hpp"

#include <iostream>
#include <map>
#include <set>
#include <string_view>

using namespace returns;
constexpr std::array methods{"one",   "literal", "late",     "donor",
                             "shift", "start",   "adjacent", "chosen"};
using Options = std::array<Reply, methods.size()>;

struct Score {
  Id first = 0, two = 0, three = 0, six = 0, full = 0;
  Id changed = 0, gained = 0, lost = 0, prev = missing, up = 0, down = 0;
  int delta = 0;
  void close() {
    up += delta > 0;
    down += delta < 0;
    delta = 0;
  }
  void add(Id page, Id n, const Reply &truth, const Reply &trial,
           const Reply &other) {
    bool one = trial.front() == truth.front();
    bool both = one && trial[1] == truth[1] && n >= 2;
    first += one;
    two += both;
    three += both && trial[2] == truth[2] && n >= 3;
    bool correct = trial == truth;
    full += correct;
    if (n < horizon)
      return;
    six += correct;
    if (other == trial)
      return;
    ++changed;
    if (page != prev) {
      close();
      prev = page;
    }
    bool win = other == truth;
    gained += win;
    lost += correct;
    delta += int(win) - int(correct);
  }
};

struct Row {
  Id pages = 0, prev = missing, n1 = 0, n2 = 0, n3 = 0, n6 = 0;
  std::array<Score, methods.size()> scores;
  void add(Id page, Id n, const Reply &truth, const Options &a) {
    ++n1;
    if (page != prev) {
      prev = page;
      ++pages;
    }
    n2 += n >= 2;
    n3 += n >= 3;
    n6 += n >= 6;
    for (Id k = 0; k < methods.size(); ++k)
      scores[k].add(page, n, truth, a[k], a.back());
  }
  void show(std::string_view group) {
    for (Id k = 0; k < methods.size(); ++k) {
      auto &s = scores[k];
      s.close();
      require(s.six + s.gained == scores.back().six + s.lost,
              "Disagreement in paired scoring");
      std::cout << group << ' ' << methods[k] << ' ' << pages << ' ' << n1
                << ' ' << n2 << ' ' << n3 << ' ' << n6 << ' ' << s.first << ' '
                << s.two << ' ' << s.three << ' ' << s.six << ' ' << s.full
                << ' ' << s.changed << ' ' << s.gained << ' ' << s.lost << ' '
                << s.up << ' ' << s.down << '\n';
    }
  }
};

struct Data {
  Text train, target;
  File<Id> pages, screen, present;
  File<Literal> one;
  File<Result> results;
  File<Written> issued;
  File<uint8_t> letters;
  bool column;
  Id known;
  Data(Source s, const std::string &kind, const std::string &rule, Path path)
      : train(s.index()), target(s.target()), pages(s.target() / "pages"),
        screen(s.table("overlap", "rows")), present(s.table("overlap", "six")),
        one(s.table("literal", "one")), results(name(s, kind, rule)),
        issued(path), letters(s.target() / "letters"),
        column(rule == "columns" || rule == "all_columns"),
        known(std::filesystem::file_size(s.index() / "counts") / 4 - 1) {
    require(
        present.size() == target.tokens() && one.size() == target.tokens() &&
            pages.size() == target.rows() && screen.size() == 2 * target.rows(),
        "Wrong position lengths");
  }

  void run() const {
    std::map<std::string_view, Row> groups;
    Id row = 0, last_row = missing, prev = missing;
    size_t at = 0;
    std::set<Id> sites;
    for (auto &a : results.view()) {
      if (!a.moves())
        continue;
      const auto &p = a.pair;
      Id i = p.number;
      require(issued[at].number == i && issued[at].proposal == a.chosen,
              "Wrong selection");
      ++at;
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id page = pages[row], pos = i + row + 2;
      Id cut = pos + 1 - target.starts[row];
      auto paragraph = target.row(row);
      Id n = paragraph.size() - cut;
      bool clear = !screen[2 * row] && !screen[2 * row + 1];
      auto prompt = paragraph.first(cut), text = train.words.view();
      auto old = one[i].answer(text, column);
      Alternatives alt(text, prompt, a);
      Options options{old,         a.literal, a.late,       alt.donor,
                      alt.shifted, alt.first, alt.adjacent, a.chosen};
      Reply truth = after(target.words.view(), pos);
      auto take = [&](std::string_view group) {
        groups[group].add(page, n, truth, options);
      };
      take("issued");
      if (clear)
        take("clear");
      if (last_row != row) {
        last_row = row;
        sites.clear();
      }
      if (prev != page) {
        prev = page;
        take("first_page");
      }
      bool first = sites.insert(cut + p.h).second;
      if (first)
        take("first_return");
      if (alt.movable)
        take("movable");
      if (alt.adjacent != a.chosen)
        take("moved_placement");
      if (a.chosen != old)
        take("changed");
      if (a.chosen == alt.donor)
        take("unchanged_donor");
      take(a.votes == 1 ? "one_vote" : "multiple");
      take(a.tied() ? "tied" : "unique");
      take(a.flags & 4 ? "ambiguous" : "unopposed");
      take(p.w == 1 ? "word" : "collection");
      take(p.w == p.v ? "equal" : "unequal");
      take(p.h == 0 ? "immediate" : "later");
      take(p.x == 0 ? "opening" : "inside");
      take(p.start() ? (p.joined() ? "both" : "left_only")
                     : (p.joined() ? "right_only" : "neither"));
      bool interior = !p.start() && !p.joined();
      bool full = p.h + p.w <= 6;
      take(full ? "fits" : "part");
      if (full && p.w > 1)
        take("full_multi");
      auto x = prompt.subspan(p.x, p.w);
      bool known_x = one[i + p.x + p.w - cut].width >= p.w;
      bool new_word = std::ranges::any_of(x, [&](Id w) { return w >= known; });
      if (known_x && new_word)
        throw std::runtime_error("Unobserved spelling marked familiar");
      take(known_x ? "familiar_x" : (new_word ? "new_mass" : "new_x"));
      if (n >= 6) {
        if (std::ranges::all_of(truth, [&](Id w) { return letters[w]; }))
          take("words");
        if ((p.h + p.w < 6) && letters[truth[p.h + p.w]])
          take("word_beyond");
        if (full && std::ranges::equal(x, paragraph.subspan(cut + p.h, p.w)))
          take("right_place");
        if (full && p.w > 1 && p.x > 0 && clear)
          take("clear_multi_inside");
        if (std::ranges::find(a.chosen, 0) == a.chosen.end())
          take("six_issued");
      }
      if (!present[i]) {
        require(n >= 6, "Incorrect presence file");
        take("new");
        if (clear)
          take("new_clear");
        if (first)
          take("new_first");
        if (p.x)
          take("new_inside");
        if (!known_x)
          take("new_with_new_x");
        if (interior)
          take("new_neither");
        // On genuine sixes, the ending at a known numbered request
        // tells whether the two positions spanning either edge were seen.
        if (full) {
          bool absent_left = p.h > 0 && one[i + p.h + 1].width < 2;
          bool absent_right = p.h + p.w < 6 && one[i + p.h + p.w + 1].width < 2;
          if (absent_left || absent_right)
            take("new_join");
          if (p.x && p.w > 1 && clear && p.h + p.w < 6 &&
              letters[truth[p.h + p.w]])
            take("new_clear_multi_inside_word_beyond");
        }
      }
    }
    require(at == issued.size(), "Extra decisions");
    std::cout << "group method pages n n2 n3 n6 first two three six full diff6 "
                 "chosen_wins chosen_losses pages_up pages_down\n";
    for (auto &[group, r] : groups)
      r.show(group);
  }
};

int main(int argc, char **argv) try {
  require(argc == 6, "Expected root, split, kind, rule, selected replies");
  Data({argv[1], argv[2]}, argv[3], argv[4], argv[5]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
