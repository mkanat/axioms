// A second process can see the text beyond each cut. It writes no answers.
#include "position.hpp"

#include <iostream>
#include <map>

using namespace prose;
using Count = uint64_t;
struct Row {
  Id whole, run;
};
struct Scores {
  Count first = 0, second = 0, third = 0, six = 0, full = 0;

  void add(Id n, Id length) {
    first += n > 0;
    second += n >= 2 && length >= 2;
    third += n >= 3 && length >= 3;
    six += length >= horizon && n == horizon;
    full += n == horizon;
  }
};

Id equal(const Reply &a, const Reply &b) {
  for (Id i = 0; i < horizon; ++i)
    if (a[i] != b[i])
      return i;
  return horizon;
}

struct Observation {
  Id page, row, left, before, after;
  bool distinct;
  Observation(Id p, Id r, Id length, const Reply &truth, const Reply &base,
              const Reply &trial)
      : page(p), row(r), left(length), before(equal(truth, base)),
        after(equal(truth, trial)), distinct(base != trial) {}
};

struct Panel {
  Count n = 0, two = 0, three = 0, six = 0;
  Scores before, after;
  Id prev = missing, row = missing;
  Count pages = 0, rows = 0;
  Count different = 0, win = 0, lose = 0, up = 0, down = 0, changed_first = 0,
        better_first = 0, worse_first = 0;
  int net = 0;
  void close() {
    up += net > 0;
    down += net < 0;
    net = 0;
  }
  void add(const Observation &s) {
    if (s.page != prev) {
      close();
      ++pages;
      prev = s.page;
    }
    if (s.row != row) {
      ++rows;
      row = s.row;
    }
    ++n;
    two += s.left >= 2;
    three += s.left >= 3;
    six += s.left >= horizon;
    before.add(s.before, s.left);
    after.add(s.after, s.left);
    if (s.left < horizon || !s.distinct)
      return;
    ++different;
    bool gain = s.after == horizon, loss = s.before == horizon;
    win += gain;
    lose += loss;
    net += int(gain) - int(loss);
  }
  void first(Id a, Id b, Id wanted) {
    changed_first += a != b;
    better_first += a != b && b == wanted;
    worse_first += a != b && a == wanted;
  }
  void report(std::string name) {
    close();
    require(after.six + lose == before.six + win &&
                after.first + worse_first == before.first + better_first,
            "Inconsistent paired changes");
    std::cout << name << ' ' << pages << ' ' << rows << ' ' << n << ' ' << two
              << ' ' << three << ' ' << six;
    for (auto a : {before, after})
      std::cout << ' ' << a.first << ' ' << a.second << ' ' << a.third << ' '
                << a.six << ' ' << a.full;
    std::cout << ' ' << changed_first << ' ' << better_first << ' '
              << worse_first << ' ' << different << ' ' << win << ' ' << lose
              << ' ' << up << ' ' << down << '\n';
  }
};

enum class Mode { first, columns, three, three_columns, supplied };
Mode choose(const std::string &name) {
  if (name == "one")
    return Mode::first;
  if (name == "one_col")
    return Mode::columns;
  if (name == "three")
    return Mode::three;
  if (name == "three_col")
    return Mode::three_columns;
  if (name == "file")
    return Mode::supplied;
  throw std::runtime_error("Unknown literal control");
}
struct Study {
  Text writer, target;
  File<Id> pages, seen;
  File<Row> screen;
  File<Literal> rare, shared;
  File<uint8_t> letters;

  explicit Study(Source s)
      : writer(s.index()), target(s.target()), pages(s.target() / "pages"),
        seen(s.table("overlap", "six")), screen(s.table("overlap", "rows")),
        rare(s.table("literal", "one")), shared(s.table("literal", "three")),
        letters(s.target() / "letters") {
    require(seen.size() == target.tokens() && rare.size() == seen.size() &&
                seen.size() == shared.size() &&
                screen.size() == target.rows() && pages.size() == target.rows(),
            "Inconsistent tables");
  }
  Reply literal(Mode m, Id i) const {
    bool use_three = m == Mode::three || m == Mode::three_columns;
    bool column = m == Mode::columns || m == Mode::three_columns;
    auto d = use_three ? shared[i] : rare[i];
    return d.answer(writer.words.view(), column);
  }
  void run(Mode base, Mode trial, const File<Written> *records) const {
    std::map<std::string, Panel> table;
    Id last = missing, last_used = missing;
    size_t k = 0;
    auto all = target.words.view();
    for (Id r = 0; r < target.rows(); ++r) {
      Id page = pages[r];
      bool first_row = page != last;
      last = page;
      auto passage = target.row(r);
      bool visible = false;
      bool clear = !(screen[r].whole || screen[r].run);
      for (Id q = 1; q <= passage.size(); ++q) {
        Id pos = target.starts[r] + q - 1;
        Id i = pos - r - 2;
        Id n = passage.size() - q;
        if (rare[i].width > q || (n < horizon) != (seen[i] == missing))
          throw std::runtime_error("Mismatch in prefix sizes");
        visible |= rare[i].width >= 32;
        Reply truth = after(all, pos);
        Reply a = literal(base, i);
        bool has =
            !records || (k < records->size() && (*records)[k].number == i);
        Reply b = a;
        if (!records)
          b = literal(trial, i);
        else if (has) {
          b = (*records)[k++].proposal;
          if (b[0] != missing) {
            bool done = false;
            for (Id token : b) {
              if (token >= letters.size() || (done && token != 0))
                throw std::runtime_error("Invalid reply or tokens after End");
              done |= token == 0;
            }
          } else if (b != abstention()) {
            throw std::runtime_error("Invalid abstention");
          }
        }
        Observation t(page, r, n, truth, a, b);
        auto take = [&](const char *key) {
          Panel &p = table[key];
          p.add(t);
          p.first(a.front(), b.front(), truth.front());
        };
        take("all");
        if (clear)
          take("clear");
        if (!visible)
          take("no_prior_32");
        take(first_row ? "first_row" : "later_row");
        if (!rare[i].width)
          take("unknown_last");
        if (n && letters[truth[0]])
          take("word");
        if (seen[i] == 0) {
          take("new");
          if (clear)
            take("clear_new");
          if (std::ranges::all_of(truth, [&](Id w) { return letters[w]; }))
            take("new_words");
        }
        if (!has || !records)
          continue;
        take("issued");
        if (last_used != page) {
          take("first_page");
          last_used = page;
        }
        if (clear)
          take("issued_clear");
        if (seen[i] == 0)
          take("issued_new");
        if (t.distinct)
          take("changed");
      }
    }
    if (records && k != records->size())
      throw std::runtime_error("Unused answers or wrong order");
    for (auto &[s, p] : table)
      p.report(s);
  }
};

int main(int argc, char **argv) try {
  if (argc != 5 && argc != 6)
    throw std::runtime_error("Expected root split base comparison [path]");
  Mode base = choose(argv[3]), trial = choose(argv[4]);
  require(base != Mode::supplied && (trial == Mode::supplied) == (argc == 6),
          "Incorrect trial mode");
  Study work({argv[1], argv[2]});
  std::cout << "group pages rows n n2 n3 n6 base1 base2 base3 base6 base_full "
               "trial1 trial2 trial3 trial6 trial_full diff1 win1 lose1 diff6 "
               "win6 lose6 pages_up pages_down\n";
  if (trial == Mode::supplied) {
    File<Written> answers(argv[5]);
    work.run(base, trial, &answers);
  } else
    work.run(base, trial, nullptr);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
