// Does the inferred right edge matter over and above first position? Rotate
// inferred widths one place but leave each article's opening position intact.
#include "matrix.hpp"

struct Check {
  Id inside = 0;
  Id raw = 0, rotated = 0, prefix = 0;
};

struct Comparison {
  const Paths &path;
  std::vector<Check> cells;
  Text markers, openings;
  Id current = 0, previous = 0, accepted = 0, short_row = 0;

  Comparison(const Paths &p, const std::string &root, const std::string &out)
      : path(p), cells(p.ids + 1), markers(read<Id>(root + "/markers")),
        openings(read<Id>(out + "/openings")) {
    auto n = openings.size();
    if (!n || openings.back())
      throw std::runtime_error("Missing opening boundaries");
    while (previous + 1 < n && openings.at(n - 2 - previous))
      previous++;
  }

  void visit(Row r) {
    size_t a = 1 + (r.size() > 3 && r[1] == markers.at(0));
    size_t n = std::min<size_t>(r.size() - 1 - a, Width);
    Id p = 0;
    for (Id i = 0; i < n; i++) {
      p = path.get(p, r[a + i]);
      if (!p)
        break;
      cells[p].raw++;
    }
    for (Id i = 1; i <= Width && a + i < r.size() - 1; i++) {
      if (std::find(markers.begin() + 1, markers.end(), r[a + i]) ==
          markers.end())
        continue;
      if (!std::equal(r.begin() + a, r.begin() + a + i,
                      openings.begin() + current) ||
          openings.at(current + i))
        throw std::runtime_error("Inconsistent marker positions");
      current += i + 1;
      accepted++;
      if (previous > n)
        short_row++;
      else {
        p = 0;
        for (Id j = 0; j < previous; j++) {
          p = path.get(p, r[a + j]);
          if (!p)
            break;
          cells[p].prefix++;
          if (j + 1 == previous)
            cells[p].rotated++;
        }
      }
      previous = i;
      for (Id j = 1; j + 1 < i; j++) {
        p = 0;
        for (Id k = j; k + 1 < i; k++) {
          p = path.get(p, r[a + k]);
          if (!p)
            break;
          cells[p].inside++;
        }
      }
      break;
    }
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error("Expected root, split and indices");
  std::string out = argv[2];
  Text text = read<Id>(out + "/text");
  Paths path(*std::max_element(text.begin(), text.end()), text.size() * Depth);
  if (path.index(text) != read<Chain>(out + "/table"))
    throw std::runtime_error("Mismatched positions");
  Comparison c(path, argv[1], out);
  training(argc, argv, [&](Row r, Location pos) {
    if (pos.lead)
      c.visit(r);
  });
  if (c.current != c.openings.size())
    throw std::runtime_error("Missed some openings");
  std::cerr << c.accepted << " openings, " << c.short_row
            << " insufficient rows under rotation\n";
  write(out + "/controls", c.cells);
}
