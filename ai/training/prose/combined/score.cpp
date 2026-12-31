// Open outcomes only after the two combined answers have been written.
// The comparison on each row fixes the opening and both complete replies.
#include "figures.hpp"
#include "input.hpp"
#include <map>

namespace {
using namespace combined;
using Hits = std::array<Hit, options>;
using ByName = std::map<std::string, Panel>;
struct Comparison {
  std::string name;
  Policy policy;
  Panel result;
};
struct Study {
  bool whole;
  Text rows;
  File<Prior> data;
  File<Id> pages, overlap, novel;
  File<uint8_t> letters, actions;
  File<Written> issued;
  Reader reader;
  Id known;
  ByName panels;
  Panel one, vs_direct, direct, vs_reference;
  std::vector<Comparison> controls;
  std::array<Panel, options> acting;
  Id number = 0, k = 0, first = missing, after_last = 0;
  static std::string key(bool whole) { return whole ? "six" : "next"; }

  Study(const Config &c, bool six)
      : whole(six), rows(c.source.target()),
        data(c.source.table("combined", "prior")),
        pages(c.source.target() / "pages"),
        overlap(c.source.table("overlap", "rows")),
        novel(c.source.table("overlap", "six")),
        letters(c.source.target() / "letters"),
        actions(c.source.table("combined", key(six) + ".decisions")),
        issued(c.source.table("combined", key(six))), reader(c, six),
        known(std::filesystem::file_size(c.source.index() / "counts") / 4 - 1) {
    require(rows.tokens() == data.size() && data.size() == actions.size() &&
                novel.size() == data.size() &&
                overlap.size() == rows.rows() * 2 &&
                pages.size() == rows.rows(),
            "Mismatched ledgers");
    auto control = [&](std::string name, const Policy &p) {
      controls.push_back({std::move(name), p, {}});
    };
    for (Id i = moved; i < options; ++i) {
      if (whole && i == agreement)
        continue;
      control("only_" + std::string(labels[i]), {.allow = bit(i)});
      control("through_" + std::string(labels[i]),
              {.allow = offers & (bit(i + 1) - 1)});
      control("omit_" + std::string(labels[i]), {.allow = offers & ~bit(i)});
    }
    control("no_article",
            {.allow = offers & ~local, .keep_all_openings = true});
    control("no_earlier_words", {.allow = offers & ~local});
    control("allow_end_change", {.keep_stop = false});
    control("any_paragraph", {.keep_all_openings = true});
    control("allow_repeat", {.accept_repeat = true});
    control("reverse", {.reverse = true});
    control("article_last", {.last_article = true});
    control("use_one", {.short_default = false});
    if (whole)
      control("free_column", {.freely_use_column = true});
  }
  void query(Id r, Id p, bool seen_unknown) {
    Id n = number++, remaining = rows.starts[r + 1] - p - 2;
    auto truth = after(rows.words.view(), p);
    auto &prior = data[n];
    auto t = reader.read(n, prior);
    Id chosen = t.choose(), page = pages[r];
    require(chosen == actions[n] && prior.first == (!r || pages[r - 1] != page),
            "Inconsistent inputs");
    if (chosen != plain && t.reply[chosen] != t.reply[plain]) {
      require(issued[k].number == n && issued[k].proposal == t.reply[chosen],
              "Unpublished result");
      ++k;
    }
    require((novel[n] == missing) == (remaining < 6),
            "Mismatched novelty threshold");
    Hits hits;
    for (Id i = 0; i < options; ++i)
      hits[i] = Hit(truth, t.reply[i]);
    auto add = [&](Panel &panel, Id from, Id to) {
      panel.add(page, remaining, t, hits, from, to);
    };
    add(one, plain, chosen);
    add(direct, plain, article);
    add(vs_direct, article, chosen);
    add(vs_reference, plain, strong);
    for (auto &trial : controls)
      add(trial.result, strong, t.choose(trial.policy));
    add(acting[chosen], strong, chosen);
    auto check = [&](const std::string &key) {
      add(panels[key], strong, chosen);
    };
    check("all");
    check(prior.first ? "first_paragraph" : "later_paragraph");
    check(remaining >= 6 ? "six_available" : "ends_early");
    if (!remaining)
      check("immediate_end");
    if (letters[truth[0]])
      check("letter_word");
    if (seen_unknown)
      check("unseen_in_prompt");
    if (rows.words[p] >= known)
      check("unseen_last");
    bool clear = !overlap[2 * r] && !overlap[2 * r + 1];
    if (clear)
      check("clear");
    if (!novel[n]) {
      check("novel");
      if (clear)
        check("clear_novel");
    }
    if (!t.reply[strong][0] && t.available())
      check("protected_end");
    if (std::popcount(t.available()) > 1)
      check("several_proposals");
    if (t.differs(t.reply[strong], t.reply[chosen])) {
      check("different");
      if (first != page) {
        check("first_difference");
        first = page;
      }
      if (p >= after_last) {
        check("disjoint");
        after_last = p + horizon;
      }
    }
  }

  void run() {
    for (Id i = 0; i < rows.rows(); ++i) {
      after_last = 0;
      bool unseen = false;
      for (Id p = rows.starts[i]; p < rows.starts[i + 1] - 1; ++p) {
        unseen |= rows.words[p] >= known;
        query(i, p, unseen);
      }
    }
    reader.check();
    require(k == issued.size() && number == data.size(), "Unmatched answers");
    Panel::header();
    vs_reference.show("literal", "one", "all");
    direct.show("article", "one", "all");
    one.show("combined", "one", "all");
    vs_direct.show("combined", "article", "all");
    for (auto &[key, panel] : panels)
      panel.show("combined", "literal", key);
    for (Id i = 0; i < options; ++i)
      acting[i].show("combined", "literal", "via_" + std::string(labels[i]));
    for (auto &trial : controls)
      trial.result.show(trial.name, "literal", "all");
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split mode task");
  Config c(argv[1], argv[2], std::string_view(argv[3]) == "pilot");
  Study task(c, std::string_view(argv[4]) == "six");
  task.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
