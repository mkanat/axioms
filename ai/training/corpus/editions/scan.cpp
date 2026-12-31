// Stream an earlier corpus looking for exact intervals in the held-out texts.
// Hashes skip impossible windows. Every emitted interval is checked by ID.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using Id = uint32_t;
using Count = uint64_t;
using Words = std::vector<Id>;
constexpr Id minimum = 8;
constexpr Count base = 1000003;

struct Result {
  Id offset = 0, width = 0, row = 0, position = 0;
};

struct Query {
  Words words;
  Result best;
};

struct Window {
  Id index, start, size;
};

struct Filter {
  std::vector<Count> bits;
  explicit Filter(Id k) {
    // Keep one independent set for each possible length. The eight-word
    // windows account for almost all of the targets.
    bits.resize(1u << (k == minimum ? 20 : 14));
  }
  Count slot(Count key) const { return (key >> 6) & (bits.size() - 1); }
  Count bit(Count key) const { return Count{1} << (key & 63u); }
  void add(Count key) { bits[slot(key)] |= bit(key); }
  bool allows(Count key) const { return bits[slot(key)] & bit(key); }
};

struct Search {
  std::vector<Query> targets;
  std::unordered_multimap<Count, Window> entries;
  std::vector<Filter> filters;

  explicit Search(std::ifstream &questions) {
    for (Id k = 0; k <= minimum; ++k)
      filters.emplace_back(k);
    Id n;
    while (questions >> n) {
      Id idx = targets.size();
      auto &q = targets.emplace_back();
      q.words.resize(n);
      for (Id &w : q.words) {
        if (!(questions >> w) || w < 2)
          throw std::runtime_error("Bad target");
      }
      if (!n)
        continue;
      const Id length = std::min(n, minimum);
      for (Id j = 0; j + length <= n; ++j) {
        Count key = 0;
        for (Id k = 0; k < length; ++k)
          key = key * base + q.words[j + k];
        filters[length].add(key);
        entries.emplace(key, Window{idx, j, length});
      }
    }
    if (!questions.eof() || targets.empty())
      throw std::runtime_error("Missing or invalid questions");
  }

  void check(Count key, Id w, Id row, const Words &sentence, Id i) {
    auto [first, end] = entries.equal_range(key);
    for (; first != end; ++first) {
      auto [index, j, length] = first->second;
      auto &[x, best] = targets[index];
      if (w != length || best.width == x.size() ||
          (j && i && x[j - 1] == sentence[i - 1]))
        continue;
      Id k = 0;
      while (i + k < sentence.size() && j + k < x.size() &&
             x[j + k] == sentence[i + k])
        ++k;
      if (k >= w && (k > best.width || (k == best.width && row == best.row &&
                                        i == best.position && j < best.offset)))
        best = {j, k, row, i};
    }
  }

  void line(Id row, const Words &sentence) {
    for (Id i = 0; i < sentence.size(); ++i) {
      Count key = 0;
      const Id n = std::min<Id>(minimum, sentence.size() - i);
      for (Id w = 1; w <= n; ++w) {
        const Id word = sentence[i + w - 1];
        // An alphabetic word absent from all targets stops the interval.
        if (word == 1)
          break;
        key = key * base + word;
        if (filters[w].allows(key))
          check(key, w, row, sentence, i);
      }
    }
  }

  void report() const {
    for (const auto &q : targets)
      std::cout << q.best.offset << " " << q.best.width << " " << q.best.row
                << " " << q.best.position << "\n";
    if (!std::cout)
      throw std::runtime_error("Could not write results");
  }
};

Words mapping(std::ifstream &map) {
  const auto size = map.tellg();
  if (size < std::streamoff(sizeof(Id)) || size % sizeof(Id))
    throw std::runtime_error("Wrong alphabet size");
  Words result(size / sizeof(Id));
  map.seekg(0);
  if (!map.read(reinterpret_cast<char *>(result.data()), size) || result[0])
    throw std::runtime_error("Bad alphabet");
  return result;
}

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected text, alphabet and target paths");
  std::ifstream input(argv[1], std::ios::binary);
  std::ifstream map(argv[2], std::ios::binary | std::ios::ate);
  std::ifstream questions(argv[3]);
  if (!input || !map || !questions)
    throw std::runtime_error("Missing input file");

  const Words alphabet = mapping(map);
  Search scan(questions);
  // completion.index pads the corpus with two sentinels before its first row.
  std::array<Id, 2> padding;
  if (!input.read(reinterpret_cast<char *>(padding.data()), sizeof(padding)) ||
      padding[0] || padding[1])
    throw std::runtime_error("Expected two boundary symbols");
  std::vector<Id> buffer(1 << 18);
  Id row = 0;
  Count read = 0;
  Words words;
  bool closed = false;
  while (input) {
    input.read(reinterpret_cast<char *>(buffer.data()),
               buffer.size() * sizeof(Id));
    if (input.gcount() % sizeof(Id))
      throw std::runtime_error("Truncated word");
    const auto n = input.gcount() / sizeof(Id);
    for (size_t i = 0; i < n; ++i) {
      Id w = buffer[i];
      if (w >= alphabet.size())
        throw std::runtime_error("Incorrect word alphabet");
      closed = w == 0;
      if (closed) {
        scan.line(row++, words);
        words.clear();
      } else {
        ++read;
        if (alphabet[w])
          words.push_back(alphabet[w]);
      }
    }
  }
  if (!input.eof() || !closed)
    throw std::runtime_error("Incomplete paragraph");
  std::cerr << row << " rows " << read << " tokens\n";
  scan.report();
}
