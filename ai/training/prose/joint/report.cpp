// Inspect outcomes after issuing the file of proposed first choices.
#include "../overlap/lookup.hpp"
#include "select.hpp"
#include <iostream>
#include <map>
#include <string_view>

namespace {
using namespace joint_writer;
using Group = std::string_view;

struct Counts {
  Id n = 0, page = missing, pages = 0, issued = 0, changed = 0;
  Id before = 0, after = 0, gained = 0, lost = 0, up = 0, down = 0;
  int delta = 0, high = 0, low = 0;
  void close() {
    up += delta > 0;
    down += delta < 0;
    high = std::max(high, delta);
    low = std::min(low, delta);
    delta = 0;
  }
  void add(Id article, Id truth, Id base, Id answer, bool active) {
    if (article != page) {
      close();
      page = article;
      ++pages;
    }
    ++n;
    issued += active;
    before += truth == base;
    after += truth == answer;
    if (answer == base)
      return;
    ++changed;
    bool better = answer == truth, worse = base == truth;
    gained += better;
    lost += worse;
    delta += int(better) - int(worse);
  }
  static void header(std::ostream &s) {
    s << "group\tmethod\tpages\tn\tissued\tchanged\tbefore\tafter\tgain\tloss"
         "\tpages_up\tpages_down\tmax_page\tmin_page\n";
  }
  void show(std::ostream &s, Group group, Group method) {
    close();
    require(before + gained == after + lost && n >= changed &&
                gained + lost <= changed && pages >= up + down,
            "Wrong paired change");
    s << group << '\t' << method << '\t' << pages << '\t' << n << '\t' << issued
      << '\t' << changed << '\t' << before << '\t' << after << '\t' << gained
      << '\t' << lost << '\t' << up << '\t' << down << '\t' << high << '\t'
      << low << '\n';
  }
};

struct Data {
  Text train, paper;
  File<Id> pages, counts, positions, overlap, six;
  File<uint8_t> letters;
  File<Row> answers;
  File<Literal> one, three;
  File<Written> forecast, stronger;
  joint::Lookup lookup;
  Id selected;
  explicit Data(Source s, const Path &out, Group name, const Path &reference)
      : train(s.index()), paper(s.target()), pages(s.target() / "pages"),
        counts(s.index() / "counts"), positions(s.index() / "positions"),
        overlap(s.table("overlap", "rows")), six(s.table("overlap", "six")),
        letters(s.target() / "letters"), answers(out / (s.split + ".rows")),
        one(s.table("literal", "one")), three(s.table("literal", "three")),
        forecast(out / (s.split + "." + std::string(name))),
        stronger(reference),
        lookup(train.words.view(), counts.view(), positions.view()),
        selected(policy_index(name)) {
    require(paper.tokens() == one.size() && one.size() == three.size() &&
                one.size() == six.size() && paper.rows() == pages.size() &&
                overlap.size() == 2 * pages.size(),
            "Inconsistent writing positions");
  }

