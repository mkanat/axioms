// Align old rows on the fixed Masses of each learned pattern. Counting reads
// the old side of the training file. Writing reads one plain old row per line.
#include <algorithm>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace {
using Id = uint32_t;
using Count = uint64_t;
using Word = std::string_view;
constexpr Id other = 0, digit = 1, lower = 2, upper = 3, start = 4, stop = 5;

struct Hasher {
  using is_transparent = void;
  size_t operator()(Word s) const { return std::hash<Word>{}(s); }
};
struct Spellings {
  std::unordered_map<std::string, Id, Hasher, std::equal_to<>> names{
      {"_D", digit},
      {"_L", lower},
      {"_U", upper},
      {"_Start", start},
      {"_End", stop}};
  Id add(Word w) {
    auto [it, added] = names.try_emplace(std::string(w), names.size() + 1);
    return it->second;
  }
  Id find(Word w) const {
    auto it = names.find(w);
    return it == names.end() ? other : it->second;
  }
};
Id shape(Word w) {
  auto letter = [](char c) {
    return ('A' <= c && c <= 'Z') || ('a' <= c && c <= 'z');
  };
  if ('0' <= w.front() && w.front() <= '9') {
    for (char c : w)
      if (c < '0' || c > '9')
        return other;
    return digit;
  }
  for (char c : w)
    if (!letter(c))
      return other;
  return w.front() < 'a' ? upper : lower;
}
template <class Each> void words(Word line, const Each &take) {
  while (!line.empty()) {
    auto space = line.find(' ');
    if (space == 0)
      throw std::runtime_error("Empty token");
    take(line.substr(0, space));
    if (space == Word::npos)
      break;
    line.remove_prefix(space + 1);
  }
}
Word field(Word &line) {
  auto tab = line.find('\t');
  if (tab == Word::npos)
    throw std::runtime_error("Missing field");
  auto token = line.substr(0, tab);
  line.remove_prefix(tab + 1);
  return token;
}
struct Token {
  Id word, kind;
};
struct Pattern {
  std::vector<Id> mass;
  int outside{}, anchor{};
  Count sites{}, pages{}, last{}, unchanged{}, last_equal{};
  bool fits(const std::vector<Token> &row, int begin) const {
    if (begin < 0 || size_t(begin) + mass.size() > row.size())
      return false;
    for (size_t i = 0; i < mass.size(); ++i) {
      auto actual = row[begin + i];
      if ((mass[i] < start ? actual.kind : actual.word) != mass[i])
        return false;
    }
    return true;
  }
};
struct Target {
  int offset;
  std::unordered_map<Id, std::vector<Id>> keys;
};
class Match {
  Spellings code;
  std::vector<Token> row;
  std::vector<std::vector<Target>> selected;
  std::vector<Pattern> rules;
  void index() {
    // Align first at the two fixed spellings least common in the catalogue,
    // purely to save work. Still compare every token of each surviving pattern.
    std::vector<Id> uses(code.names.size() + 1);
    for (auto &p : rules)
      for (Id w : p.mass)
        ++uses[w];
    selected.resize(uses.size());
    for (Id i = 0; i < rules.size(); ++i) {
      auto &p = rules[i];
      std::vector<int> positions;
      for (int j = 0; j < int(p.mass.size()); ++j)
        if (p.mass[j] >= start)
          positions.push_back(j);
      if (positions.size() < 2)
        throw std::runtime_error("Expected two fixed columns");
      std::ranges::sort(positions, {},
                        [&](int j) { return std::pair(uses[p.mass[j]], j); });
      int a = positions[0], b = positions[1];
      p.anchor = a;
      auto &out = selected[p.mass[a]];
      auto it = std::ranges::find(out, b - a, &Target::offset);
      if (it == out.end()) {
        out.push_back({b - a, {}});
        it = std::prev(out.end());
      }
      it->keys[p.mass[b]].push_back(i);
    }
  }

public:
  explicit Match(const char *path) {
    std::ifstream input(path);
    if (!input)
      throw std::runtime_error("Could not open frame catalogue");
    std::string line;
    while (std::getline(input, line)) {
      Pattern pattern;
      Word rest = line;
      auto capture = [&](Word w) { pattern.mass.push_back(code.add(w)); };
      words(field(rest), capture);
      pattern.outside = pattern.mass.size();
      auto suffix = field(rest);
      for (int k = 0; k < 5; ++k)
        words(field(rest), capture);
      words(suffix, capture);
      rules.push_back(std::move(pattern));
    }
    if (!input.eof())
      throw std::runtime_error("Incomplete rule file");
    index();
  }

  void examine(Word text, Count page, Count ordinal, bool equal) {
    row.clear();
    row.push_back({start, other});
    words(text, [&](Word w) { row.push_back({code.find(w), shape(w)}); });
    row.push_back({stop, other});
    if (!page)
      std::cout << ordinal;
    for (int i = 0; i < int(row.size()); ++i) {
      Id a = row[i].word;
      if (!a)
        continue;
      for (const auto &target : selected[a]) {
        int j = i + target.offset;
        if (j < 0 || j >= int(row.size()))
          continue;
        Id b = row[j].word;
        if (!b)
          continue;
        auto other = target.keys.find(b);
        if (other == target.keys.end())
          continue;
        for (Id id : other->second) {
          auto &rule = rules[id];
          int begin = i - rule.anchor;
          if (!rule.fits(row, begin))
            continue;
          if (!page) {
            int at = begin + rule.outside - 1;
            if (at < 0 || at >= int(row.size()) - 2)
              throw std::runtime_error("Invalid first position");
            std::cout << ' ' << id << ' ' << at;
          } else {
            ++rule.sites;
            if (equal && rule.last_equal != page) {
              ++rule.unchanged;
              rule.last_equal = page;
            }
            if (rule.last != page) {
              ++rule.pages;
              rule.last = page;
            }
          }
        }
      }
    }
    if (!page)
      std::cout << '\n';
  }

  void tally() const {
    for (auto &p : rules)
      std::cout << p.pages << '\t' << p.sites << '\t' << p.unchanged << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  if (argc != 3 || (Word(argv[1]) != "count" && Word(argv[1]) != "issue"))
    throw std::runtime_error("Expected count|issue rules");
  Match matcher(argv[2]);
  bool count = Word(argv[1]) == "count";
  std::string line;
  Count ordinal = 0;
  while (std::getline(std::cin, line)) {
    Word row = line;
    Count page = 0;
    bool equal = false;
    if (count) {
      auto value = field(row);
      auto [ptr, error] =
          std::from_chars(value.data(), value.data() + value.size(), page);
      if (ptr != value.data() + value.size() || error != std::errc{} || !page)
        throw std::runtime_error("Invalid article ID");
      field(row);
      field(row);
      field(row);
      Word old = field(row);
      equal = old == row;
      row = old;
    } else if (row.find('\t') != Word::npos)
      throw std::runtime_error("Supply only plain old paragraphs");
    matcher.examine(row, page, ordinal++, equal);
  }
  if (!std::cin.eof())
    throw std::runtime_error("Input failure");
  if (count)
    matcher.tally();
  std::cout.flush();
  if (!std::cout)
    throw std::runtime_error("Output failure");
  std::cerr << ordinal << " rows\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
