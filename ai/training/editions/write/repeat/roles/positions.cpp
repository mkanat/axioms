// Report the same two rounds of alignment as the parent experiment.
#include "../../write.hpp"
#include <fstream>
#include <sstream>
#include <unordered_map>

struct Terms {
  std::unordered_map<std::string, int> ids;
  std::vector<std::string> words{"[Start]", "[End]"};
  Text read(const std::string &line) {
    std::istringstream stream(line);
    Text output;
    std::string mass;
    while (stream >> mass) {
      auto entry = ids.emplace(mass, int(ids.size()) + 2);
      if (entry.second)
        words.push_back(mass);
      output.push_back(entry.first->second);
    }
    output.push_back(END);
    return output;
  }
  Rows pair(const std::string &s) {
    auto tab = s.find('\t');
    if (tab == std::string::npos || s.rfind('\t') != tab)
      throw std::runtime_error("Expected two fields");
    return {read(s.substr(0, tab)), read(s.substr(tab + 1))};
  }
};

void finish(Terms &terms, const Corpus &train, const Partition &cuts) {
  PositionTable table(train, cuts, Origin::Target);
  std::string line;
  while (std::getline(std::cin, line)) {
    auto j = line.find('\t');
    std::istringstream numbers(line.substr(0, j));
    At cursor;
    if (j == std::string::npos || !(numbers >> cursor.x >> cursor.y))
      throw std::runtime_error("Missing origins");
    auto [a, b] = terms.pair(line.substr(j + 1));
    b.pop_back();
    auto output = write(a, b, cursor, table, int(a.size()) * WIDE,
                        Choice::Consistent, Method::Reopen, false);
    b.insert(b.end(), output.continuation.begin(), output.continuation.end());
    if (b.back() != END)
      throw std::runtime_error("Missing end");
    bool first = true;
    for (Id w : b) {
      if (!first)
        std::cout << ' ';
      std::cout << terms.words.at(w);
      first = false;
    }
    std::cout << '\n';
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete answers");
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Specify the training file");
  Terms terms;
  std::ifstream f(argv[1]);
  std::string line;
  Corpus train;
  while (std::getline(f, line))
    train.push_back(terms.pair(line));
  if (!f.eof() || train.empty())
    throw std::runtime_error("No training data");
  auto one = learn(train, divide_all(train, {}), {});
  auto two = learn(train, divide_all(train, one), one);
  auto cuts = divide_all(train, two);
  if (std::string(argv[2]) == "finish") {
    finish(terms, train, cuts);
    return 0;
  }
  if (std::string(argv[2]) != "align")
    throw std::runtime_error("Unknown request");
  for (auto &row : cuts) {
    bool first = true;
    for (auto p : row) {
      if (!first)
        std::cout << ' ';
      std::cout << p.x << ' ' << p.y;
      first = false;
    }
    std::cout << '\n';
  }
  if (!std::cout)
    throw std::runtime_error("Write failed");
}
