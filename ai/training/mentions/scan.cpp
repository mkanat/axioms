// Positions of sampled Collections in every training paragraph.
#include "matrix.hpp"

struct Count {
  const Paths &path;
  std::vector<Cell> stats;
  Text markers;
  std::vector<Id> openings;
  explicit Count(const Paths &p, const std::string &root)
      : path(p), stats(p.ids + 1), markers(read<Id>(root + "/markers")) {}
  void opening(Row row) {
    // Reuse the right-edge rule discovered on prior rows, including a skip
    // of the most frequent first Mass. Discard openings longer than Width.
    size_t start = 1 + (row.size() > 3 && row[1] == markers.at(0));
    for (size_t j = start + 1; j < row.size() - 1 && j - start <= Width; j++) {
      if (std::find(markers.begin() + 1, markers.end(), row[j]) ==
          markers.end())
        continue;
      Row name = row.subspan(start, j - start);
      openings.insert(openings.end(), name.begin(), name.end());
      openings.push_back(0);
      for (Id a = 0; a < name.size(); a++) {
        Id id = 0;
        for (Id b = a; b < name.size(); b++) {
          id = path.get(id, name[b]);
          if (!id)
            break;
          auto &c = stats[id];
          if (!a)
            c.begin++;
          if (b + 1 == name.size()) {
            c.end++;
            if (!a)
              c.lead++;
          }
        }
      }
      return;
    }
  }
  void process(Row row, Location loc) {
    if (loc.lead)
      opening(row);
    Chain active{};
    for (size_t i = 1; i + 1 < row.size(); i++) {
      Id word = row[i];
      Id next = path.get(0, word);
      for (Id d = 0; d < Depth; d++) {
        Id last = active[d];
        active[d] = next;
        if (!next)
          break;
        stats[next].add(loc.page, row[i - 1 - d], row[i + 1]);
        next = last ? path.get(last, word) : 0;
      }
    }
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error(
        "Expected root, split directory and training indices");
  std::string out = argv[2];
  Text text = read<Id>(out + "/text");
  Paths path(*std::max_element(text.begin(), text.end()), text.size() * Depth);
  Table ids = path.index(text);
  std::cerr << text.size() << " positions, " << path.ids
            << " distinct Collections\n";
  Count c(path, argv[1]);
  training(argc, argv, [&](Row r, Location pos) { c.process(r, pos); });
  write(out + "/cells", c.stats);
  write(out + "/table", ids);
  write(out + "/openings", c.openings);
  std::cerr << c.openings.size()
            << " positions in discovered openings including End\n";
}
