// A separate pass scores complete ledgers. No code here can change a choice.
#include "choose.hpp"
#include <iostream>

namespace literal::study {
using check::Words;

Words answer(View source, Id p) {
  Words w{};
  if (!p)
    w.fill(UINT32_MAX);
  else
    for (auto &x : w)
      if (!(x = source[++p]))
        break;
  return w;
}

struct Outcome {
  Words reply;
  Id correct;
  Outcome() = default;
  Outcome(Words w, const Words &truth) : reply(w), correct(0) {
    while (correct < horizon && w[correct] == truth[correct])
      ++correct;
  }
};

struct Total {
  Wide n = 0, n2 = 0, n3 = 0, n6 = 0, available = 0;
  Wide next = 0, second = 0, third = 0, six = 0, full = 0;
  Wide end = 0, end_hit = 0;
  void add(const Outcome &o, Id left) {
    ++n;
    n2 += left >= 2;
    n3 += left >= 3;
    n6 += left >= horizon;
    available += o.reply[0] != UINT32_MAX;
    next += o.correct >= 1;
    second += o.correct >= 2 && left >= 2;
    third += o.correct >= 3 && left >= 3;
    six += o.correct == horizon && left >= horizon;
    full += o.correct == horizon;
    end += !o.reply[0];
    end_hit += !o.reply[0] && !left;
  }
  void write(std::ostream &s) const {
    for (Wide k : {n, n2, n3, n6, available, next, second, third, six, full,
                   end, end_hit})
      s << '\t' << k;
    s << '\n';
  }
};

// "First" selects the first changed proposal per article *before* checking
// for six real tokens. A shorter remainder never promotes a later change.
struct Event {
  Id page;
  bool eligible, changed, before, after;
  Event(Id p, Id left, const Outcome &a, const Outcome &b, bool first)
      : page(p), eligible(first || left >= horizon),
        changed(first ? a.reply[0] != b.reply[0] : a.reply != b.reply),
        before(a.correct >= (first ? 1u : horizon)),
        after(b.correct >= (first ? 1u : horizon)) {}
};
struct Counter {
  Id current = UINT32_MAX;
  int net = 0;
  bool first = false, eligible = false;
  Wide n = 0, changed = 0, a = 0, b = 0, gain = 0, loss = 0;
  Wide pages = 0, up = 0, down = 0, n_first = 0, win_first = 0, lose_first = 0;
  void close() {
    up += net > 0;
    down += net < 0;
    pages += eligible;
    first = eligible = false;
    net = 0;
  }
  void add(const Event &e) {
    if (current != e.page) {
      close();
      current = e.page;
    }
    bool earliest = e.changed && !first;
    first |= e.changed;
    if (!e.eligible)
      return;
    eligible = true;
    ++n;
    changed += e.changed;
    a += e.before;
    b += e.after;
    bool win = e.after && !e.before, lose = e.before && !e.after;
    gain += win;
    loss += lose;
    net += int(win) - int(lose);
    n_first += earliest;
    win_first += earliest && win;
    lose_first += earliest && lose;
  }
  void write(std::ostream &s) {
    close();
    if (b + loss != a + gain || gain + loss > changed || n_first > pages ||
        win_first + lose_first > n_first)
      throw std::runtime_error("Inconsistent paired counts");
    for (Wide k : {n, changed, a, b, gain, loss, pages, up, down, n_first,
                   win_first, lose_first})
      s << '\t' << k;
    s << '\n';
  }
};

using Labels = std::vector<std::string>;
Labels cross(const Labels &a, const Labels &b) {
  Labels out;
  for (const auto &x : a)
    for (const auto &y : b)
      out.push_back(x + "/" + y);
  return out;
}
const Labels widths{"0", "1", "2", "3", "4", "5", "6", "7", "8+"};
const Labels deltas{"1", "2", "3", "4", "5+"};
const Labels support{"one_site", "one_page_repeat", "two_pages_two",
                     "two_pages_more"};
const Labels high_votes{"single_site", "tied_single", "tied_repeat",
                        "unique_repeat"};
const Labels low_votes{"silent", "tied_single", "tied_repeat", "minority",
                       "half",   "majority",    "all"};

struct Stratum {
  std::string name;
  Labels labels;
  std::vector<Counter> cells;
  Stratum(const std::string &s, Labels v)
      : name(s), labels(std::move(v)), cells(labels.size()) {}
  void add(size_t i, const Event &e) { cells[i].add(e); }
};

// All these breakdowns require a strictly longer One. Each contrast treats
// the shorter Three as the starting decision.
struct Breakdown {
  Stratum overall{"width_change", {"any"}};
  Stratum one_width{"one_width", widths}, three_width{"three_width", widths};
  Stratum delta{"extra", deltas}, source{"support", support};
  Stratum many{"three_sites",
               {"zero", "3-4", "5-9", "10-29", "30-99", "100-999", "1000+"}};
  Stratum high{"one_votes", high_votes}, low{"three_votes", low_votes};
  Stratum gain_votes{"extra/three_votes", cross(deltas, low_votes)};
  Stratum gain_width{"extra/one_width", cross(deltas, widths)};
  Stratum gain_source{"extra/support", cross(deltas, support)};
  Stratum both_votes{"one_votes/three_votes", cross(high_votes, low_votes)};
  Stratum near{"single_extra_one_site_width/three_votes",
               cross(widths, low_votes)};
  Stratum prior{"already_matched_32", {"no", "yes"}};

