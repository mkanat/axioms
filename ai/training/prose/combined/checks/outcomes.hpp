#pragma once
#include "counts.hpp"
#include "exposure.hpp"

namespace audit {
struct Shape {
  Panels<7> longest{}, following{}, pieces_needed{};
  Panels<6> missing{};
  void add(Id page, const Scores &s, const Profile &pattern) {
    longest[pattern.longest].add(page, s);
    following[pattern.following].add(page, s);
    pieces_needed[pieces(pattern.widths)].add(page, s);
    missing[pattern.interior()].add(page, s);
  }
  void show(std::ostream &out, const std::string &source) {
    emit(out, "six", source + "_largest_piece", longest);
    emit(out, "six", source + "_after_last", following);
    emit(out, "six", source + "_pieces_needed", pieces_needed);
    emit(out, "six", source + "_internal_new_pairs", missing);
  }
};

struct Novel {
  Panel absent, clear, unknown, alphabetic, known;
  Panels<writers> chosen{};
  void add(Id page, const Scores &s, const Route &route, bool unseen,
           bool clean, bool letters) {
    absent.add(page, s);
    if (clean)
      clear.add(page, s);
    if (letters)
      alphabetic.add(page, s);
    (unseen ? unknown : known).add(page, s);
    chosen[route.source].add(page, s);
  }
  void report(std::ostream &out, std::string_view trial) {
    absent.emit(out, trial, "new", "all");
    clear.emit(out, trial, "new", "clear");
    unknown.emit(out, trial, "new", "unknown");
    alphabetic.emit(out, trial, "new", "letters");
    known.emit(out, trial, "new", "known");
    emit(out, trial, "new_source", chosen, names);
  }
};

struct Attribution {
  Panels<8> source{}, placed{}, trained{};
  Panels<writers> winners{};
  Panels<8> choices{};
  Panel clear, initial, later, unseen, ordinary, alpha;
  void add(Id page, const Scores &s, const Route &route, bool clean, bool first,
           bool unknown, bool alphabetic, At a, Id target) {
    source[a.sources(target)].add(page, s);
    placed[extension(a.available(), target)].add(page, s);
    trained[extension(a.t, target)].add(page, s);
    winners[route.source].add(page, s);
    choices.at(std::popcount(route.eligible)).add(page, s);
    if (clean)
      clear.add(page, s);
    (first ? initial : later).add(page, s);
    (unknown ? unseen : ordinary).add(page, s);
    if (alphabetic)
      alpha.add(page, s);
  }
  void report(std::ostream &out, std::string_view trial) {
    clear.emit(out, trial, "text", "clear");
    initial.emit(out, trial, "text", "first_paragraph");
    later.emit(out, trial, "text", "later_paragraph");
    unseen.emit(out, trial, "text", "unknown");
    ordinary.emit(out, trial, "text", "known");
    alpha.emit(out, trial, "text", "letters");
    emit(out, trial, "source", source, sets);
    emit(out, trial, "positions_on_left", placed, left_bins);
    emit(out, trial, "training_positions_on_left", trained, left_bins);
    emit(out, trial, "winner", winners, names);
    emit(out, trial, "eligible_count", choices);
  }
};

struct Facts {
  const Input &data;
  Table<Id> witness;
  Table<std::array<Id, 2>> rows;
  Id unknown;
  Prior prior;
  Id i = 0, current = pass, page = pass;
  bool clear = false, initial = false;
  explicit Facts(const Paths &p, const Input &d)
      : data(d), witness(p.file("overlap", "six")),
        rows(p.file("overlap", "rows")),
        unknown(std::filesystem::file_size(p.training() / "counts") / 4 - 1) {
    need(witness.size() == data.one_record.size() &&
             rows.size() == data.pages.size(),
         "Different exposure coverage");
  }
  void start(Id row, Id begin, Id end) {
    i = begin;
    current = row;
    initial = page != data.pages[row];
    page = data.pages[row];
    clear = !rows[row][0] && !rows[row][1];
    if (initial)
      prior.clear();
    Id start = begin - row - 2;
    auto view = data.one_record.view().subspan(start, end - begin);
    prior.paragraph(data.text.view(), begin, end, view);
    Id largest = 0;
    for (Id j = begin; j < end; ++j) {
      Id width = view[j - begin][0];
      need((width > 0) == (data.text[j] < unknown),
           "Unknown spelling mismatch");
      need(width <= j - begin + 1, "Match crossed Start");
      largest = std::max(largest, width);
    }
    need((view.back()[0] == end - begin) == bool(rows[row][0]) &&
             (largest >= 32) == bool(rows[row][1]),
         "Row exposure mismatch");
  }
};

struct Open {
  Id n, p, page;
  Id left;
  Six truth;
  bool available;
  Open(const Facts &f, Id pos, Id end)
      : n(pos - f.current - 2), p(pos), page(f.page), left(end - pos - 1),
        truth(after(f.data.text.view(), pos)), available(left >= 6) {
    need((f.witness[n] == pass) == !available, "Length disagreement");
    if (available) {
      Id site = f.witness[n];
      need((f.data.one_record[n + 6][0] >= 6) == bool(site),
           "Missing or surprising six-position witness");
      if (site)
        need(
            site + 6u <= f.data.train.size() &&
                std::ranges::equal(f.data.train.view().subspan(site, 6), truth),
            "Wrong training witness");
    }
  }
};

struct Exposure {
  Attribution words, sixes;
  Novel links, fresh;
  Panels<8> pair{};
  Panels<4> pair_words{}, letter_pairs{};
  Panels<2> left_unknown{}, left_unknown_letters{};
  Panel absent_next;
  Shape training, full;
  Panels<2> crossing{};
  std::ofstream examples;
  explicit Exposure(const Paths &p)
      : examples(output(p.output / "events.tsv")) {
    examples << "trial\tcut\trow\tpage\tsource\tclear\tunknown\tletters\tlonges"
                "t\tpieces\tcrossed\tabsent_pairs\n";
  }
  void event(std::string_view task, const Open &q, const Facts &f,
             const Route &r, bool unknown, bool alpha, const Profile &pattern,
             Id count) {
    examples << task << '\t' << q.n << '\t' << f.current << '\t' << q.page
             << '\t' << names[r.source] << '\t' << f.clear << '\t' << unknown
             << '\t' << alpha << '\t' << pattern.longest << '\t' << count
             << '\t' << pattern.following << '\t' << pattern.missing << '\n';
  }
  void first(const Facts &f, const Open &q, const Scores &s, const Route &r) {
    if (!q.left)
      return;
    auto obs = f.prior.get(q.p - f.i, 1);
    bool unseen = q.truth[0] >= f.unknown;
    bool letter = f.data.letters[q.truth[0]];
    words.add(q.page, s, r, f.clear, f.initial, unseen, letter, obs, 1);
    Id src = obs.sources(2);
    pair[src].add(q.page, s);
    if (src)
      return;
    bool left_not_trained = f.data.text[q.p] >= f.unknown;
    bool unknown = unseen || left_not_trained;
    bool both_letters = letter && f.data.letters[f.data.text[q.p]];
    links.add(q.page, s, r, unknown, f.clear, both_letters);
    Id state = Id(left_not_trained) + 2 * Id(unseen);
    pair_words[state].add(q.page, s);
    if (both_letters)
      letter_pairs[state].add(q.page, s);
    if (left_not_trained) {
      bool initial = f.prior.first_here(q.p - f.i);
      left_unknown[initial].add(q.page, s);
      if (both_letters)
        left_unknown_letters[initial].add(q.page, s);
    }
    if (!obs.available())
      absent_next.add(q.page, s);
    for (auto &x : s.impact)
      need(!x.before, "Literal or direct reply proposed an unavailable pair");
    if (s.impact[0].afterwards) {
      Profile a;
      a.add(1, obs.available());
      need(a.longest == 1, "Writer used an unobserved spelling");
      event("next", q, f, r, unknown, both_letters, a, 1);
    }
  }
  void six(const Facts &f, const Open &q, const Scores &s, const Route &r) {
    Id offset = q.p - f.i;
    auto a = f.prior.get(offset, 6);
    bool unknown = false, alpha = true;
    for (Id word : q.truth) {
      unknown |= word >= f.unknown;
      alpha &= bool(f.data.letters[word]);
    }
    sixes.add(q.page, s, r, f.clear, f.initial, unknown, alpha, a, 6);
    if (a.sources(6))
      return;
    fresh.add(q.page, s, r, unknown, f.clear, alpha);
    Range analysis(f.prior, offset);
    training.add(q.page, s, analysis.t);
    full.add(q.page, s, analysis.any);
    crossing[analysis.any.missing & 1].add(q.page, s);
    for (auto &x : s.impact)
      need(!x.before, "Literal or direct reply proposed an unavailable six");
    if (s.impact[0].afterwards) {
      Id count = pieces(analysis.any.widths);
      need(count >= 2, "New reply not assembled from known parts");
      event("six", q, f, r, unknown, alpha, analysis.any, count);
    }
  }
  void emit_table(const Paths &p) {
    examples.close();
    auto report = output(p.output / "exposure.tsv");
    Panel::header(report);
    words.report(report, "next");
    sixes.report(report, "six");
    emit(report, "next", "pair", pair, sets);
    links.report(report, "next");
    constexpr std::array word_status{"neither", "left", "right", "both"};
    constexpr std::array repeat{"seen", "first"};
    emit(report, "next", "unknown_in_new_pair", pair_words, word_status);
    emit(report, "next", "unknown_in_new_letters", letter_pairs, word_status);
    emit(report, "next", "left_unknown", left_unknown, repeat);
    emit(report, "next", "left_unknown_letters", left_unknown_letters, repeat);
    absent_next.emit(report, "next", "new", "unavailable");
    fresh.report(report, "six");
    training.show(report, "T");
    full.show(report, "all");
    emit(report, "six", "new_first_pair", crossing);
    report.close();
  }
};
} // namespace audit
