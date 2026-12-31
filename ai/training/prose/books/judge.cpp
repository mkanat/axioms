// Compare sealed answers only. This process may read both future positions
// and later widths. It supplies no evidence to the writing process.
#include "examples.hpp"
#include <unordered_set>

using namespace books;

namespace {
struct Pair {
  Method base, trial;
};
constexpr Pair pairs[]{{One, Three},        {OneCol, ThreeCol},
                       {One, OneCol},       {Three, ThreeCol},
                       {One, Return},       {OneCol, ReturnCol},
                       {fallback, Joint},   {fallback_col, JointCol},
                       {Earlier, Joint},    {EarlierCol, JointCol},
                       {Prefix, Joint},     {PrefixCol, JointCol},
                       {Shuffle, Earlier},  {ShuffleCol, EarlierCol},
                       {fallback, Earlier}, {fallback_col, EarlierCol},
                       {One, RFirst},       {OneCol, RFirstCol},
                       {One, JFirst},       {OneCol, JFirstCol},
                       {Return, RFirst},    {ReturnCol, RFirstCol},
                       {RFirst, JFirst},    {RFirstCol, JFirstCol},
                       {Prefix, Last1},     {PrefixCol, Last1Col},
                       {Last1, Last10},     {Last1Col, Last10Col},
                       {Last10, Last100},   {Last10Col, Last100Col},
                       {Last100, Joint},    {Last100Col, JointCol},
                       {Last1, Joint},      {Last1Col, JointCol},
                       {Last10, Joint},     {Last10Col, JointCol}};
enum Panel {
  All,
  Clear,
  Middle,
  Alphabetic,
  Interior,
  Fresh,
  ClearFresh,
  Local,
  Unseen,
  ClearUnseen,
  UnknownLast,
  NoLetters,
  FourLetters,
  ClearFour,
  Panels
};
constexpr std::array<const char *, Panels> groups{
    "all",          "clear",      "middle",       "letters",   "interior",
    "new",          "clear_new",  "book_only",    "unseen",    "clear_unseen",
    "unknown_last", "no_letters", "four_letters", "clear_four"};
enum Metric { First, End, Real, Two, ThreeReal, Six, Complete, Short, Metrics };
constexpr std::array<const char *, Metrics> metrics{
    "first", "end", "real", "two", "three", "six", "full", "short"};
constexpr std::array<Id, Metrics> need{1, 1, 1, 2, 3, 6, 6, 6};

Id equal(const Tail &a, const Tail &b) {
  for (Id i = 0; i < horizon; ++i)
    if (a[i] != b[i])
      return i;
  return horizon;
}

struct Comparisons {
  std::array<Id, Methods> hit;
  std::array<Id, std::size(pairs)> same;
  Comparisons(const Answers &a, const Tail &target) {
    for (Id k = 0; k < Methods; ++k)
      hit[k] = equal(a[k], target);
    for (Id k = 0; k < std::size(pairs); ++k)
      same[k] = equal(a[pairs[k].base], a[pairs[k].trial]);
  }
};

struct Count {
  Id n = 0, before = 0, after = 0, changed = 0, win = 0, loss = 0;
  void add(bool left, bool right, bool different) {
    ++n;
    before += left;
    after += right;
    changed += different;
    win += right && !left;
    loss += left && !right;
  }
};

struct Report {
  Count count[Panels][Metrics][std::size(pairs)]{};
  void add(Panel g, Metric m, const Comparisons &results) {
    Id w = need[m];
    for (Id k = 0; k < std::size(pairs); ++k)
      count[g][m][k].add(results.hit[pairs[k].base] >= w,
                         results.hit[pairs[k].trial] >= w, results.same[k] < w);
  }
  void standard(Panel g, const Comparisons &results, Id remaining) {
    add(g, First, results);
    add(g, Complete, results);
    add(g, remaining ? Real : End, results);
    if (remaining >= 2)
      add(g, Two, results);
    if (remaining >= 3)
      add(g, ThreeReal, results);
    if (remaining >= horizon)
      add(g, Six, results);
    else if (remaining)
      add(g, Short, results);
  }
  void letters(Panel g, const Comparisons &results, Id n) {
    for (Metric m : {Real, Two, ThreeReal, Six})
      if (n >= need[m])
        add(g, m, results);
  }
  void emit(std::ostream &out, Id book) const {
    for (Id g = 0; g < Panels; ++g)
      for (Id m = 0; m < Metrics; ++m)
        for (Id k = 0; k < std::size(pairs); ++k) {
          auto c = count[g][m][k];
          if (!c.n)
            continue;
          require(c.after + c.loss == c.before + c.win &&
                      c.win + c.loss <= c.changed,
                  "Impossible paired count");
          out << book << '\t' << groups[g] << '\t' << metrics[m] << '\t'
              << names[pairs[k].base] << '\t' << names[pairs[k].trial] << '\t'
              << c.n << '\t' << c.before << '\t' << c.after << '\t' << c.changed
              << '\t' << c.win << '\t' << c.loss << '\n';
        }
  }
};

struct Hash {
  size_t operator()(const Tail &words) const {
    Wide h = 1;
    for (Id word : words)
      h = (h + word) * 0x9e3779b185ebca87ull;
    return mix(h);
  }
};

// Directly enumerate all windows ending in a visible position in the same
// paragraph. Keep earlier windows on paragraph changes and reset each book.
struct Visible {
  std::unordered_set<Tail, Hash> windows;
  void add(View prefix) {
    if (prefix.size() >= horizon) {
      Tail tail;
      std::ranges::copy(prefix.last(horizon), tail.begin());
      windows.insert(tail);
    }
  }
  bool knows(const Tail &tail) const { return windows.contains(tail); }
};

struct Proposals {
  Id abstain = 0, stop = 0, real = 0, hits = 0;
  Id changed = 0, changed_six = 0, fresh = 0, fresh_hits = 0, novel = 0,
     novel_hits = 0;
  void add(Tail reply, bool hit) {
    abstain += reply[0] == missing;
    stop += reply[0] == 0;
    real += six(reply);
    hits += six(reply) && hit;
  }
  void observe(bool train, bool book, bool hit) {
    ++changed_six;
    fresh += !train;
    fresh_hits += !train && hit;
    novel += !train && !book;
    novel_hits += !train && !book && hit;
  }
  void emit(std::ostream &out, Id book, Id method, bool novelty) const {
    out << book << '\t' << names[method] << '\t' << abstain << '\t' << stop
        << '\t' << real << '\t' << hits << '\t';
    if (novelty)
      out << changed << '\t' << changed_six << '\t' << fresh << '\t'
          << fresh_hits << '\t' << novel << '\t' << novel_hits;
    else
      out << "\t\t\t\t\t";
    out << '\n';
  }
};

struct Exposure {
  Id whole, run;
};

struct Judge {
  Input in;
  File<Reply> one, joint;
  File<Answers> issued;
  File<Exposure> rows;
  File<Id> seen, matches;
  std::ofstream paired, proposals;
  Id checked = 0;
  Samples samples;
  explicit Judge(const Files &f)
      : in(f), one(f.table("literal", "one")), joint(f.source("j")),
        issued(f.source("answers")), rows(f.table("overlap", "rows")),
        seen(f.table("overlap", "six")), matches(f.source("matches")),
        paired(f.path("paired.tsv")), proposals(f.path("proposals.tsv")) {
    require(issued.size() == in.tokens() && one.size() == issued.size() &&
                joint.size() == issued.size() && seen.size() == issued.size() &&
                rows.size() == in.rows(),
            "Incomplete ledgers");
    paired.exceptions(std::ios::badbit | std::ios::failbit);
    proposals.exceptions(std::ios::badbit | std::ios::failbit);
    paired << "book\tgroup\tmetric\tbase\ttrial\tn\tbefore\tafter\tchanged\twin"
              "\tloss\n";
    proposals << "book\tmethod\tabstain\tstop\tsix\thit\tchanged\tchanged_"
                 "six\tnew\tnew_hit\tunseen\tunseen_hit\n";
  }

