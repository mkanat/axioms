// Compare frozen first words under a stronger literal fallback. Read only
// issued replies, author positions, and labels constructed after writing.
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Id = uint32_t;
using Count = int64_t;
using Path = std::filesystem::path;
constexpr Id none = UINT32_MAX;
static_assert(std::endian::native == std::endian::little);
void check(bool condition) {
  if (!condition)
    throw std::runtime_error("Missing or inconsistent replies");
}

template <class T> std::vector<T> read(const Path &path) {
  size_t n = std::filesystem::file_size(path);
  check(n % sizeof(T) == 0);
  std::vector<T> result(n / sizeof(T));
  std::ifstream file(path, std::ios::binary);
  check(bool(file.read(reinterpret_cast<char *>(result.data()), n)));
  return result;
}

// The missing record is different from a real record containing End or silence.
class Cursor {
  std::ifstream file;
  std::array<Id, 7> row{};
  void advance() {
    if (file.read(reinterpret_cast<char *>(&row), sizeof(row))) {
      check(row[0] != none);
      for (size_t i = 2; i < row.size(); ++i)
        if (!row[i - 1] || row[1] == none)
          check(row[i] == row[i - 1]);
    } else {
      check(file.eof() && file.gcount() == 0);
      row[0] = none;
    }
  }

public:
  explicit Cursor(Path path) : file(path, std::ios::binary) {
    check(bool(file));
    advance();
  }
  bool present(Id n) const { return row[0] == n; }
  Id next(Id n, Id otherwise) {
    check(row[0] >= n);
    if (row[0] != n)
      return otherwise;
    Id y = row[1];
    advance();
    return y;
  }
};

enum Method {
  Literal,
  Rare,
  Gap,
  Joint,
  Priority,
  Cells,
  Nearest,
  PriorCells,
  PriorNearest,
  Size
};
constexpr std::array labels{"literal", "rare_next", "gap_next",
                            "next",    "primary",   "cells",
                            "nearest", "old_cells", "old_nearest"};
struct Trial {
  Method left, right;
};
constexpr Trial trials[]{
    {Cells, Literal},   {Cells, Rare},       {Cells, Gap},
    {Cells, Joint},     {Cells, Priority},   {Cells, PriorCells},
    {Nearest, Literal}, {Nearest, Rare},     {Nearest, Gap},
    {Nearest, Joint},   {Nearest, Priority}, {Nearest, PriorNearest},
    {Cells, Nearest}};
using Answers = std::array<Id, Size>;

struct Pair {
  Count differences = 0, gain = 0, loss = 0, up = 0, down = 0, margin = 0;
  void add(bool first, Id left, Id right, Id author) {
    if (first)
      margin = 0;
    if (left == right)
      return;
    ++differences;
    if (left != author && right != author)
      return;
    gain += left == author;
    loss += right == author;
    Count before = margin;
    margin += (left == author) - (right == author);
    up += (margin > 0) - (before > 0);
    down += (margin < 0) - (before < 0);
  }
};

struct Scope {
  Id previous = none;
  Count n = 0, pages = 0, primary = 0;
  std::array<Count, Size> hits{}, kept{}, same{};
  std::array<Pair, std::size(trials)> pairs{};
  bool add(Id page, Id y, const Answers &answer, Id mask) {
    bool first = previous != page;
    previous = page;
    ++n;
    pages += first;
    primary += mask != 0;
    for (size_t i = 0; i < Size; ++i)
      hits[i] += answer[i] == y;
    for (Method m : {Cells, Nearest}) {
      if (mask & (m == Cells ? 32 : 64)) {
        ++kept[m];
        same[m] += answer[m] == answer[Literal];
      }
    }
    for (size_t i = 0; i < pairs.size(); ++i) {
      auto [a, b] = trials[i];
      pairs[i].add(first, answer[a], answer[b], y);
    }
    return first;
  }

  void show(std::string name) const {
    for (size_t i = 0; i < pairs.size(); ++i) {
      auto [a, b] = trials[i];
      auto &p = pairs[i];
      check(p.gain - p.loss == hits[a] - hits[b]);
      if (b == Literal)
        check(p.differences == kept[a] - same[a]);
      std::cout << name << ' ' << labels[a] << ' ' << labels[b] << ' ' << n
                << ' ' << pages << ' ' << primary << ' ' << kept[a] << ' '
                << same[a] << ' ' << hits[a] << ' ' << hits[b] << ' '
                << p.differences << ' ' << p.gain << ' ' << p.loss << ' '
                << p.up << ' ' << p.down << '\n';
    }
  }
};

