// Read the first appearance of each exact long spelling in a page.
// Admit an article only after checking it never uses the associated initials.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace {
using Id = std::size_t;
constexpr Id missing = std::numeric_limits<Id>::max();
struct Node {
  std::unordered_map<std::string, Id> after;
  Id code = missing;
};
struct Position {
  Id row;
  Id begin;
  std::string left;
  std::string right;
};
using Streams = std::array<std::ofstream, 26>;

class Names {
  std::vector<Node> nodes{1};
  std::vector<std::string> initials;
  std::unordered_set<std::string> short_names;
  std::unordered_map<Id, Position> first;
  std::vector<std::string_view> words;

  void insert(Id form, const std::string &x, const std::string &name) {
    if (form == initials.size())
      initials.push_back(x);
    if (initials.at(form) != x)
      throw std::runtime_error("Inconsistent catalog");
    Id n = 0;
    Id i = 0;
    while (i < name.size()) {
      auto stop = name.find(' ', i);
      auto word = name.substr(i, stop - i);
      auto [it, fresh] = nodes[n].after.emplace(word, nodes.size());
      n = it->second;
      if (fresh)
        nodes.emplace_back();
      if (stop == name.npos)
        break;
      i = stop + 1;
    }
    if (nodes[n].code != missing && nodes[n].code != form)
      throw std::runtime_error("Spelling matched two forms");
    nodes[n].code = form;
  }

  void record(Id index, Id row, Id a, Id end) {
    if (first.contains(index))
      return;
    const Id left = a > 8 ? a - 8 : 0;
    std::string before;
    for (auto j = left; j < a; ++j) {
      if (j > left)
        before += ' ';
      before += words[j];
    }
    std::string right;
    if (end < words.size())
      right = words[end];
    first.emplace(index, Position{row, a, before, right});
  }

public:
  explicit Names(std::ifstream &catalog) {
    Id n = 0;
    std::string x, long_name;
    while (catalog >> n >> x) {
      if (catalog.get() != '\t' || !std::getline(catalog, long_name))
        throw std::runtime_error("Missing full form");
      insert(n, x, long_name);
    }
    if (!catalog.eof())
      throw std::runtime_error("Damaged catalog");
  }

  void scan(std::string_view line, Id row) {
    words.clear();
    for (Id j = 0; j < line.size();) {
      auto delim = line.find(' ', j);
      auto token = line.substr(j, delim - j);
      if (token.empty())
        throw std::runtime_error("Extra space");
      words.push_back(token);
      j += token.size() + 1;
    }
    for (Id i = 0; i < words.size(); ++i) {
      auto token = words[i];
      if (token[0] < 'A' || token[0] > 'Z')
        continue;
      if (token.size() >= 2 && token.size() <= 6 &&
          token.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ") == token.npos)
        short_names.emplace(token);
      Id n = 0;
      for (auto j = i; j < words.size(); ++j) {
        auto it = nodes[n].after.find(std::string(words[j]));
        if (it == nodes[n].after.end())
          break;
        n = it->second;
        if (nodes[n].code != missing)
          record(nodes[n].code, row, i, j + 1);
        if (nodes[n].after.empty())
          break;
      }
    }
  }

  Id emit(Streams &out, Id page) {
    Id count = 0;
    std::vector<Id> ordered;
    for (auto &[key, position] : first)
      ordered.push_back(key);
    std::sort(ordered.begin(), ordered.end());
    for (auto key : ordered) {
      auto &x = initials[key];
      const auto &p = first.at(key);
      if (short_names.contains(x))
        continue;
      out[x[0] - 'A'] << key << '\t' << page << '\t' << p.row << '\t' << p.begin
                      << '\t' << p.left << '\t' << p.right << '\n';
      ++count;
    }
    short_names.clear();
    first.clear();
    return count;
  }
};
} // namespace
int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error(
        "Expected catalog, .pages, .txt, output directory");
  std::ifstream catalog(argv[1]), pages(argv[2]), body(argv[3]);
  if (!catalog || !pages || !body)
    throw std::runtime_error("Missing file");
  Names names(catalog);
  Streams out;
  for (int i = 0; i < 26; ++i) {
    out[i].exceptions(std::ios::failbit | std::ios::badbit);
    out[i].open(std::string(argv[4]) + "/" + char('A' + i) + ".tsv");
  }
  Id id = 0, row = 0, first = 0, stop = 0, page = 0, total = 0;
  std::string title, line;
  while (pages >> id >> first >> stop) {
    std::getline(pages, title);
    if (first != row || stop <= first)
      throw std::runtime_error("Bad page");
    for (; row < stop; ++row) {
      if (!std::getline(body, line))
        throw std::runtime_error("Missing paragraph");
      names.scan(line, row);
    }
    total += names.emit(out, page);
    if (++page % 1000000 == 0)
      std::cout << page << ' ' << total << std::endl;
  }
  if (!pages.eof() || !body || body.peek() != EOF)
    throw std::runtime_error("Trailing input");
  for (auto &file : out)
    file.close();
  std::cout << page << " articles, " << row << " paragraphs, " << total
            << " full forms" << std::endl;
}
