// All labels and strata in this file are post-decision.
#include "counts.hpp"
#include "screen.hpp"
#include <iostream>
#include <map>
#include <set>

using namespace revision;
namespace {
struct Changes {
  bool first = true, first_offer = true, first_switch = true, first_gap = true;
  Id first_cut{};
  std::set<Id> positions;
};

// Identify where the actual six positions reappear, including the
// possibility of a move to an earlier position. Use this after writing only.
std::string_view location(Span old, const Reply &target, const Record &record) {
  Id found = missing;
  for (Id j = 0; j + horizon <= old.size(); ++j) {
    if (!std::equal(target.begin(), target.end(), old.begin() + j))
      continue;
    if (found != missing)
      return "answer_ambiguous";
    found = j;
  }
  if (found == missing)
    return "answer_absent";
  if (found < record.anchor)
    return "answer_backward";
  Id advance = found - record.anchor;
  if (!advance)
    return "answer_hold";
  if (advance > reach)
    return "answer_farther";
  if (advance == record.gap)
    return "answer_equal";
  return advance < record.gap ? "answer_expansion" : "answer_contraction";
}

struct Study {
  Leads query;
  Issued ledger;
  File<Seen> widths;
  File<Page> pages;
  File<Byte> dates, letters;
  Id known{};
  std::map<std::string_view, Stratum> groups;

