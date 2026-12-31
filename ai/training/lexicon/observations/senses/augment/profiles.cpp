// Locate the split between distinct donor and recipient books in the frozen
// rows.
#include "../rows.hpp"

int main(int argc, char **argv) {
  require(argc == 4, "expected PG index, observation table and destination");
  Path train = argv[2], work = argv[3];
  auto uses = load<Id>(train / "exposure.bin");
  auto start = load<Count>(train / "records.bin");
  std::ifstream names(train / "books.tsv");
  std::string title;
  Count nr, nt, earlier = 0;
  bool keep;
  std::vector<std::pair<Count, bool>> books;
  while (names >> title >> nr >> nt >> keep)
    books.emplace_back(nr + nt, keep);
  auto accepted = std::count_if(books.begin(), books.end(),
                                [](auto &p) { return p.second; });
  require(accepted > 1 && accepted % 2 == 0, "odd book count");
  std::vector<Id> first(uses.size());
  Stream original(argv[1]);
  Id w;
  require(original.next(w) && !w && original.next(w) && !w,
          "wrong starting symbols");
  int n = 0;
  for (auto [width, ok] : books) {
    for (Count j = 0; j < width; ++j) {
      require(original.next(w), "missing book text");
      if (ok && w) {
        ++first.at(w);
        ++earlier;
      }
    }
    if (ok && ++n == accepted / 2)
      break;
  }
  std::cout << "first books " << n << " positions " << earlier << std::endl;
  std::ifstream input(work / "origins.txt");
  std::ifstream columns(train / "positions.bin", std::ios::binary);
  std::ofstream out(work / "neighbors.bin", std::ios::binary);
  std::ofstream info(work / "profiles.tsv");
  std::vector<Row> rows;
  std::vector<std::array<Id, 2>> pairs;
  Count total = 0, before = 0, count = 0;
  while (input >> w) {
    Id size = 0, cut = 0;
    if (w < uses.size()) {
      size = start[w + 1] - start[w];
      while (cut < size && midpoint(uses[w], size, cut) < first[w])
        ++cut;
      rows.resize(size);
      if (size) {
        columns.seekg(start[w] * sizeof(Row));
        require(bool(columns.read(reinterpret_cast<char *>(rows.data()),
                                  size * sizeof(Row))),
                "missing observations");
        pairs.clear();
        for (auto &row : rows)
          pairs.push_back({row[radius - 1], row[radius]});
        out.write(reinterpret_cast<const char *>(pairs.data()),
                  size * 2 * sizeof(Id));
      }
    }
    info << w << '\t' << size << '\t' << cut << '\n';
    ++count;
    before += cut;
    total += size;
  }
  info.close();
  out.close();
  require(input.eof() && info && out && total, "missing profile");
  std::cout << "centers " << count << " observations " << total << " first "
            << before << '\n';
}
