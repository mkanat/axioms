// Retain case and exact Unicode bytes. Articles supply only row boundaries.
#include "source.hpp"
#include <unordered_map>

struct StringHash {
  using is_transparent = void;
  size_t operator()(std::string_view s) const {
    return std::hash<std::string_view>()(s);
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected articles and output directories");
  fs::path source(argv[1]), folder(argv[2]);
  auto bounds = boundaries(source);
  std::ifstream text(source / "train.txt");
  auto words = create(folder / "words");
  auto codes = create(folder / "codes");
  auto counts = create(folder / "counts");
  std::unordered_map<std::string, Id, StringHash, std::equal_to<>> ids;
  std::vector<Frequency> freq(1);
  std::vector<Id> last(1);
  std::string line;
  std::vector<Id> paragraph;
  words << '\n';
  Total n = 0;
  for (Id page = 1; page < bounds.size(); page++) {
    for (Id row = bounds[page - 1]; row < bounds[page]; row++) {
      if (!std::getline(text, line))
        throw std::runtime_error("Short text file");
      paragraph.clear();
      for (size_t a = 0; a < line.size();) {
        auto b = line.find(' ', a);
        if (b == std::string::npos)
          b = line.size();
        if (a == b)
          throw std::runtime_error("Adjacent separators");
        std::string_view w(line.data() + a, b - a);
        auto it = ids.find(w);
        Id k;
        if (it == ids.end()) {
          k = freq.size();
          ids.emplace(w, k);
          words << w << '\n';
          freq.emplace_back();
          last.push_back(0);
        } else
          k = it->second;
        paragraph.push_back(k);
        freq[k].tokens++;
        if (last[k] != page) {
          last[k] = page;
          freq[k].pages++;
        }
        a = b + 1;
      }
      n += paragraph.size();
      paragraph.push_back(0);
      codes.write(reinterpret_cast<const char *>(paragraph.data()),
                  paragraph.size() * sizeof(Id));
    }
    if (page % 500000 == 0)
      std::cerr << page << " pages " << n << " tokens " << ids.size()
                << " spellings\n";
  }
  if (std::getline(text, line) || !text.eof())
    throw std::runtime_error("Unexpected text after final page");
  if (n + bounds.back() > UINT32_MAX)
    throw std::runtime_error("Positions exceed four bytes");
  for (auto f : freq)
    emit(counts, f);
  counts.close();
  words.close();
  codes.close();
  std::cout << bounds.size() - 1 << " pages " << bounds.back() << " rows " << n
            << " tokens " << ids.size() << " spellings\n";
}
