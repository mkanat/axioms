// Check literal exposure in one sequential pass through a training shard.
// A rare query word limits comparisons. Verify every position before reporting.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

using Id = uint32_t;
struct Query {
  Id number, width, anchor, next;
  std::array<Id, 6> words;
};

struct Search {
  std::vector<Query> needles{1};
  std::vector<Id> head;
  std::array<Id, 22> ring{};
  uint64_t position = 0;
  Id begin = 0;
  explicit Search(Id size) : head(size) {}

  void add(Query q) {
    if (q.width > 6 || q.anchor >= q.width)
      throw std::runtime_error("Bad query extent");
    for (Id i = 0; i < q.width; ++i)
      if (!(std::cin >> q.words[i]) || !q.words[i] || q.words[i] >= head.size())
        throw std::runtime_error("Invalid spelling number");
    auto &start = head[q.words[q.anchor]];
    q.next = start;
    start = needles.size();
    needles.push_back(q);
  }

  void step(Id x) {
    ring[begin] = ring[begin + 11] = x;
    if (++begin == 11)
      begin = 0;
    auto *center = ring.data() + begin + 5;
    auto *entry = &head.at(*center);
    while (*entry) {
      auto &q = needles[*entry];
      if (std::equal(q.words.begin(), q.words.begin() + q.width,
                     center - q.anchor)) {
        std::cout << q.number << ' ' << position - 5 - q.anchor << '\n';
        *entry = q.next;
      } else {
        entry = &q.next;
      }
    }
    ++position;
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected text file and vocabulary size");
  Search answers(std::stoul(argv[2]));
  Query q{};
  while (std::cin >> q.number >> q.width >> q.anchor)
    answers.add(q);
  if (!std::cin.eof())
    throw std::runtime_error("Truncated query list");
  std::ifstream input(argv[1], std::ios::binary);
  std::vector<Id> block(1 << 18);
  while (input) {
    input.read(reinterpret_cast<char *>(block.data()),
               block.size() * sizeof(Id));
    auto bytes = input.gcount();
    if (bytes % sizeof(Id))
      throw std::runtime_error("Partial word");
    for (size_t i = 0; i < bytes / sizeof(Id); i++)
      answers.step(block[i]);
  }
  if (!input.eof() || input.bad())
    throw std::runtime_error("Missing training shard");
  for (unsigned i = 0; i < 5; ++i)
    answers.step(0);
  std::cout.flush();
  if (!std::cout)
    throw std::runtime_error("Incomplete search results");
}
