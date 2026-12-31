// Locate both copies by counting from the start of the first. Only observed
// training positions can support a proposed return. End separates paragraphs.
#include "../../position.hpp"
#include <iostream>
#include <sstream>
#include <utility>
#include <vector>

namespace {
using namespace prose;
using Key = std::pair<Id, Id>;
struct Answers {
  bool seen{}, any{}, exact{}, near{}, halves{}, literal{};
};

struct Search {
  File<Id> data, counts, locations;
  Span text;
  explicit Search(const Path &folder)
      : data(folder / "text"), counts(folder / "counts"),
        locations(folder / "positions"), text(data.view()) {
    require(counts.size() >= 2 && counts[0] == 0 && counts[1] == 0 &&
                counts.view().back() == locations.size(),
            "Index mismatch");
  }

  // Positions are sorted by the last, second-last and third-last letters or
  // words in each triple. A zero at -1 means the query cannot match there.
  Span sites(Span g) const {
    Id x = g[2];
    if (x >= counts.size() - 1)
      return {};
    Span list = locations.view().subspan(counts[x], counts[x + 1] - counts[x]);
    auto range = std::ranges::equal_range(list, Key{g[1], g[0]}, {}, [&](Id p) {
      return Key{text[p - 1], text[p - 1] ? text[p - 2] : 0};
    });
    return Span(range);
  }

  // Visit every occurrence of g unless the question is settled sooner.
  template <class F> void locate(Span g, F use) const {
    size_t end = 2;
    auto few = sites(g);
    for (size_t i = 3; i < g.size(); ++i) {
      auto part = sites(g.subspan(i - 2));
      if (part.size() < few.size()) {
        few = part;
        end = i;
      }
    }
    for (size_t p : few) {
      if (p < end)
        continue;
      size_t a = p - end;
      if (a + g.size() <= text.size() &&
          std::equal(g.begin(), g.end(), text.begin() + a) && use(a))
        return;
    }
  }

  bool triple(Span g, size_t d) const {
    bool found = false;
    locate(g, [&](size_t p) {
      if (p + d + 3 > text.size() ||
          !std::equal(g.begin(), g.end(), text.begin() + p + d))
        return false;
      for (size_t j = 3; j < d; ++j)
        if (!text[p + j])
          return false;
      found = true;
      return true;
    });
    return found;
  }

  Answers check(Span words) const {
    require(words.size() >= 7 && words.size() <= 36 &&
                std::ranges::find(words, 0u) == words.end(),
            "Invalid interval");
    size_t d = words.size() - 6;
    auto g = words.first(6);
    require(std::ranges::equal(g, words.last(6)), "Different endpoint");
    Answers a;
    locate(g, [&](size_t p) {
      a.seen = true;
      for (size_t j = 1; j <= 31 && p + j + 6 <= text.size(); ++j) {
        if (!text[p + j + 5])
          break;
        if (!std::equal(g.begin(), g.end(), text.begin() + p + j))
          continue;
        if (j <= 30)
          a.any = true;
        if (j + 1 == d || j == d + 1)
          a.near = true;
        if (j == d) {
          a.exact = true;
          if (std::equal(words.begin(), words.end(), text.begin() + p))
            a.literal = true;
        }
      }
      return a.literal && a.near;
    });
    a.halves = a.exact || (triple(g.first(3), d) && triple(g.last(3), d));
    return a;
  }
};
} // namespace

int main(int argc, char **argv) {
  try {
    require(argc == 2, "Usage: support BASE");
    Search search(Path(argv[1]) / "links" / "index");
    std::string line;
    while (std::getline(std::cin, line)) {
      std::istringstream input(line);
      std::vector<Id> words;
      Id x;
      while (input >> x)
        words.push_back(x);
      require(input.eof(), "Bad ID");
      auto a = search.check(words);
      std::cout << a.seen << ' ' << a.any << ' ' << a.exact << ' ' << a.near
                << ' ' << a.halves << ' ' << a.literal << std::endl;
    }
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
