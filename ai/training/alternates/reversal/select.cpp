// Recover just the rows with an opening in articles whose page IDs were
// absent from the earlier snapshot. The folded index only locates the mark.
#include "../source.hpp"

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected articles, links, destination and mark");
  fs::path articles(argv[1]), links(argv[2]), index = links / "index";
  std::string mark(argv[4]);
  std::ifstream words(index / "words");
  std::string word;
  Id number = 0;
  while (std::getline(words, word) && word != mark)
    number++;
  if (word != mark || !number)
    throw std::runtime_error("Opening absent from index");
  auto counts = load<Id>(index / "counts");
  Text positions(counts.at(number + 1) - counts.at(number));
  std::ifstream postings(index / "positions", std::ios::binary);
  postings.seekg(sizeof(Id) * counts[number]);
  if (!postings.read(reinterpret_cast<char *>(positions.data()),
                     sizeof(Id) * positions.size()))
    throw std::runtime_error("Missing opening positions");
  std::sort(positions.begin(), positions.end());

  auto starts = load<Id>(index / "starts");
  std::vector<bool> prior;
  for (auto split : {"train", "dev", "test"})
    for (auto p : load<Id>(articles / "locations" / split / "ids")) {
      if (p >= prior.size())
        prior.resize(p + 1);
      prior[p] = true;
    }
  std::ifstream ids(links / "train.ids");
  Id n = 0, rows = 0, tokens = 0, first = 0, previous = UINT32_MAX, pages = 0;
  Id selected = 0;
  auto out = create(argv[3]);
  for (Id row = 0; row + 1 < starts.size(); row++) {
    Id p;
    if (!(ids >> p) || starts[row + 1] <= starts[row])
      throw std::runtime_error("Missing row");
    bool keep = p >= prior.size() || !prior[p];
    if (keep) {
      pages += p != previous;
      rows++;
      tokens += starts[row + 1] - starts[row] - 1;
    }
    previous = p;
    first = n;
    while (n < positions.size() && positions[n] < starts[row + 1]) {
      if (positions[n] < starts[row] || positions[n] + 1 == starts[row + 1])
        throw std::runtime_error("Opening outside row");
      n++;
    }
    if (keep && n > first) {
      out << row << ' ' << p << ' ' << n - first << '\n';
      selected += n - first;
    }
  }
  Id extra;
  if ((ids >> extra) || n != positions.size())
    throw std::runtime_error("Mismatched rows and occurrences");
  std::cout << pages << " additional pages " << rows << " paragraphs " << tokens
            << " tokens " << selected << " openings\n";
}
