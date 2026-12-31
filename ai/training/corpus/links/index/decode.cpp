// Invert build_large.prepare without relying on its spelling map or offsets.
// Return the decoded text on stdout for comparison with an independent digest.
#include "binary.hpp"
#include <iostream>
#include <string_view>
#include <unordered_set>

std::vector<std::string> dictionary(const Path &path, size_t n) {
  std::vector<std::string> words(n);
  std::ifstream file(path);
  std::unordered_set<std::string_view> seen;
  seen.reserve(n);
  for (size_t i = 0; i < n; ++i) {
    auto &word = words[i];
    if (!std::getline(file, word) || word.empty() != (i == 0) ||
        !seen.insert(word).second)
      throw std::runtime_error("Invalid or duplicate spelling");
  }
  if (file.peek() != EOF)
    throw std::runtime_error("Spare spellings");
  return words;
}

int main(int argc, char **argv) try {
  if (argc != 2)
    throw std::runtime_error("Expected directory of the integer text");
  std::ios::sync_with_stdio(false);
  Path root(argv[1]);
  auto counts = read(root / "counts");
  auto starts = read(root / "starts");
  if (counts.size() < 2 || counts[0] != 0 || counts[1] != 0 || starts.empty() ||
      starts[0] != 2 || starts.back() != length<Id>(root / "text"))
    throw std::runtime_error("Invalid input tables");
  auto words = dictionary(root / "words", counts.size() - 1);
  Table frequency(words.size(), 0);
  Input<Id> in(root / "text");
  Id x, next = 1;
  if (!in.next(x) || x != 0 || !in.next(x) || x != 0)
    throw std::runtime_error("Incorrect initial sentinels");
  std::string line;
  for (size_t i = 1; i < starts.size(); ++i) {
    if (starts[i] <= starts[i - 1])
      throw std::runtime_error("Paragraph boundary out of order");
    line.clear();
    for (Id j = starts[i - 1]; j < starts[i] - 1; ++j) {
      if (!in.next(x) || !x || x >= words.size() || x > next)
        throw std::runtime_error("Invalid ID or first-seen order");
      next += x == next;
      ++frequency[x];
      if (!line.empty())
        line.push_back(' ');
      line += words[x];
    }
    if (!in.next(x) || x)
      throw std::runtime_error("Missing paragraph boundary");
    line.push_back('\n');
    std::cout.write(line.data(), line.size());
  }
  std::cout.flush();
  if (!std::cout || in.next(x) || next != words.size())
    throw std::runtime_error("Incomplete reconstruction");
  size_t cumulative = 0;
  for (size_t i = 0; i < words.size(); ++i) {
    cumulative += frequency[i];
    if (counts[i + 1] != cumulative)
      throw std::runtime_error("Wrong count");
  }
  std::cerr << starts.size() - 1 << " rows, " << cumulative << " tokens, "
            << words.size() - 1 << " distinct spellings\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
