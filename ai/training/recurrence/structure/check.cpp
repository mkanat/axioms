// Replay passage searches on the sequential token stream. This checker never
// consults the position lists, row offsets or triple anchors of the main scan.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint32_t;
using Words = std::vector<Word>;
using Row = std::span<const Word>;

// Group adjacent words for speed. Equality is checked on every position in
// the actual query, including both members of this pair.
constexpr Word bins = 1 << 20;
Word bucket(Word a, Word b) {
  return ((a * 2654435769u) ^ (b * 2891336453u)) >> 12;
}

struct Query {
  size_t at;
  Words middle;
  std::vector<Words> tails;
  int next;
  bool seen = false;

  // Include the end marker in the row. At least one word of Y is required.
  // A zero-length list of tails requests the first literal middle only.
  void check(Row row, size_t start) const {
    size_t stop = start + middle.size();
    for (size_t w = 1; w <= start && stop + w < row.size(); ++w) {
      if (!std::equal(row.begin() + (start - w), row.begin() + start,
                      row.begin() + stop))
        continue;
      auto after = row.subspan(stop + w);
      for (auto &tail : tails)
        if (tail.size() <= after.size() &&
            std::equal(tail.begin(), tail.end(), after.begin()))
          throw std::runtime_error("A missing whole passage was recovered");
    }
  }
};

struct Scan {
  std::vector<Query> queries;
  std::vector<int> heads = std::vector<int>(bins, -1);
  size_t matches = 0;
  size_t rows = 0;

  explicit Scan(const std::string &path) {
    std::ifstream input(path);
    size_t n;
    while (input >> n) {
      Query q;
      q.middle.resize(n);
      input >> q.at;
      for (auto &w : q.middle)
        input >> w;
      size_t count = 0;
      input >> count;
      q.tails.resize(count);
      for (auto &tail : q.tails) {
        size_t len = 0;
        input >> len;
        tail.resize(len);
        for (auto &w : tail)
          input >> w;
      }
      if (!input || n < 2 || q.at >= n - 1 ||
          std::find(q.middle.begin(), q.middle.end(), 0) != q.middle.end())
        throw std::runtime_error("Invalid query");
      auto &head = heads[bucket(q.middle[q.at], q.middle[q.at + 1])];
      q.next = head;
      head = queries.size();
      queries.push_back(std::move(q));
    }
    if (!input.eof())
      throw std::runtime_error("Unreadable query list");
  }

  void check(Row row) {
    ++rows;
    for (size_t j = 0; j + 2 < row.size(); ++j) {
      auto i = heads[bucket(row[j], row[j + 1])];
      for (; i >= 0; i = queries[i].next) {
        auto &q = queries[i];
        if ((q.seen && q.tails.empty()) || j < q.at ||
            q.middle[q.at] != row[j] || q.middle[q.at + 1] != row[j + 1])
          continue;
        auto k = j - q.at;
        if (k + q.middle.size() < row.size() &&
            std::equal(q.middle.begin(), q.middle.end(), row.begin() + k)) {
          if (!q.seen) {
            ++matches;
            q.seen = true;
            std::cout << i << ' ' << rows - 1 << ' ' << k << '\n';
          }
          if (!q.tails.empty())
            q.check(row, k);
        }
      }
    }
  }

  size_t replay(const std::string &path) {
    std::ifstream input(path, std::ios::binary);
    Word pad[2];
    if (!input.read(reinterpret_cast<char *>(pad), sizeof(pad)) || pad[0] ||
        pad[1])
      throw std::runtime_error("Missing start markers");
    Words chunk(1 << 20), carry;
    size_t total = 0;
    while (input.read(reinterpret_cast<char *>(chunk.data()),
                      sizeof(Word) * chunk.size()) ||
           input.gcount()) {
      if (input.gcount() % sizeof(Word))
        throw std::runtime_error("Partial token");
      auto n = input.gcount() / sizeof(Word);
      total += n;
      size_t first = 0;
      for (size_t i = 0; i < n; ++i)
        if (!chunk[i]) {
          if (carry.empty())
            check(Row(chunk).subspan(first, i - first + 1));
          else {
            carry.insert(carry.end(), chunk.begin(), chunk.begin() + i + 1);
            check(carry);
            carry.clear();
          }
          first = i + 1;
        }
      carry.insert(carry.end(), chunk.begin() + first, chunk.begin() + n);
    }
    if (!input.eof() || !carry.empty())
      throw std::runtime_error("Incomplete training paragraph");
    return total - rows;
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected a list of claims and text");
  try {
    Scan scan(argv[1]);
    auto n = scan.replay(argv[2]);
    std::cout << scan.queries.size() << ' ' << scan.rows << ' ' << n << ' '
              << scan.matches << '\n';
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
