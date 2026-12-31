// Write the first occurrence of each uppercase Mass in each article.
// Keep the ordinary neighbors, untouched by any interpretation of parentheses.
#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_set>

namespace {
constexpr std::size_t width = 8;
using Streams = std::array<std::ofstream, 26>;

std::size_t scan(const std::string &row, std::size_t page, std::size_t number,
                 std::unordered_set<std::string> &seen, Streams &out) {
  std::size_t written = 0;
  const std::string_view text(row);
  for (std::size_t i = 0, pos = 0; i < row.size(); ++pos) {
    const auto delim = text.find(' ', i);
    const auto end = delim == text.npos ? text.size() : delim;
    if (end == i)
      throw std::runtime_error("Empty spelling");
    if (end - i >= 2 && end - i <= 6 && row[i] >= 'A' && row[i] <= 'Z') {
      auto j = i + 1;
      while (j != end && row[j] >= 'A' && row[j] <= 'Z')
        ++j;
      if (j == end && seen.emplace(text.substr(i, end - i)).second) {
        auto start = i;
        for (std::size_t k = 0; k < width && start; ++k) {
          --start;
          while (start && row[start - 1] != ' ')
            --start;
        }
        const auto left = text.substr(start, i ? i - start - 1 : 0);
        std::string_view right;
        if (end < text.size())
          right = text.substr(end + 1, text.find(' ', end + 1) - end - 1);
        out[row[i] - 'A'] << text.substr(i, end - i) << '\t' << page << '\t'
                          << number << '\t' << pos << '\t' << left << '\t'
                          << right << '\n';
        ++written;
      }
    }
    i = end + 1;
  }
  return written;
}
} // namespace

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected .pages, .txt, output folder");
  std::ifstream pages(argv[1]), body(argv[2]);
  if (!pages || !body)
    throw std::runtime_error("Missing input");
  Streams out;
  for (int i = 0; i < 26; ++i) {
    out[i].exceptions(std::ios::failbit | std::ios::badbit);
    out[i].open(std::string(argv[3]) + "/" + char('A' + i) + ".tsv");
  }
  std::string title, text;
  std::size_t row = 0, first = 0, stop = 0, page = 0, total = 0, id = 0;
  std::unordered_set<std::string> seen;
  while (pages >> id >> first >> stop) {
    std::getline(pages, title);
    if (first != row || stop <= first)
      throw std::runtime_error("Noncontiguous article");
    seen.clear();
    for (; row < stop; ++row) {
      if (!std::getline(body, text))
        throw std::runtime_error("Incomplete article");
      total += scan(text, page, row, seen, out);
    }
    if (++page % 1000000 == 0)
      std::cout << page << ' ' << total << std::endl;
  }
  if (!pages.eof() || !body || body.peek() != EOF)
    throw std::runtime_error("Trailing input");
  for (auto &file : out)
    file.close();
  std::cout << page << " articles, " << row << " paragraphs, " << total
            << " first uses" << std::endl;
}
