// An independent direct scan. No ordered occurrence lists or vocabulary hashes.
#include "../../prose/position.hpp"
#include <iostream>
#include <sstream>
#include <unordered_map>
#include <vector>

using namespace prose;
namespace {
struct Query {
  Id expected, offset = 0, next = missing, found = 0;
  std::vector<Id> words{};
  bool letters() const { return expected == missing; }
};

using Mask = std::span<const unsigned char>;

// Skip nonalphabetic Masses while retaining every zero separator.
Id projected(const Query &q, Span text, Mask alphabet, size_t p) {
  auto start = p;
  for (auto i = q.offset; i > 0; --i) {
    if (!start)
      return 0;
    --start;
    while (start && text[start] && !alphabet[text[start]])
      --start;
    if (text[start] != q.words[i - 1])
      return 0;
  }
  for (auto i = q.offset + 1; i < q.words.size(); ++i) {
    ++p;
    while (p < text.size() && text[p] && !alphabet[text[p]])
      ++p;
    if (p == text.size() || text[p] != q.words[i])
      return 0;
  }
  return start;
}

class Queries {
  std::vector<Query> rows;
  std::unordered_map<std::string, Id> keys;

public:
  explicit Queries(const Path &path) {
    std::ifstream stream(path);
    std::string line, token;
    while (std::getline(stream, line)) {
      std::istringstream input(line);
      Id pos;
      require(bool(input >> pos), "Missing expectation");
      Query q{pos};
      while (input >> token) {
        auto [it, _] = keys.try_emplace(token, keys.size());
        q.words.push_back(it->second);
      }
      require(!q.words.empty(), "Empty phrase");
      rows.push_back(std::move(q));
    }
    require(stream.eof() && !rows.empty(), "No queries");
  }

  void convert(const Path &path, size_t size) {
    std::vector<Id> lookup(keys.size());
    std::ifstream words(path);
    std::string token;
    Id id = 0;
    while (std::getline(words, token)) {
      if (auto it = keys.find(token); it != keys.end()) {
        require(id && !lookup[it->second], "Ambiguous spelling");
        lookup[it->second] = id;
      }
      ++id;
    }
    require(words.eof() && id == size, "Wrong vocabulary length");
    keys.clear();
    for (auto &q : rows)
      for (auto &t : q.words)
        t = lookup[t];
  }

  void check(const Path &folder, Mask alphabet = {}) {
    File<Id> counts(folder / "counts");
    auto n = counts.size() - 1;
    convert(folder / "words", n);
    std::vector<Id> head(n, missing), yes;
    require(alphabet.empty() || alphabet.size() == n, "Wrong alphabet length");
    uint64_t absent = 0, cost = 0, filtered = 0;
    auto freq = [&](Id id) { return counts[id + 1] - counts[id]; };
    for (Id i = 0; i < rows.size(); ++i) {
      auto &q = rows[i];
      if (q.letters()) {
        ++filtered;
        require(!alphabet.empty() &&
                    std::ranges::all_of(
                        q.words, [&](Id t) { return !t || alphabet[t]; }),
                "Invalid alphabetic phrase");
      }
      if (std::ranges::find(q.words, 0) != q.words.end()) {
        require(!q.expected || q.letters(), "Unknown word in positive match");
        absent += !q.letters();
      } else if (q.expected && !q.letters()) {
        yes.push_back(i);
      } else {
        // Count only determines search order. Every site is examined.
        auto it = std::ranges::min_element(q.words, {}, freq);
        q.offset = it - q.words.begin();
        q.next = head[*it];
        head[*it] = i;
        if (!q.letters())
          cost += freq(*it);
      }
    }
    std::ranges::sort(yes, {}, [&](Id i) { return rows[i].expected; });
    std::cout << folder << " verifying " << yes.size()
              << " positive positions, " << absent << " missing spellings, "
              << rows.size() - yes.size() - absent - filtered
              << " negative sequences, " << cost << " candidate sites and "
              << filtered << " alphabetic queries" << std::endl;
    File<Id> file(folder / "text");
    auto text = file.view();
    require(!madvise(const_cast<Id *>(text.data()), text.size_bytes(),
                     MADV_SEQUENTIAL),
            "Could not mark sequential reads");
    auto match = [&](const Query &q, size_t start) {
      return start + q.words.size() <= text.size() &&
             std::equal(q.words.begin(), q.words.end(), text.begin() + start);
    };
    size_t cursor = 0;
    uint64_t seen = 0;
    for (size_t p = 0; p < text.size(); ++p) {
      while (cursor < yes.size() && p == rows[yes[cursor]].expected) {
        auto i = yes[cursor++];
        require(match(rows[i], p), "Wrong positive query " + std::to_string(i));
      }
      if (text[p] >= n)
        throw std::runtime_error("Invalid text ID");
      for (Id *node = &head[text[p]]; *node != missing;) {
        Id i = *node;
        auto &q = rows[i];
        if (q.letters()) {
          q.found = projected(q, text, alphabet, p);
          if (q.found) {
            *node = q.next;
            continue;
          }
        } else {
          ++seen;
          if (p >= q.offset && match(q, p - q.offset))
            throw std::runtime_error("Wrong negative query " +
                                     std::to_string(i));
        }
        node = &q.next;
      }
    }
    require(cursor == yes.size() && seen == cost, "Incomplete pass");
    std::cout << "Checked " << text.size() << " slots including separators"
              << std::endl;
  }

  void save(const Path &dest) const {
    std::ofstream out(dest);
    for (const auto &q : rows)
      if (q.letters())
        out << q.found << '\n';
    out.close();
    require(bool(out), "Could not save alphabetic matches");
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3 || argc == 5,
          "Specify index and claims, optionally mask and positions");
  Queries q(argv[2]);
  if (argc == 5) {
    q.check(argv[1], File<unsigned char>(argv[3]).view());
    q.save(argv[4]);
  } else {
    q.check(argv[1]);
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
