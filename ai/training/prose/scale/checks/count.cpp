// A sequential check of exact placements. This reads neither a posting list
// nor a derived continuation table. End belongs only to its own paragraph.
#include "../../position.hpp"
#include <iostream>
#include <sstream>
#include <vector>

namespace {
using namespace prose;

struct Support {
  Id sites = 0, pages = 0, first = 0;
};

struct Pattern {
  std::vector<Id> words;
  std::array<Support, 10> hits{};
  Id previous = missing, offset = 0, next = 0;

  void record(Id group, Id page, Id p) {
    auto &x = hits[group];
    if (!x.sites)
      x.first = p;
    ++x.sites;
    if (previous != page) {
      ++x.pages;
      previous = page;
    }
  }
};

struct Buckets {
  std::vector<Id> first;
  unsigned shift;
  explicit Buckets(size_t n) {
    // A linked list per occupied bucket handles all collisions. Lookup is
    // only a filter. Every accepted result compares the complete pattern.
    unsigned bits = std::clamp<unsigned>(std::bit_width(n) + 3, 10, 22);
    first.resize(1u << bits);
    shift = 32 - bits;
  }
  Id key(Id x, Id y, Id z = 0) const {
    return ((x * 2654435769u) ^ (y * 2246822519u) ^ (z * 3266489917u)) >> shift;
  }
};

class Census {
  std::vector<Pattern> table;
  Buckets singles, pairs, triples;

  static std::vector<Pattern> read(const Path &input) {
    std::ifstream f(input);
    std::string line;
    std::vector<Pattern> out(1);
    while (std::getline(f, line)) {
      Pattern p;
      std::istringstream in(line);
      Id x;
      while (in >> x) {
        if (!p.words.empty() && !p.words.back())
          throw std::runtime_error("Interior End");
        p.words.push_back(x);
      }
      require(in.eof() && !p.words.empty() && p.words.front(),
              "Malformed spelling request");
      out.push_back(std::move(p));
    }
    require(f.eof() && out.size() > 1 && out.size() < missing,
            "Bad query file");
    return out;
  }

  void attach(Id i, Id &slot) {
    table[i].next = slot;
    slot = i;
  }
  void check(Id i, Span row, Id anchor, Id base, Id page, Id group) {
    while (i) {
      auto &p = table[i];
      if (anchor >= p.offset) {
        size_t j = anchor - p.offset;
        if (j + p.words.size() <= row.size() &&
            std::equal(p.words.begin(), p.words.end(), row.begin() + j))
          p.record(group, page, base + j);
      }
      i = p.next;
    }
  }

public:
  explicit Census(const Path &input)
      : table(read(input)), singles(table.size()), pairs(table.size()),
        triples(table.size()) {
    // For each pattern of length >=3, index one of the triples with
    // the fewest collisions among the *requests*. Use no training counts.
    std::vector<Id> frequency(triples.first.size());
    for (auto &p : table) {
      auto &w = p.words;
      for (size_t j = 2; j < w.size(); ++j)
        ++frequency[triples.key(w[j - 2], w[j - 1], w[j])];
    }
    for (Id i = 1; i < table.size(); ++i) {
      auto &w = table[i].words;
      if (w.size() == 1)
        attach(i, singles.first[singles.key(w[0], 0)]);
      else if (w.size() == 2)
        attach(i, pairs.first[pairs.key(w[0], w[1])]);
      else {
        Id best = missing, slot = 0, offset = 0;
        for (size_t j = 2; j < w.size(); ++j) {
          auto k = triples.key(w[j - 2], w[j - 1], w[j]);
          if (frequency[k] < best) {
            best = frequency[k];
            slot = k;
            offset = j - 2;
          }
        }
        table[i].offset = offset;
        attach(i, triples.first[slot]);
      }
    }
  }
  void visit(Span row, Id base, Id page, Id group) {
    for (size_t p = 0; p < row.size(); ++p) {
      auto a = row[p];
      if (auto head = singles.first[singles.key(a, 0)])
        check(head, row, p, base, page, group);
      if (p + 1 >= row.size())
        continue;
      auto b = row[p + 1];
      if (auto head = pairs.first[pairs.key(a, b)])
        check(head, row, p, base, page, group);
      if (p + 2 < row.size()) {
        auto c = row[p + 2];
        if (auto head = triples.first[triples.key(a, b, c)])
          check(head, row, p, base, page, group);
      }
    }
  }
  void save(const Path &path) const {
    std::ofstream f(path);
    f.exceptions(std::ios::badbit | std::ios::failbit);
    for (size_t i = 1; i < table.size(); ++i) {
      f << i - 1;
      for (auto &x : table[i].hits)
        f << '\t' << x.sites << '\t' << x.pages << '\t' << x.first;
      f << '\n';
    }
    f.close();
  }
};

void run(const Path &base, const Path &patterns, const Path &dest) {
  Census counter(patterns);
  File<uint8_t> groups(base / "prose/scale/groups");
  File<Id> pages(base / "prose/train/pages"),
      starts(base / "links/index/starts");
  require(starts.size() == pages.size() + 1 && starts[0] == 2, "Missing rows");
  std::ifstream f(base / "links/index/text", std::ios::binary);
  f.exceptions(std::ios::badbit | std::ios::failbit);
  uint64_t zero = 1;
  f.read(reinterpret_cast<char *>(&zero), sizeof(zero));
  require(!zero, "Bad initial boundary");
  std::vector<Id> row;
  for (size_t r = 0; r < pages.size(); ++r) {
    Id page = pages[r];
    Id group = groups[page];
    if (group >= 10 || (r && pages[r - 1] > page))
      throw std::runtime_error("Invalid assignment");
    Id start = starts[r], stop = starts[r + 1];
    if (stop <= start + 1)
      throw std::runtime_error("Empty row");
    row.resize(stop - start);
    f.read(reinterpret_cast<char *>(row.data()), row.size() * sizeof(Id));
    if (row.back() != 0 ||
        std::find(row.begin(), row.end() - 1, 0u) != row.end() - 1)
      throw std::runtime_error("Bad boundary");
    counter.visit(row, start, page, group);
  }
  require(uint64_t(f.tellg()) ==
              std::filesystem::file_size(base / "links/index/text"),
          "Truncated training source");
  counter.save(dest);
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected training root, placement requests, counts path");
  run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
