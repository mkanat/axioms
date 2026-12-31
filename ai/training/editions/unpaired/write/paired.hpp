#pragma once
#include "../../write/words.hpp"

#include <fstream>
#include <sstream>
#include <string>
#include <unordered_map>

struct Vocabulary {
  std::vector<std::string> tokens{"[Start]", "[End]"};
  std::unordered_map<std::string, Id> ids;

  Text encode(const std::string &line, bool complete) {
    Text result;
    std::string w;
    std::istringstream stream(line);
    while (stream >> w) {
      if (w == "[Start]" || w == "[End]")
        throw std::runtime_error("Invalid boundary in input");
      auto [it, fresh] = ids.emplace(w, int(tokens.size()));
      if (fresh)
        tokens.push_back(w);
      result.push_back(it->second);
    }
    if (complete) {
      if (result.empty())
        throw std::runtime_error("Missing complete passage");
      result.push_back(END);
    }
    return result;
  }

  Rows pair(const std::string &line, bool training) {
    auto cut = line.find('\t');
    if (cut == std::string::npos || line.rfind('\t') != cut)
      throw std::runtime_error("Expected two text fields");
    return {encode(line.substr(0, cut), true),
            encode(line.substr(cut + 1), training)};
  }

  void forget(size_t count) {
    while (tokens.size() > count) {
      ids.erase(tokens.back());
      tokens.pop_back();
    }
  }

  void emit(Line words, bool complete) const {
    if (words.empty() || (complete && words.back() != END))
      throw std::runtime_error("Incomplete response");
    char separator = '\t';
    for (Id w : words) {
      std::cout << separator << tokens.at(w);
      separator = ' ';
    }
  }
};

Corpus load(Vocabulary &v, const std::string &path) {
  std::ifstream input(path);
  Corpus train;
  std::string line;
  while (std::getline(input, line))
    train.push_back(v.pair(line, true));
  if (!input.eof() || train.empty())
    throw std::runtime_error("Could not read training pairs");
  return train;
}

struct Alignment {
  Partition literal;
  Exchanges links;
  Partition revised;
  explicit Alignment(const Corpus &train) {
    literal = divide_all(train, {});
    auto once = learn(train, literal, {});
    auto middle = divide_all(train, once);
    links = learn(train, middle, once);
    revised = divide_all(train, links);
  }
};