  explicit Study(const Path &folder)
      : query(folder), ledger(folder / "written"),
        widths(folder / "written" / "widths"),
        pages(folder / "written" / "rows"), dates(folder / "written" / "dates"),
        letters(folder / "written" / "alphabetic") {
    require(widths.size() == query.current.tokens() &&
                widths.size() == ledger.receipts.size() &&
                pages.size() == query.old.rows() &&
                dates.size() == pages.size(),
            "Invalid post-decision labels");
    // IDs through the end of the two training inventories are shared.
    // Every later ID names a spelling absent from both training streams.
    known = letters.size();
    std::ifstream extra(folder / "words");
    require(bool(extra), "Missing extra spellings");
    std::string line;
    while (std::getline(extra, line))
      --known;
    require(extra.eof() && known > 1 && known <= letters.size(),
            "Bad spellings");
  }
  void results() {
    Id n = 0;
    for (Id row = 0; row < query.current.rows(); ++row) {
      auto old = query.old.row(row), now = query.current.row(row);
      Changes c;
      bool same = std::ranges::equal(old, now);
      bool clean = pages[row].current < std::min<size_t>(now.size(), 32);
      bool both_clean =
          clean && pages[row].past < std::min<size_t>(old.size(), 32);
      for (Id cut = 1; cut <= now.size(); ++cut, ++n) {
        auto y = take(now, cut);
        auto r = ledger.receipts[n].record;
        Test answered(ledger, n, y, row);
        auto &reply = answered.responses;
        auto record = [&](std::string_view key) { groups[key].add(answered); };
        record("all");
        record(same ? "same_lead" : "altered_lead");
        if (clean)
          record("clear");
        if (both_clean)
          record("both_clear");
        if (r.state) {
          record("visible");
          if (clean)
            record("visible_clear");
          if (c.first) {
            record("first_visible");
            c.first_cut = cut;
            c.first = false;
          }
          Id since = cut - c.first_cut;
          if (since)
            record(since == 1   ? "visible_plus_1"
                   : since == 2 ? "visible_plus_2"
                   : since < 6  ? "visible_plus_3_5"
                   : since < 12 ? "visible_plus_6_11"
                                : "visible_plus_12_more");
        } else {
          record("same_so_far");
          if (y.front() != reply[absolute].front()) {
            record("before_change");
            if (y.back()) {
              auto key = location(old, y, r);
              if (key == "answer_contraction" || key == "answer_farther")
                record("before_skip");
              else if (key == "answer_absent")
                record("before_new");
            }
          }
        }
        if (r.flags & 32)
          record("tie_old");
        if (r.flags & 64)
          record("earlier_pair");
        if (r.flags & 16 && reply[marked] != reply[restored])
          record("changed_again");
        if (r.gap && r.old_width == 1)
          record("isolated");
        if (r.copies) {
          record("recurrence");
          if (r.flanks)
            record("neighbor");
          if (r.flanks == 2)
            record("neighbors");
        }
        if (now[cut - 1] >= known) {
          require(!r.n && !r.n1 && !(r.flags & 1), "Unknown word in training");
          record("unknown_trigger");
        }
        if (y.front() >= known) {
          record("unknown_next");
          record(std::ranges::find(old, y.front()) == old.end()
                     ? "unknown_next_missing"
                     : "unknown_next_old");
        }
        bool unknown = y.back() && std::ranges::max(y) >= known;
        if (unknown)
          record("unknown_six");
        bool novel = false, old_missing = false, all_new = false;
        if (y.back()) {
          auto &view = widths[n + horizon];
          Id finish = ledger.receipts[n + horizon].record.old_width;
          novel = std::max(view.old_train, view.current_train) < horizon;
          old_missing = finish < horizon;
          all_new = old_missing && view.fresh(horizon);
          if (novel)
            record("outside_training");
          if (old_missing)
            record("outside_old");
          if (all_new)
            record("outside_all");
        }
        if (r.old_width)
          continue;
        record("missing");
        if (c.first_gap) {
          record("first_missing");
          c.first_gap = false;
        }
        if (!(r.flags & 1)) {
          record("no_offer");
          continue;
        }
        record("offered");
        if (y.front() >= known)
          record("offered_unknown_next");
        if (unknown) {
          record("offered_unknown_six");
          if (std::ranges::any_of(
                  y, [&](Id w) { return w >= known && letters[w]; })) {
            record("offered_unknown_alpha");
            if (all_new)
              record("offered_unknown_alpha_new");
          }
        }
        const auto &made = reply[marked];
        if (made.back() && made.front() != missing &&
            std::ranges::max(made) >= known)
          record("replied_unknown_six");
        if (y.back())
          record(location(old, y, r));
        if (c.first_offer) {
          record("first_offer");
          c.first_offer = false;
        }
        if (c.first_switch && reply[marked] != reply[base]) {
          record("first_switch");
          c.first_switch = false;
        }
        record(dates[row] == 0   ? "early"
               : dates[row] == 1 ? "transition"
                                 : "later");
        if (clean)
          record("offered_clear");
        if (both_clean)
          record("offered_both_clear");
        if (y.front() && letters[y.front()])
          record("alpha_answer");
        if (letters[now[cut - 1]])
          record("alpha_last");
        if (r.n1 == 1)
          record("one_vote");
        else
          record("several_votes");
        if (r.l1 == r.l3 && r.r1 == r.r3)
          record("several_pages");
        record(r.flags & 2 ? "tied" : "untied");
        if (r.before < horizon) {
          record("old_positions");
          record(!r.before ? "now" : "after_extra");
          if (c.positions.insert(cut + r.before).second)
            record("first_at_return");
          if (!r.resume)
            record("insert");
          else if (r.resume == r.gap + r.before)
            record("equal_span");
          else
            record("different_span");
        } else
          record("literal_only");
        if (novel)
          record("offered_outside_training");
        if (old_missing)
          record("offered_outside_old");
        if (all_new)
          record("offered_outside_all");
        if (y.back() && widths[n + horizon].join_fresh(horizon + 1))
          record("offered_new_join");
        if (y.front() && widths[n + 1].join_fresh(2))
          record("offered_new_pair");
      }
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected question and report folders");
  Study study(argv[1]);
  study.results();
  Path folder(argv[2]);
  std::ofstream table(folder / "scores.tsv"), pairs(folder / "paired.tsv");
  table.exceptions(std::ios::failbit | std::ios::badbit);
  pairs.exceptions(std::ios::failbit | std::ios::badbit);
  headings(table, pairs);
  for (auto &[key, group] : study.groups)
    group.print(key, table, pairs);
  table.close();
  pairs.close();
  std::cout << study.groups.size() << " groups\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
