#include "tokens.hpp"
#include <charconv>

namespace {
using namespace observations;
using Count = std::uint64_t;

Id integer(View string) {
  Id value;
  auto last = string.data() + string.size();
  auto [p, error] = std::from_chars(string.data(), last, value);
  require(p == last && error == std::errc(), "Invalid coordinate");
  return value;
}

Id save(std::string &row, View text, Vocabulary &vocabulary) {
  require(!text.empty() && text.back() != ' ', "Invalid first paragraph");
  Id size = 0;
  for (char c : text)
    size += c == ' ';
  encode(row, ++size);
  while (!text.empty())
    encode(row, vocabulary.add(take(text, ' ')));
  return size;
}

void build(const std::string &folder) {
  Vocabulary vocabulary;
  Count pages = 0, same = 0, earlier = 0, later = 0;
  Id previous = 0;
  std::ofstream out;
  out.exceptions(std::ios::failbit | std::ios::badbit);
  out.open(folder + "/paragraphs", std::ios::binary);
  std::string line, row;
  while (std::getline(std::cin, line)) {
    View rest = line;
    Id page = integer(take(rest, '\t'));
    integer(take(rest, '\t'));
    Id old = integer(take(rest, '\t'));
    integer(take(rest, '\t'));
    require(!pages || old > previous, "Incorrect lead order");
    previous = old;
    View x = take(rest, '\t');
    require(rest.find('\t') == View::npos, "Extra column");
    row.clear();
    encode(row, page);
    Id n = save(row, x, vocabulary);
    earlier += n;
    if (x == rest) {
      ++same;
      later += n;
      encode(row, 0);
    } else {
      later += save(row, rest, vocabulary);
    }
    out.write(row.data(), row.size());
    ++pages;
    if (pages % 500000 == 0)
      std::cerr << pages << " leads, " << vocabulary.size() << " spellings\n";
  }
  require(std::cin.eof() && pages, "Missing training input");
  out.close();
  vocabulary.save(folder + "/words");
  std::cout << "pages\t" << pages << "\nsame\t" << same << "\nearlier\t"
            << earlier << "\nlater\t" << later << "\nspellings\t"
            << vocabulary.size() << "\n";
}
} // namespace

int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  observations::require(argc == 2, "Supply an output directory");
  build(argv[1]);
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