  void score_proposals(std::array<Proposals, Methods> &results, Id i,
                       const Answers &a, const Tail &truth,
                       const Visible &book) {
    for (Id k = 0; k < Methods; ++k)
      results[k].add(a[k], a[k] == truth);
    for (auto [t, m] : {Pair{One, Return}, Pair{OneCol, ReturnCol},
                        Pair{fallback, Joint}, Pair{fallback_col, JointCol}}) {
      if (a[m] == a[t])
        continue;
      auto &report = results[m];
      ++report.changed;
      if (!six(a[m]))
        continue;
      bool known = book.knows(a[m]);
      bool training = false;
      if (m == Return || m == ReturnCol) {
        require(query(a, m), "Missing return query");
        training = matches[checked++] != 0;
      } else {
        Id origin = m == Joint ? joint[i].whole : joint[i].column;
        Id r = in.row_at(origin);
        require(known && origin + horizon < in.stop(r) &&
                    prose::after(in.text, origin) == a[m],
                "Unwitnessed direct reply");
        training = one[origin + horizon - r - 2].width >= horizon;
      }
      if (truth == a[m])
        require((seen[i] != 0) == training, "Incorrect proposal exposure");
      report.observe(training, known, truth == a[m]);
    }
  }

  void score_book(Id begin, Id stop) {
    Id book = in.pages[begin];
    Id first = in.first(begin) - begin - 2;
    Id size = in.starts[stop] - stop - 2 - first;
    Visible visible;
    Report report;
    std::array<Proposals, Methods> replies{};
    for (Id r = begin; r < stop; ++r) {
      auto paragraph = in.row(r);
      Id last = in.stop(r) - r - 3;
      require((one[last].width == paragraph.size()) == bool(rows[r].whole),
              "Inconsistent whole paragraph exposure");
      bool clear = !rows[r].whole && !rows[r].run, shared = false;
      for (Id p = in.first(r); p < in.stop(r); ++p) {
        Id q = p - in.first(r) + 1, remaining = paragraph.size() - q;
        Id i = p - r - 2;
        visible.add(paragraph.first(q));
        const auto &a = issued[i];
        Tail target = prose::after(in.text, p);
        Comparisons results(a, target);
        score_proposals(replies, i, a, target, visible);
        shared |= one[i].width >= 32;
        report.standard(All, results, remaining);
        if (clear) {
          report.standard(Clear, results, remaining);
          if (i - first >= size / 20 && i - first < size - size / 20)
            report.standard(Middle, results, remaining);
        }
        if (!one[i].width)
          report.standard(UnknownLast, results, remaining);
        Id letters = 0;
        while (letters < horizon && in.letters[target[letters]])
          ++letters;
        report.letters(Alphabetic, results, letters);
        bool interior = q >= 8 && remaining >= 8 &&
                        in.letters[in.text[p - 1]] && in.letters[in.text[p]] &&
                        one[i + 8].width < 16;
        if (interior)
          report.letters(Interior, results, letters);
        require((seen[i] == missing) == (remaining < horizon),
                "Inconsistent remaining positions");
        if (remaining < horizon)
          continue;
        bool training = seen[i] != 0;
        bool local = visible.knows(target);
        require(training == (one[i + horizon].width >= horizon) &&
                    local == (joint[i + horizon].width >= horizon),
                "Inconsistent six exposure");
        const auto count =
            std::ranges::count_if(target, [&](Id x) { return in.letters[x]; });
        if (!count)
          report.add(NoLetters, Six, results);
        if (count >= 4) {
          report.add(FourLetters, Six, results);
          if (clear)
            report.add(ClearFour, Six, results);
        }
        if (clear)
          samples.add(in, i, r, a, target, training, local, interior);
        if (training)
          continue;
        report.add(Fresh, Six, results);
        report.add(local ? Local : Unseen, Six, results);
        if (clear) {
          report.add(ClearFresh, Six, results);
          if (!local)
            report.add(ClearUnseen, Six, results);
        }
        require(results.hit[One] < horizon && results.hit[OneCol] < horizon &&
                    results.hit[Three] < horizon &&
                    results.hit[ThreeCol] < horizon,
                "New answer from pure training");
        if (!local)
          for (auto m :
               {Earlier, EarlierCol, Prefix, PrefixCol, Joint, JointCol, Last1,
                Last1Col, Last10, Last10Col, Last100, Last100Col})
            require(results.hit[m] < horizon, "New direct local answer");
      }
      require(shared == bool(rows[r].run), "Inconsistent 32-position exposure");
    }
    report.emit(paired, book);
    for (Id k = 0; k < Methods; ++k)
      replies[k].emit(proposals, book, k,
                      k == Return || k == ReturnCol || k == Joint ||
                          k == JointCol);
  }

  void run() {
    for (Id r = 0, z; r < in.rows(); r = z) {
      for (z = r + 1; z < in.rows() && !in.initial(z); ++z) {
      }
      score_book(r, z);
    }
    require(checked == matches.size(), "Unused queries");
    paired.close();
    proposals.close();
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split scratch destination");
  Files files(argv[1], argv[2], argv[3], argv[4]);
  Judge judge(files);
  judge.run();
  judge.samples.emit(judge.in, judge.issued, files.path("examples.tsv"));
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
