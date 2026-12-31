// Sort a prefix of completion.index's token positions by the entire remainder
// of their rows. Ties deliberately retain all the repeated occurrences.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>

using Word = uint32_t;
using Path = std::filesystem::path;

int main(int argc, char **argv) {
  if (argc != 4) {
    std::cerr << "Usage: order index end_position output\n";
    return 1;
  }
  Path index(argv[1]);
  std::ifstream input(index / "text", std::ios::binary);
  std::ofstream output(argv[3], std::ios::binary);
  input.exceptions(std::ios::failbit | std::ios::badbit);
  output.exceptions(std::ios::failbit | std::ios::badbit);
  std::vector<Word> text(std::stoul(argv[2]));
  input.read(reinterpret_cast<char *>(text.data()), text.size() * sizeof(Word));
  if (text.empty() || text.back() != 0)
    throw std::runtime_error("Incomplete final row");
  // Counting sort for the first token to limit random accesses to text.
  std::vector<Word> start(*std::max_element(text.begin(), text.end()) + 2);
  for (auto token : text)
    if (token)
      ++start[token + 1];
  for (size_t i = 1; i < start.size(); ++i)
    start[i] += start[i - 1];
  auto next = start;
  std::vector<Word> positions(start.back());
  for (Word i = 0; i < text.size(); ++i)
    if (text[i])
      positions[next[text[i]]++] = i;
  for (size_t token = 1; token + 1 < start.size(); ++token) {
    std::sort(positions.begin() + start[token],
              positions.begin() + start[token + 1], [&](Word a, Word b) {
                do {
                  ++a;
                  ++b;
                } while (text[a] && text[a] == text[b]);
                return text[a] < text[b];
              });
  }
  output.write(reinterpret_cast<const char *>(positions.data()),
               positions.size() * sizeof(Word));
  output.close();
}
