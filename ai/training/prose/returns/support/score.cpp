// Compare the exact same earlier positions when supporters' Y spellings
// vary and when the original articles are different but the spelling is fixed.
#include "../gain.hpp"
#include "decide.hpp"

namespace {
using namespace support;
using namespace gain;
using Stratum = std::array<Id, 11>;
using Paired = std::array<std::vector<Context>, 2>;

struct Matches {
  std::map<Stratum, Paired> groups;
  void add(const Context &c, const Result &a, const Literal &l, bool vary,
           bool same_source_reply) {
    auto &d = a.pair;
    Stratum k{l.width, l.n, l.pages,   a.votes,    a.tied(),         d.w,
              d.v,     d.h, d.start(), d.joined(), same_source_reply};
    auto &part = groups[k][vary];
    if (part.empty() || part.back().page != c.page)
      part.push_back(c);
  }
  void report(std::map<Label, Group> &out) const {
    // Pair the two questions without outcomes. Use at most one question
    // per article and choose the earliest available members of a stratum.
    std::set<Id> used;
    std::vector<Context> fixed, vary;
    for (auto &[k, pair] : groups) {
      auto &a = pair[0], &b = pair[1];
      size_t j = 0;
      for (auto &x : a) {
        if (used.contains(x.page))
          continue;
        while (j < b.size() &&
               (b[j].page == x.page || used.contains(b[j].page)))
          ++j;
        if (j == b.size())
          break;
        auto &y = b[j++];
        used.insert(x.page);
        used.insert(y.page);
        fixed.push_back(x);
        vary.push_back(y);
      }
    }
    auto count = [&](std::vector<Context> &list, Label name) {
      std::ranges::sort(list, {}, &Context::page);
      for (auto &c : list)
        out[name].add(c, c.retained);
    };
    count(fixed, "matched_same_y");
    count(vary, "matched_varied_y");
  }
};

struct Check {
  Text train, rows;
  File<Id> page, exposure, novelty;
  File<Literal> literal;
  File<Result> choices;
  File<Report> observed;
  File<Written> written;
  Id known;
  std::map<Label, Group> groups;
  std::set<Id> targets;
  std::map<std::vector<Id>, Id> origins, recipients;
  bool by_column;
  Matches matches;
  Id row = 0, k = 0, j = 0, seen = missing;

  Check(Source s, bool column, Path root)
      : train(s.index()), rows(s.target()), page(s.target() / "pages"),
        exposure(s.table("overlap", "rows")),
        novelty(s.table("overlap", "six")), literal(s.table("literal", "one")),
        choices(name(s, "one", column ? "all_columns" : "all")), observed(root),
        written(root.string() + ".replies"),
        known(std::filesystem::file_size(s.index() / "counts") / 4 - 1),
        by_column(column) {}

  void one(const Result &a) {
    auto &d = a.pair;
    Id n = d.number;
    auto &r = observed[k++];
    require(r.number == n && r.same.sites == a.votes, "Unmatched decision");
    while (rows.starts[row + 1] - row - 3 <= n) {
      ++row;
      targets.clear();
    }
    Id pos = n + row + 2;
    Context c{page[row],
              pos,
              rows.starts[row + 1] - pos - 2,
              after(rows.words.view(), pos),
              a.literal,
              a.chosen,
              a.literal};
    Reply donor = after(train.words.view(), d.p);
    require(a.literal == literal[n].answer(train.words.view(), by_column),
            "Nonliteral baseline");
    auto add = [&](Label s) { groups[s].add(c, a.chosen); };
    bool two = a.votes > 1, edge = d.start() || d.joined(), equal = d.w == d.v,
         both = d.start() && d.joined();
    bool independent = r.same.pages(), varied = r.same.exchanged(),
         place = r.place.exchanged();
    bool good = allow(d, r);
    auto call = [&](Label key, bool yes) {
      groups[key].add(c, yes ? a.chosen : a.literal);
    };
    add("unrestricted");
    call("confirmed", good);
    call("boundary", boundary(d));
    call("either_edge", edge);
    call("both_edges", both);
    call("equal_width", equal);
    call("single_mass", d.w == 1);
    call("unambiguous", !(a.flags & 4));
    call("multi", two);
    call("absolute_majority", two && a.votes * 2 > a.n);
    call("distinct_pages", independent);
    call("different_y", varied);
    call("placement", place);
    call("same_reply_or_boundary", varied || boundary(d));
    call("strict_boundaries_or_reply", both || varied);
    call("edge_or_reply", edge || varied);
    call("edge_or_two", edge || two);
    call("pages_or_boundary", independent || boundary(d));
    call("place_no_rival", place && !r.against);
    call("no_rival", good && !r.against);
    if (varied)
      add("varied_y_only");
    else if (independent)
      add("same_y_only");
    else if (two)
      add("one_article");
    if (independent)
      matches.add(c, a, literal[n], varied, donor == a.literal);
    if (place && !varied)
      add("placement_only");
    if (place && !edge)
      add("varied_interior");
    if (two && !edge && !varied)
      add("same_interior");
    if (!two && edge)
      add(equal ? "one_equal" : "one_unequal");

    if (!good)
      return;
    require(written[j].number == n && written[j].proposal == a.chosen,
            "Different reply issued");
    ++j;
    add("selected");
    if (donor == a.literal)
      add("donor_is_literal");
    else
      add("another_donor");
    auto race = [&](auto &book, Span seq, Label first, Label common) {
      auto [it, inserted] =
          book.try_emplace(std::vector<Id>(seq.begin(), seq.end()), 0);
      if (inserted)
        add(first);
      if (++it->second <= 10)
        add(common);
    };
    race(origins,
         rows.row(row).subspan(pos + 1 - rows.starts[row] - literal[n].width,
                               literal[n].width),
         "first_origin", "ten_per_origin");
    race(recipients, rows.row(row).subspan(d.x, d.w), "first_spelling",
         "ten_per_spelling");
    groups["keep_donor"].add(c, donor);
    Context paired = c;
    paired.before = donor;
    groups["transfer_over_donor"].add(paired, a.chosen);
    if (c.page != seen && a.literal != a.chosen) {
      add("first_change_per_article");
      seen = c.page;
    }
    if (targets.insert(pos + d.h).second)
      add("first_at_site");
    add(row && page[row - 1] == c.page ? "later_paragraph" : "first_paragraph");
    add(d.x == 0 ? "at_start" : "inside");
    add(equal ? "same_width" : "changed_width");
    add(d.w > 1 ? "multiword" : "single");
    add(place ? (boundary(d) ? "both" : "variation_alone") : "boundary_alone");
    bool fresh = std::ranges::any_of(rows.row(row).subspan(d.x, d.w),
                                     [&](Id w) { return w >= known; });
    add(fresh ? "unknown_word" : "known_words");
    bool clear = !exposure[2 * row] && !exposure[2 * row + 1];
    if (clear)
      add("clear");
    if (exposure[2 * row])
      add("whole_seen");
    if (exposure[2 * row + 1] && !exposure[2 * row])
      add("long_match_only");
    if (c.remaining >= 6) {
      add(novelty[n] ? "observed" : "new");
      if (clear && !novelty[n])
        add("new_clear");
    }
  }
  void run() {
    for (const auto &a : choices.view())
      if (a.moves())
        one(a);
    require(k == observed.size() && j == written.size(), "Extra ballots");
    matches.report(groups);
    header();
    for (auto &[name, group] : groups)
      group.show(name);
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected root split whole-or-column file-stem");
  Check({argv[1], argv[2]}, std::string_view(argv[3]) == "column", argv[4])
      .run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
