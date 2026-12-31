// Score the published sparse replies directly. A first change is decided
// before testing how much text remains. Additional postings lookups use
// a fixed sample of whole pages and only happen after the ledgers exist.
#include "../overlap/lookup.hpp"
#include "gap/score.hpp"
#include <iostream>
#include <map>
#include <memory>

namespace {
using namespace prose;
using gap_scoring::Adjustments;
using gap_scoring::Name;
using gap_scoring::Panel;
using gap_scoring::Total;
bool sample(Id page) { return !(page * 11400714819323198485ULL >> 58); }

struct Position {
  Id i, page;
  bool clear, enough, inspect;
  Span prompt;
  Reply truth;
  const File<Literal> &one;
  const File<uint8_t> &letters;
  const joint::Lookup &index;
  bool fresh(Id width, Id length, const Reply &reply) const {
    std::array<Id, gap::longest + horizon> joined{};
    if (!width || width > prompt.size() || width + length > joined.size())
      throw std::runtime_error("Invalid exposure length");
    std::ranges::copy(prompt.last(width), joined.begin());
    std::copy_n(reply.begin(), length, joined.begin() + width);
    return !index.contains(Span(joined).first(width + length));
  }
};

struct Reading {
  Name name;
  bool whole, use_strong;
  File<Written> record;
  Total total;
  Id at = 0, first = missing, distinct = missing;
  std::map<Name, Panel> scopes;

  Reading(Name label, const Path &path, bool w, bool strong)
      : name(label), whole(w), use_strong(strong), record(path) {}
  void observe(const Position &p, Reply literal, Reply better) {
    const Reply &baseline = use_strong ? better : literal;
    Id n = whole ? horizon : 1;
    auto same = [&](const Reply &x, const Reply &y) {
      return whole ? x == y : x[0] == y[0];
    };
    bool eligible = !whole || p.enough;
    bool before = same(p.truth, baseline);
    if (eligible)
      total.consider(before);
    if (at == record.size() || record[at].number != p.i)
      return;
    auto &reply = record[at++].proposal;
    bool change = !same(reply, baseline);
    bool first_call = first != p.page;
    bool first_change = change && distinct != p.page;
    first = p.page;
    if (first_change)
      distinct = p.page;
    if (!eligible)
      return;
    bool hit = same(p.truth, reply);
    auto add = [&](Name label) {
      scopes[label].add(p.page, before, hit, change);
    };
    add("file");
    if (first_call)
      add("first_file");
    if (!change)
      return;
    add("change");
    if (first_change)
      add("first_change");
    if (p.clear)
      add("clear");
    if (!p.one[p.i].width)
      add("unknown_last");
    auto all_letters = [&](const Reply &x) {
      return std::ranges::all_of(Span(x).first(n),
                                 [&](Id v) { return p.letters[v]; });
    };
    if (all_letters(p.truth)) {
      add("letters");
      if (baseline[0] != missing && all_letters(baseline) && all_letters(reply))
        add("letters_all");
      if (p.clear)
        add("letters_clear");
    }
    if (p.truth[n - 1] && p.prompt.size() >= 5 && p.one[p.i + n].width < 5 + n)
      add("author_new_5_full");
    if (!p.inspect)
      return;
    add("sample");
    if (!p.truth[n - 1] || !reply[n - 1])
      return;
    Id after_author = p.one[p.i + n].width;
    if (p.prompt.size() >= 5) {
      add("sample_5");
      bool fresh = p.fresh(5, n, reply);
      bool novel = after_author < 5 + n;
      if (fresh)
        add("proposal_new_5");
      if (novel)
        add("author_new_5");
      if (fresh && novel)
        add("both_new_5");
      if (fresh && p.clear)
        add("proposal_new_5_clear");
    }
    Id w = p.one[p.i].width;
    if (!w)
      return;
    add("sample_w");
    bool fresh = p.fresh(w, n, reply);
    bool novel = after_author < w + n;
    if (fresh) {
      add("proposal_new_w");
      if (p.clear)
        add("proposal_new_w_clear");
      if (all_letters(p.truth))
        add("proposal_new_w_letters");
    } else
      add("proposal_seen_w");
    if (novel)
      add("author_new_w");
    if (novel && fresh)
      add("both_new_w");
  }
  void show() {
    require(at == record.size(), "Unused replies");
    for (auto &[key, panel] : scopes)
      panel.show(std::cout, whole, key, name, total);
  }
};

void run(Source s, const Path &work, const Path &gap_work, const Path &blank) {
  Text target(s.target());
  File<Id> pages(s.target() / "pages"), screen(s.table("overlap", "rows")),
      words(s.index() / "text"), offsets(s.index() / "counts"),
      postings(s.index() / "positions");
  File<uint8_t> letters(s.target() / "letters");
  File<Literal> one(s.table("literal", "one"));
  bool pilot = !blank.empty();
  Adjustments next(pilot ? blank : s.table("literal", "strong_next"));
  Adjustments six(pilot ? blank : s.table("literal", "strong_six"));
  auto ledger = [&](const char *key) { return work / (s.split + "." + key); };
  joint::Lookup index(words.view(), offsets.view(), postings.view());
  Reading selections[] = {{"primary_change", ledger("primary"), false, false},
                          {"firm", gap_work / "firm.column", false, false},
                          {"main", gap_work / "main.whole", true, false},
                          {"rare", ledger("rare_next"), false, true},
                          {"gap", ledger("gap_next"), false, true},
                          {"combined", ledger("next"), false, true},
                          {"rare", ledger("rare_six"), true, true},
                          {"gap", ledger("gap_six"), true, true},
                          {"combined", ledger("six"), true, true}};
  Id inspected = 0, articles = 0, last = missing;
  for (Id row = 0; row < target.rows(); ++row) {
    auto line = target.row(row);
    Id page = pages[row];
    bool clear = !screen[2 * row] && !screen[2 * row + 1];
    bool selected = pilot || sample(page);
    articles += selected && page != last;
    last = page;
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id pos = target.starts[row] + cut - 1;
      Id i = pos - row - 2;
      inspected += selected;
      auto a = one[i].answer(words.view(), true);
      auto b = one[i].answer(words.view(), false);
      auto x = next.reuse(i, a), y = six.reuse(i, b);
      Position p{i,
                 page,
                 clear,
                 line.size() - cut >= horizon,
                 selected,
                 line.first(cut),
                 after(target.words.view(), pos),
                 one,
                 letters,
                 index};
      for (auto &view : selections)
        view.observe(p, view.whole ? b : a, view.whole ? y : x);
    }
  }
  next.done();
  six.done();
  Panel::header(std::cout);
  for (auto &view : selections)
    view.show();
  std::cerr << articles << " pages, " << inspected << " cuts in sample\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5 || argc == 6, "Expected base split ledgers gap [empty]");
  run({argv[1], argv[2]}, argv[3], argv[4], argc == 6 ? argv[5] : "");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
