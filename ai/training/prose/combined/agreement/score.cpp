// Compare after both complete drafts have been committed. No trial receives
// the hidden number of words or any information about overlapping articles.
#include "../figures.hpp"
#include "offers.hpp"
#include <map>

namespace {
using namespace corroboration;
struct Compare {
  std::string key;
  Choices rule;
  Panel counts;
};
struct Study {
  Text refs;
  File<Id> pages, overlap;
  File<uint8_t> active;
  Overlay first_run, issued;
  All votes;
  Panel primary, literal;
  std::array<Panel, actions> used;
  std::map<std::string, Panel> groups;
  std::vector<Compare> tests;
  Id first_page = missing, next_available = 0;
  Study(const Config &c, bool whole, const std::string &key)
      : refs(c.source.target()), pages(c.source.target() / "pages"),
        overlap(c.source.table("overlap", "rows")),
        active(table(c, key + ".actions")),
        first_run(c.source.table("combined", key)), issued(table(c, key)),
        votes(c, whole) {
    require(active.size() == refs.tokens() &&
                votes.openings.size() == refs.tokens() &&
                pages.size() == refs.rows() &&
                overlap.size() == pages.size() * 2,
            "Bad counts");
    auto control = [&](std::string k, Choices rule) {
      tests.push_back({std::move(k), rule, {}});
    };
    control("silent_direct", {.ignore_direct = true});
    control("silent_joint", {.ignore_joint = true});
    control("silent_both", {.ignore_direct = true, .ignore_joint = true});
    control("allow_echo", {.echo = true});
    if (whole)
      control("no_shorter", {.no_short = true});
    control("joint_first", {.joint_first = true});
    control("ties_first", {.ties_first = true});
    control("no_tie", {.tie = none});
    control("no_reopening", {.tie = full});
    control("training_on_disagreement", {.tie = alternative});
    control("change_from_one", {.tie = regardless});
    if (whole)
      control("no_opening", {.start = neither});
    else
      control("also_opening", {.start = both});
    control("allow_end_change", {.permit_end = true});
  }
  void update(Id r, Id p) {
    auto i = votes.number;
    auto x = votes.next();
    auto &t = x.primary;
    const Reply &raw = t.reply[plain];
    auto old = first_run.take(i, raw);
    auto current = issued.take(i, raw);
    auto chosen = x.choose();
    require(chosen == active[i] && current == x.answer(chosen) &&
                old == t.reply[t.choose()],
            "Unsealed ballot");
    Id remaining = refs.starts[r + 1] - p - 2;
    Id page = pages[r];
    auto truth = after(refs.words.view(), p);
    Table display(t.whole, t.visible);
    display.reply[plain] = current;
    std::array<Hit, options> hit;
    hit[plain] = Hit(truth, current);
    auto pair = [&](Panel &panel, const Reply &other, bool variant = false) {
      display.reply[strong] = other;
      hit[strong] = Hit(truth, other);
      if (variant)
        panel.add(page, remaining, display, hit, plain, strong);
      else
        panel.add(page, remaining, display, hit, strong, plain);
    };
    pair(primary, old);
    pair(literal, t.reply[strong]);
    pair(used[chosen], old);
    auto group = [&](const std::string &key) { pair(groups[key], old); };
    if (!overlap[r * 2] && !overlap[r * 2 + 1])
      group("clear");
    group(remaining >= 6 ? "six_available" : "short");
    if (!remaining)
      group("immediate_end");
    if (t.differs(old, current)) {
      if (first_page != page) {
        group("first_change");
        first_page = page;
      }
      if (p >= next_available) {
        group("disjoint");
        next_available = p + horizon;
      }
    }
    if (t.differs(t.reply[strong], raw)) {
      if (x.has_direct && !t.differs(t.reply[article], raw))
        group("direct_agrees");
      if (x.has_joint && !t.differs(t.reply[joint], raw))
        group("joint_agrees");
    }
    if (t.differs(x.elected, x.train))
      group("article_differs");
    if (t.differs(x.elected, x.local_vote))
      group("reopened_changes");
    for (auto &c : tests)
      pair(c.counts, x.answer(x.choose(c.rule)), true);
  }
  void run() {
    for (Id r = 0; r < refs.rows(); ++r) {
      next_available = 0;
      for (Id p = refs.starts[r]; p < refs.starts[r + 1] - 1; ++p)
        update(r, p);
    }
    votes.check();
    first_run.check();
    issued.check();
    Panel::header();
    primary.show("agreement", "primary", "all");
    literal.show("agreement", "literal", "all");
    for (auto &[name, g] : groups)
      g.show("agreement", "primary", name);
    for (Id i = 0; i < actions; ++i)
      used[i].show("agreement", "primary", std::string("via_") + names[i]);
    for (auto &c : tests)
      c.counts.show(c.key, "agreement", "all");
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace corroboration;
  require(argc == 5, "Expected root split mode key");
  Config c(argv[1], argv[2], std::string_view(argv[3]) == "pilot");
  std::string key = argv[4];
  require(key == "six" || key == "next", "Bad key");
  Study(c, key == "six", key).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
