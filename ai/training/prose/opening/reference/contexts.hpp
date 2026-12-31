// A cue is U at signed position h from the observed origin. Its alternatives
// are the possible occupants of U's column -h. A zero denotes no visible cell.
#pragma once
#include "../../position.hpp"
#include <iostream>
#include <vector>

namespace reference {
using namespace prose;
constexpr int radius = 6;
constexpr Id limit = 100000;
using Codes = std::array<Id, 2 * radius + 1>;
constexpr Id code(Id u, int h) { return 16 * u + radius + h; }
constexpr Id spelling(Id key) { return key / 16; }
constexpr int distance(Id key) { return static_cast<int>(key % 16) - radius; }

struct Use {
  Id row, pos;
};

struct Context {
  Codes cells{};
  Id operator[](int h) const { return cells[radius + h]; }
  Id center() const { return (*this)[0]; }
};

using Triple = std::array<Context, 3>;

struct Questions {
  Path work;
  Text target;
  File<Id> counts;
  File<uint8_t> letters;
  std::vector<uint8_t> allowed;

  Questions(Source s, Path out)
      : work(std::move(out)), target(s.target()), counts(s.index() / "counts"),
        letters(s.dir() / "train" / "letters"), allowed(letters.size()) {
    require(counts.size() == letters.size() + 1 &&
                letters.size() < missing / 16,
            "Unexpected training alphabet");
    for (Id z = 1; z < letters.size(); ++z) {
      Id n = counts[z + 1] - counts[z];
      allowed[z] = letters[z] && n && n < limit;
    }
  }

  Context visible(Use use, bool both) const {
    // No access to the paragraph length or any later positions in the left
    // view.
    Id origin = target.starts[use.row] + use.pos;
    Context c;
    for (int i = 0; i <= radius && i <= int(use.pos); ++i)
      c.cells[radius - i] = target.words[origin - i];
    if (both)
      for (int i = 1; i <= radius; ++i) {
        Id u = target.words[origin + i];
        if (!u)
          break;
        c.cells[radius + i] = u;
      }
    return c;
  }

  template <class F> void each(const std::string &view, F f) const {
    bool both = view == "both";
    require(both || view == "plain" || view == "linked", "Unknown task");
    std::ifstream rows(work / (both ? "linked" : view));
    require(rows.good(), "Missing positions");
    Use a, b, c;
    while (rows >> a.row) {
      rows >> a.pos >> b.row >> b.pos >> c.row >> c.pos;
      require(!rows.fail() && a.row < b.row && b.row < c.row, "Bad question");
      Triple t{visible(a, both), visible(b, both), visible(c, both)};
      Id x = t.back().center();
      require(x && x == t.front().center() && x == t[1].center(),
              "Unequal Mass");
      f(t);
    }
    require(rows.eof(), "Invalid address");
  }

  template <class F> void cues(const Context &c, F f) const {
    for (int h = -radius; h <= radius; ++h) {
      Id u = c[h];
      if (u != c.center() && u < allowed.size() && allowed[u])
        f(u, h);
    }
  }
};

struct Cell {
  uint64_t start;
  Id key, three, total, pad;
};
static_assert(sizeof(Cell) == 24);
} // namespace reference
