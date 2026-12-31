// Count exact unrestricted completions and these same witnesses restricted
// to the previously collected possible occupants of the visible word's slot.
#include "prefix.hpp"
#include <tuple>

struct Cell {
  Id channel, x, y, position;
  auto operator<=>(const Cell &) const = default;
};

struct Mode {
  Id y = 0, n = 0, first = 0, tied = 0, total = 0;
  void see(Id word, Id count, Id earliest) {
    total += count;
    bool wins = count > n || (count == n && earliest < first);
    if (count > n)
      tied = 1;
    else if (count == n)
      ++tied;
    if (wins) {
      y = word;
      n = count;
      first = earliest;
    }
  }
  void show(std::ostream &out) const {
    out << ' ' << y << ' ' << n << ' ' << first << ' ' << tied << ' ' << total;
  }
};

Words parents(const Openings &templates) {
  Words parent;
  for (const auto &list : templates.groups)
    for (const auto &family : list) {
      for (const auto &r : family.signs) {
        if (r.id >= parent.size())
          parent.resize(r.id + 1);
        for (const auto &s : family.signs)
          if (s.earlier < r.earlier && s.left == r.left) {
            if (parent[r.id])
              throw std::runtime_error("Multiple parents");
            parent[r.id] = s.id;
          }
      }
    }
  return parent;
}

void report(const Candidates &c, std::vector<Cell> &values, std::ostream &out,
            std::ostream &details) {
  std::ranges::sort(values);
  size_t i = 0;
  while (i < values.size()) {
    const Id p = values[i].channel, x = values[i].x;
    out << p << ' ' << x;
    Mode raw, eligible;
    while (i < values.size() && values[i].channel == p && values[i].x == x) {
      const Id y = values[i].y, first = values[i].position;
      size_t j = i + 1;
      while (j < values.size() && values[j].channel == p && values[j].x == x &&
             values[j].y == y)
        ++j;
      raw.see(y, j - i, first);
      if (x && c.admit(x, y)) {
        eligible.see(y, j - i, first);
        details << p << ' ' << x << ' ' << y << ' ' << j - i << ' ' << first
                << '\n';
      }
      i = j;
    }
    raw.show(out);
    eligible.show(out);
    out << '\n';
  }
}

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected work directory");
  const std::string root = argv[1];
  Candidates candidates(root);
  auto family = parents(Openings(root));
  std::vector<Cell> values;
  std::ofstream out(root + "/modes"), details(root + "/offered");
  for (bool pool : {false, true}) {
    values.clear();
    std::ifstream input(root + "/pg.events", std::ios::binary | std::ios::ate);
    auto size = input.tellg();
    if (size <= 0 || size % sizeof(Event))
      throw std::runtime_error("Empty events");
    values.reserve(size / sizeof(Event) + size / sizeof(Event) / 8);
    input.seekg(0);
    Event e;
    while (input.read(reinterpret_cast<char *>(&e), sizeof e)) {
      Id x = pool ? 0 : e.x;
      values.push_back({2 * e.gap, x, e.answer, e.start});
      // Only the longest trigger at a position was stored. Restore its
      // shorter parent for direct evidence at every compatible shorter prefix.
      for (Id p = e.marker; p; p = family.at(p))
        values.push_back({2 * p + 1, x, e.answer, e.start});
    }
    if (!input.eof() || input.gcount())
      throw std::runtime_error("Truncated event");
    report(candidates, values, out, details);
    std::cout << (pool ? "Any X" : "Exact X") << ' ' << values.size()
              << " occurrences\n";
  }
  out.close();
  details.close();
  if (!out || !details)
    throw std::runtime_error("Incomplete output");
}