  Id offer(Id site, Id otherwise) const {
    return site ? train.words[site] : otherwise;
  }
  Id column(const Literal &a) const {
    return a.column ? train.words[a.column + 1] : missing;
  }
  bool exists(Span prefix, Id w, Id y) const {
    require(w && w < reach && w <= prefix.size(), "Invalid suffix width");
    std::array<Id, reach> words{};
    std::ranges::copy(prefix.last(w), words.begin());
    words[w] = y;
    return lookup.contains(Span(words).first(w + 1));
  }
  void run(std::ostream &report, std::ostream &articles,
           bool has_strong) const {
    // All unqualified comparisons have the same baseline and keep every cut.
    Counts overall, v_three, v_strong;
    std::array<Counts, controls> strategies, switches, alternative_strong;
    std::array<Counts, rules> raw, paired, selected_first;
    std::map<Group, Counts> groups;
    std::map<Id, std::array<Counts, controls>> by_page;
    size_t pos = 0, emitted = 0, lead = 0;
    Id prev = missing, prev_changed = missing, first_group = missing;
    for (Id row = 0; row < paper.rows(); ++row) {
      auto text = paper.row(row);
      Id page = pages[row];
      auto &block = by_page[page];
      bool clear = !overlap[2 * row] && !overlap[2 * row + 1];
      for (Id cut = 1; cut <= text.size(); ++cut) {
        Id i = paper.starts[row] + cut - row - 3;
        Id truth = cut == text.size() ? 0 : text[cut];
        auto prefix = text.first(cut);
        auto &a = one[i];
        Id literal = column(a), three_y = column(three[i]);
        Id strong = literal;
        if (lead < stronger.size() && stronger[lead].number == i)
          strong = stronger[lead++].proposal.front();
        bool has = pos < answers.size() && answers[pos].request == i;
        auto record = has ? &answers[pos++] : nullptr;
        auto sites = has ? apply(*record, a) : Actions{};
        Id at = sites[selected], trial = offer(at, literal);
        if (trial != literal) {
          require(emitted < forecast.size() && forecast[emitted].number == i &&
                      forecast[emitted].proposal ==
                          after(train.words.view(), at - 1),
                  "Different filed reply");
          ++emitted;
        }
        auto score = [&](Group group) {
          groups[group].add(page, truth, literal, trial, at);
        };
        overall.add(page, truth, literal, trial, at);
        v_three.add(page, truth, literal, three_y, three_y != missing);
        v_strong.add(page, truth, literal, strong, strong != missing);
        for (Id j = 0; j < controls; ++j) {
          Id y = offer(sites[j], literal);
          strategies[j].add(page, truth, literal, y, sites[j]);
          block[j].add(page, truth, literal, y, sites[j]);
          if (sites[j])
            switches[j].add(page, truth, literal, y, true);
          if (has_strong)
            alternative_strong[j].add(page, truth, strong,
                                      offer(sites[j], strong), sites[j]);
        }
        if (clear)
          score("clear_all");
        if (letters[truth])
          score("alphabetic_all");
        bool author_new = cut >= 5 && truth && one[i + 1].width < 6;
        if (cut >= 6 && truth && author_new != !six[i - 5])
          throw std::runtime_error("Disagreement on new author sequence");
        if (author_new)
          score("new_actual_all");
        if (!has)
          continue;
        score("anchor_available");
        auto &r = *record;
        // Every method can use the same anchor. All take One on silence.
        for (Id j = 0; j < rules; ++j) {
          Id t = r.options[j].site;
          Id y = offer(t, literal);
          raw[j].add(page, truth, literal, y, t);
          if (at) {
            paired[j].add(page, truth, y, trial, t);
            if (first_group != page)
              selected_first[j].add(page, truth, y, trial, t);
          }
        }
        if (!at)
          continue;
        first_group = page;
        groups["issued_vs_three"].add(page, truth, three_y, trial, true);
        if (has_strong)
          groups["issued_vs_strong"].add(page, truth, strong, trial, true);
        if (prev != page) {
          prev = page;
          score("first_issued");
        }
        if (prev_changed != page && literal != trial) {
          prev_changed = page;
          score("first_change");
        }
        score("issued");
        if (clear)
          score("issued_clear");
        if (letters[truth])
          score("alphabetic");
        if (letters[truth] && letters[trial] && literal != missing &&
            letters[literal])
          score("alphabetic_all_three");
        if (!truth)
          score("author_end");
        if (!trial)
          score("issued_end");
        if (a.flags & 4)
          score("literal_tie");
        else
          score("literal_unique");
        if (a.first_votes >= 2)
          score("literal_repeated");
        auto main = r.options[priority];
        score(main.votes >= 2 ? "priority_repeated" : "priority_single");
        if (main.tied)
          score("priority_tied");
        if (main.votes * 2 > main.total)
          score("priority_majority");
        if (main.rank % reach == a.width)
          score("priority_matches_whole_ending");
        else
          score("priority_discards_part");
        if (r.offset >= 6)
          score("distance_6_8");
        if (letters[prefix[cut - r.offset]])
          score("alphabetic_anchor");
        if (std::ranges::find(prefix, trial) != prefix.end())
          score("copied_word");
        else
          score("new_to_prefix");
        if (author_new)
          score("author_new");
        if (trial && cut >= 5 && (a.width < 5 || !exists(prefix, 5, trial))) {
          score("proposal_new");
          if (truth && clear)
            score("proposal_new_clear");
        }
        if (trial && a.width && !exists(prefix, a.width, trial)) {
          score("proposal_outside_ending");
          if (truth && clear)
            score("outside_ending_clear");
          if (letters[trial])
            score("outside_ending_word");
          if (!exists(prefix, 1, trial))
            score("outside_last");
        }
      }
    }
    require(pos == answers.size() && emitted == forecast.size() &&
                lead == stronger.size(),
            "Extra forecasts");
    Counts::header(report);
    overall.show(report, "all", "filed");
    v_three.show(report, "all", "three");
    if (has_strong)
      v_strong.show(report, "all", "strong");
    for (Id j = 0; j < controls; ++j) {
      strategies[j].show(report, "all", policies[j]);
      switches[j].show(report, "issued", policies[j]);
      if (has_strong)
        alternative_strong[j].show(report, "over_strong", policies[j]);
    }
    for (Id j = 0; j < rules; ++j) {
      raw[j].show(report, "anchor_pool", names[j]);
      paired[j].show(report, "against_filed", names[j]);
      selected_first[j].show(report, "first_against_filed", names[j]);
    }
    for (auto &[key, group] : groups)
      group.show(report, key, "filed");
    articles << "page\tmethod\tn\tissued\tchanged\tgain\tloss\n";
    for (const auto &[page, rows] : by_page)
      for (Id j = 0; j < controls; ++j) {
        auto &g = rows[j];
        if (g.issued)
          articles << page << '\t' << policies[j] << '\t' << g.n << '\t'
                   << g.issued << '\t' << g.changed << '\t' << g.gained << '\t'
                   << g.lost << '\n';
      }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 7, "Expected base split output rule reference destination");
  Data data({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  Path dest(argv[6]);
  std::ofstream report(dest / "report"), articles(dest / "pages");
  report.exceptions(std::ios::failbit | std::ios::badbit);
  articles.exceptions(std::ios::failbit | std::ios::badbit);
  data.run(report, articles, std::filesystem::file_size(argv[5]) != 0);
  report.close();
  articles.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
