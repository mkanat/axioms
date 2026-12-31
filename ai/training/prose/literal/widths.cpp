// Characterize the evidence available at every chosen width. The author's
// continuation is never read. The separate screen is applied after counting.
#include "../position.hpp"
#include <iostream>
#include <string_view>

namespace prose {
struct Screen {
  Id whole, run;
};
struct Cell {
  Id n = 0, longest = 0, at_start = 0;
  Id single = 0, repeats = 0, two = 0, many = 0, within = 0;
  Id fixed = 0, unique = 0, tied = 0;
  Id all_fixed = 0, all_unique = 0, all_tied = 0;
  Id later = 0, first_differs = 0, differs = 0;

  void add(Id visible, const Literal &c, bool changed) {
    ++n;
    longest = std::max(longest, c.width);
    at_start += visible == c.width;
    if (!c.width)
      return;
    if (c.n == 1) {
      ++single;
      return;
    }
    repeats += c.pages == 1;
    two += c.pages == 2;
    many += c.pages >= 3;
    within += c.pages < c.n;
    auto count = [&](Id winner, Id mask, Id &same, Id &one, Id &tie) {
      if (winner == c.n)
        ++same;
      else if (c.flags & mask)
        ++tie;
      else
        ++one;
    };
    count(c.first_votes, 4, fixed, unique, tied);
    count(c.votes, 1, all_fixed, all_unique, all_tied);
    later += bool(c.flags & 2);
    first_differs += changed;
    differs += c.whole != c.column;
  }

  void write(std::string_view scope, std::string_view name,
             std::string_view label) const {
    Id repeated = repeats + two + many;
    if (repeated != fixed + unique + tied ||
        repeated != all_fixed + all_unique + all_tied || fixed < all_fixed ||
        first_differs > differs || tied > later ||
        (label != "all" && label != "0" && n != repeated + single))
      throw std::runtime_error("Width partition mismatch");
    std::cout << scope << '\t' << name << '\t' << label;
    for (Id x : {n, longest, at_start, single, repeats, two, many, within,
                 fixed, unique, tied, all_fixed, all_unique, all_tied, later,
                 first_differs, differs})
      std::cout << '\t' << x;
    std::cout << '\n';
  }
};

constexpr std::string_view widths[]{"0", "1", "2",    "3",     "4",   "5",
                                    "6", "7", "8-15", "16-31", "32+", "all"};
struct Panel {
  Cell cells[std::size(widths)]{};
  void add(Id cut, const Literal &c, bool first_differs) {
    Id j = c.width < 8 ? c.width : c.width < 16 ? 8 : c.width < 32 ? 9 : 10;
    cells[j].add(cut, c, first_differs);
    cells[11].add(cut, c, first_differs);
  }
  void write(bool clear, std::string_view name) const {
    for (size_t j = 0; j < std::size(widths); ++j)
      cells[j].write(clear ? "clear" : "all", name, widths[j]);
  }
};

void widths_at(Source source) {
  File<Id> train(source.index() / "text"), starts(source.target() / "starts");
  File<Screen> screen(source.table("overlap", "rows"));
  File<Literal> a(source.table("literal", "one")),
      b(source.table("literal", "three"));
  require(starts.size() == screen.size() + 1 && a.size() == b.size(),
          "Different requests");
  Panel one[2], three[2];
  Id i = 0;
  for (Id r = 0; r < screen.size(); ++r) {
    bool clear = !(screen[r].whole || screen[r].run);
    Id stop = starts[r + 1] - starts[r];
    for (Id cut = 1; cut < stop; ++cut, ++i) {
      auto add = [&](const Literal &c, Panel *panels) {
        bool different = c.whole != c.column;
        bool first = different && train[c.whole + 1] != train[c.column + 1];
        if (different && !first &&
            c.answer(train.view(), false) == c.answer(train.view(), true))
          throw std::runtime_error("Noncanonical origin");
        panels[0].add(cut, c, first);
        if (clear)
          panels[1].add(cut, c, first);
      };
      add(a[i], one);
      add(b[i], three);
    }
  }
  require(i == a.size(), "Missing requests");
  std::cout
      << "scope\trule\twidth\tn\tmaximum\tat_start\tsingle\trepeat_one_page"
         "\ttwo_pages\tthree_plus\twithin_page\tfirst_same\tfirst_unique"
         "\tfirst_tie\twhole_same\twhole_unique\twhole_tie\tcolumn_tie"
         "\tfirst_differs\treply_differs\n";
  for (Id clear = 0; clear < 2; ++clear) {
    one[clear].write(clear, "one");
    three[clear].write(clear, "three");
  }
}
} // namespace prose

int main(int argc, char **argv) try {
  if (argc != 3)
    throw std::runtime_error("Give corpus root and split");
  prose::widths_at({argv[1], argv[2]});
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
