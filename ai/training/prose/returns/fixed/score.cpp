// Score independent position decisions after publishing the replacement file.
#include "../gain.hpp"
#include "evidence.hpp"

namespace {
using namespace fixed;
using namespace gain;
struct Score {
  Text train, rows;
  File<Id> page, exposure, contrast;
  File<Result> choices;
  File<Record> facts;
  File<Written> final;
  std::map<Label, Group> groups;
  std::set<Id> targets;
  Id last = missing;

  Score(Source s, bool column, Path root)
      : train(s.index()), rows(s.target()), page(s.target() / "pages"),
        exposure(s.table("overlap", "rows")),
        contrast(s.table("overlap", "six")),
        choices(name(s, "one", column ? "all_columns" : "all")),
        facts(root.string() + ".facts"), final(root.string() + ".replies") {
    require(facts.size() == final.size(), "Mismatched figures");
  }

  void act(const Record &r, const Result &choice, const Context &c,
           const Reply &result) {
    auto &s = r.support;
    auto &d = choice.pair;
    auto call = [&](Label key, bool condition) {
      groups[key].add(c, condition ? c.retained : c.before);
    };
    bool favor = s[Y] > s[X];
    bool majority = 2 * s[Y] > s[A] && favor;
    bool keep = majority && s[F] >= 3;
    require(result == (keep ? c.retained : c.before),
            "Mismatch with sealed answer");
    call("fixed", keep);
    call("one_page", majority && s[F] >= 1);
    call("six_pages", majority && s[F] >= 6);
    call("prior", majority && s[P] >= 3);
    call("prior_only", majority && s[P] >= 3 && !s[F]);
    call("no_prior_control", majority && s[Y] >= 3);
    call("no_majority", favor && s[F] >= 3);
    call("no_competition", 2 * s[Y] > s[A] && s[F] >= 3);
    call("any_placement", favor && s[Y] >= 3);
    call("unanimous", s[Y] == s[A] && s[F] >= 3 && favor);
    call("right", majority && s[f_right] >= 3);
    call("four", 2 * s[four_y] > s[four] && s[four_f] >= 3 && favor);
    call("later", 2 * s[later_y] > s[A] && s[later_f] >= 3 && favor);
    call("later_without_majority", s[later_f] >= 3 && favor);
    call("frequent_donor", r.freq_y >= 3 && r.freq_y > r.freq_x);
    call("any_donor", true);
    call("prior_x", s[with_x] > s[x_earlier] && s[with_x] >= 1);
    groups["restore_literal"].add(c, keep ? c.literal : c.before);

    auto add = [&](Label s) { groups[s].add(c, c.retained); };
    // Subgroups address direction of the difference specifically at
    // interventions.
    if (s[X] && s[X] >= s[Y])
      add("replacement_supported");
    if (s[Y] >= 3 && !s[F])
      add("always_prior");
    if (!keep)
      return;
    add("retained");
    if (targets.insert(c.pos + d.h).second)
      add("one_at_site");
    if (last != c.page) {
      add("first_page");
      last = c.page;
    }
    add(d.x ? "inside" : "start");
    add(d.v == d.w ? "equal" : "unequal");
    add(!s[X] ? "no_replacement" : "also_replacement");
    add(d.h ? "later_in_reply" : "immediate");
    add(s[P] ? "also_prior" : "no_prior");
    add(s[with_x] ? "after_replacement" : "no_cross");
    add(r.freq_x > 0 ? "seen_recipient" : "unseen_recipient");
    if (c.remaining >= 6)
      add(contrast[d.number] ? "known_six" : "novel_six");
    if (c.retained != c.literal)
      add("differs_from_literal");
    if (choice.tied())
      add("tied");
    if (s[P] && s[P] > s[F])
      add("more_prior");
    if (s[F] > s[P])
      add("more_fresh");
  }

  void score() {
    Id row = 0, k = 0;
    for (const auto &a : choices.view())
      if (a.moves()) {
        Id n = a.pair.number;
        while (rows.starts[row + 1] - row - 3 <= n) {
          targets.clear();
          ++row;
        }
        require(facts[k].number == n && final[k].number == n,
                "Unmatched candidate");
        Id pos = n + row + 2;
        Context c{page[row],
                  pos,
                  rows.starts[row + 1] - pos - 2,
                  after(rows.words.view(), pos),
                  a.chosen,
                  after(train.words.view(), a.pair.p),
                  a.literal};
        act(facts[k], a, c, final[k].proposal);
        auto &s = facts[k].support;
        if (!exposure[2 * row] && !exposure[2 * row + 1] && s[Y] > s[X] &&
            2 * s[Y] > s[A] && s[F] >= 3)
          groups["clear"].add(c, c.retained);
        ++k;
      }
    require(k == facts.size(), "Extra records");
    header();
    for (auto &[label, row] : groups)
      row.show(label);
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected root split whole-or-column file-stem");
  Score score({argv[1], argv[2]}, std::string_view(argv[3]) == "column",
              argv[4]);
  score.score();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