struct Group {
  Id n, page, author, one, chosen, mask;
};
static_assert(sizeof(Group) == 24);
constexpr std::array broad{"all", "clear", "alpha", "clear_alpha"};
constexpr std::array changed{"changes",
                             "sample",
                             "outside",
                             "clear_changes",
                             "absent",
                             "clear_absent",
                             "outside_clear_absent",
                             "lexical"};

void run(const Path &prose, const Path &work, const std::string &name) {
  Path joint = prose / "joint", base = prose / name;
  auto text = read<Id>(base / "text");
  auto starts = read<Id>(base / "starts");
  auto pages = read<Id>(base / "pages");
  auto letters = read<uint8_t>(base / "letters");
  auto exposure = read<Id>(prose / "overlap" / (name + ".rows"));
  auto one = read<Id>(work / "original");
  auto groups = read<Group>(work / "strong_groups");
  check(starts.size() == pages.size() + 1 && starts.front() == 2 &&
        starts.back() == text.size() && pages.size() * 2 == exposure.size() &&
        text.size() == one.size() + pages.size() + 2);
  Cursor literal(prose / "literal" / (name + ".strong_next")),
      rare(joint / (name + ".rare_next")), gap(joint / (name + ".gap_next")),
      combined(joint / (name + ".next")), primary(joint / (name + ".primary")),
      cells(work / "with_cells"), nearest(work / "with_nearest");
  std::array<Scope, broad.size()> full{};
  std::array<Scope, changed.size()> subsets{}, firsts{};
  size_t position = 0;
  for (size_t row = 0; row < pages.size(); ++row) {
    Id page = pages[row];
    check(page != none && (!row || page >= pages[row - 1]));
    bool clear = !exposure[2 * row] && !exposure[2 * row + 1];
    check(starts[row] + 1 < starts[row + 1] && !text[starts[row + 1] - 1]);
    for (Id p = starts[row]; p + 1 < starts[row + 1]; ++p) {
      Id n = p - row - 2, y = text[p + 1], old = one[n],
         b = literal.next(n, old);
      bool alpha = letters.at(y);
      Id mask = 0;
      Answers a{b,
                rare.next(n, b),
                gap.next(n, b),
                combined.next(n, b),
                b,
                b,
                b,
                old,
                old};
      if (primary.present(n)) {
        const auto &g = groups.at(position++);
        mask = g.mask;
        a[Priority] = primary.next(n, b);
        check(g.n == n && g.page == page && g.author == y && g.one == old &&
              g.chosen == a[Priority] && g.chosen != old && (mask & 128) &&
              bool(mask & 1) == clear && bool(mask & 32) == cells.present(n) &&
              bool(mask & 64) == nearest.present(n));
        if (mask & 32) {
          a[Cells] = a[PriorCells] = cells.next(n, b);
          check(a[Cells] == g.chosen);
        }
        if (mask & 64) {
          a[Nearest] = a[PriorNearest] = nearest.next(n, b);
          check(a[Nearest] == g.chosen);
        }
        bool absent = mask & 2, outside = mask & 4, sampled = mask & 8,
             lexical = mask & 16;
        check(!(outside && sampled) &&
              (!lexical || (outside && clear && absent && alpha)));
        std::array<bool, changed.size()> use{true,
                                             sampled,
                                             outside,
                                             clear,
                                             absent,
                                             clear && absent,
                                             outside && clear && absent,
                                             lexical};
        for (size_t j = 0; j < use.size(); ++j)
          if (use[j] && subsets[j].add(page, y, a, mask))
            firsts[j].add(page, y, a, mask);
      }
      full[0].add(page, y, a, mask);
      if (clear)
        full[1].add(page, y, a, mask);
      if (alpha) {
        full[2].add(page, y, a, mask);
        if (clear)
          full[3].add(page, y, a, mask);
      }
    }
  }
  check(position == groups.size());
  for (auto c : {&literal, &rare, &gap, &combined, &primary, &cells, &nearest})
    check(c->present(none));
  std::cout << "scope method control n pages primary kept same "
               "confirmed rival "
               "different gain loss up down\n";
  for (size_t j = 0; j < full.size(); ++j)
    full[j].show(broad[j]);
  for (size_t j = 0; j < subsets.size(); ++j) {
    subsets[j].show(changed[j]);
    firsts[j].show(std::string("first_") + changed[j]);
  }
}
} // namespace

int main(int argc, char **argv) try {
  check(argc == 4);
  run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