  void add(const Event &e, bool first, const Reply &a, const Reply &b,
           bool seen) {
    Id n = b.sites, d = std::min(5u, a.width - b.width) - 1;
    Id v = first ? b.first_votes : b.votes;
    Id u = first ? a.first_votes : a.votes;
    Id bit = first ? 4u : 1u;
    Id h = a.sites == 1 ? 0 : !(a.flags & bit) ? 3 : u == 1 ? 1 : 2;
    Id l = !n              ? 0
           : b.flags & bit ? (v == 1 ? 1 : 2)
           : v == n        ? 6
           : v * 2 == n    ? 4
           : v > n / 2     ? 5
                           : 3;
    Id c = a.sites == 1 ? 0 : a.pages == 1 ? 1 : a.sites == 2 ? 2 : 3;
    Id w = std::min(8u, a.width);
    overall.add(0, e);
    one_width.add(w, e);
    three_width.add(std::min(8u, b.width), e);
    delta.add(d, e);
    source.add(c, e);
    many.add(!n         ? 0
             : n < 5    ? 1
             : n < 10   ? 2
             : n < 30   ? 3
             : n < 100  ? 4
             : n < 1000 ? 5
                        : 6,
             e);
    high.add(h, e);
    low.add(l, e);
    gain_votes.add(d * low_votes.size() + l, e);
    gain_width.add(d * widths.size() + w, e);
    gain_source.add(d * support.size() + c, e);
    both_votes.add(h * low_votes.size() + l, e);
    if (!d && !c)
      near.add(w * low_votes.size() + l, e);
    prior.add(seen, e);
  }
  void write(std::ostream &s, const std::string &prefix) {
    for (auto p : {&overall, &one_width, &three_width, &delta, &source, &many,
                   &high, &low, &gain_votes, &gain_width, &gain_source,
                   &both_votes, &near, &prior})
      for (size_t i = 0; i < p->cells.size(); ++i) {
        auto &x = p->cells[i];
        if (!x.n)
          continue;
        s << prefix << p->name << '\t' << p->labels[i];
        x.write(s);
      }
  }
};

struct Study {
  std::array<Total, rules> score{};
  std::array<std::array<Counter, rules>, 2> changes{};
  std::array<Breakdown, 2> cells;
  static Rule base(bool first, Id j) {
    if (j == three_tie || j == three_first || j == short_three ||
        j == short_three_col || j == priority_three)
      return first ? three_col : three;
    return first ? one_col : one;
  }
  using Results = std::array<Outcome, rules>;
  void add(Id page, Id left, const Reply &a, const Reply &b, const Results &out,
           bool seen) {
    for (Id j = 0; j < rules; ++j) {
      score[j].add(out[j], left);
      for (bool first : {true, false}) {
        Id k = base(first, j);
        if (k != j)
          changes[first][j].add(Event(page, left, out[k], out[j], first));
      }
    }
    if (a.width > b.width)
      for (bool first : {true, false}) {
        Event e(page, left, out[first ? three_col : three],
                out[first ? one_col : one], first);
        cells[first].add(e, first, a, b, seen);
      }
  }
  void write(const std::string &name, std::ostream &totals,
             std::ostream &pairs) {
    for (Id j = 0; j < rules; ++j) {
      totals << name << '\t' << names[j];
      score[j].write(totals);
    }
    for (bool first : {true, false}) {
      auto label = first ? "next" : "six";
      for (Id j = 0; j < rules; ++j) {
        Id k = base(first, j);
        if (k == j)
          continue;
        pairs << name << '\t' << label << '\t' << names[k] << '\t' << names[j]
              << "\tall\tall";
        changes[first][j].write(pairs);
      }
      std::string prefix =
          name + "\t" + label +
          (first ? "\tthree_col\tone_col\t" : "\tthree\tone\t");
      cells[first].write(pairs, prefix);
    }
  }
};

void run(const Path &base, const std::string &split, const Path &out,
         const std::string &screen) {
  Path dir = base / "prose", query = dir / split, literal = dir / "literal";
  Map<Id> t(base / "links" / "index" / "text"), q(query / "text"),
      starts(query / "starts"), pages(query / "pages");
  Map<Reply> a(literal / (split + ".one")), b(literal / (split + ".three"));
  Map<Extra> controls(literal / (split + ".extra"));
  Map<ties::Both> tied(literal / (split + ".ties"));
  if (a.n != b.n || a.n != controls.n || a.n != tied.n ||
      starts.n != pages.n + 1 || q.n != a.n + pages.n + 2 ||
      starts.data().back() != q.n)
    throw std::runtime_error("Inconsistent scoring tables");
  std::vector<bool> include(pages.n, false);
  if (screen != "none") {
    Map<Id> marks(screen);
    if (marks.n != 2 * pages.n)
      throw std::runtime_error("Inconsistent overlap screen");
    for (Id i = 0; i < pages.n; ++i)
      include[i] = !(marks.base[2 * i] || marks.base[2 * i + 1]);
  }
  Study all, clear;
  for (Id row = 0; row < pages.n; ++row) {
    bool seen = false;
    Id stop = starts.base[row + 1] - 1;
    for (Id p = starts.base[row]; p < stop; ++p) {
      Id i = p - row - 2;
      auto &high = a.base[i];
      auto &low = b.base[i];
      seen |= high.width >= 32;
      auto choices = select(high, low, controls.base[i], tied.base[i]);
      auto truth = answer(q.data(), p);
      Study::Results scores;
      for (Id j = 0; j < rules; ++j)
        scores[j] = Outcome(answer(t.data(), choices[j]), truth);
      auto count = [&](Study &s) {
        s.add(pages.base[row], stop - p - 1, high, low, scores, seen);
      };
      count(all);
      if (include[row])
        count(clear);
    }
  }
  std::ofstream totals(out / "totals.tsv"), pairs(out / "paired.tsv");
  totals.exceptions(std::ios::badbit | std::ios::failbit);
  pairs.exceptions(std::ios::badbit | std::ios::failbit);
  totals << "scope\trule\tn\tn2\tn3\tn6\tcovered\tnext\ttwo\tthree\tsix\tfull\t"
            "end\tend_correct\n";
  pairs << "scope\tobjective\tbase\ttrial\tgroup\tvalue\tn\tchanged\tbefore\taf"
           "ter"
        << "\tgains\tlosses\tpages\tup\tdown\tfirst_changed\tfirst_"
           "gains\tfirst_losses\n";
  all.write("all", totals, pairs);
  if (screen != "none")
    clear.write("clear", totals, pairs);
  totals.close();
  pairs.close();
}
} // namespace literal::study

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error(
        "Expected base, split, output, overlap path or none");
  literal::study::run(argv[1], argv[2], argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
