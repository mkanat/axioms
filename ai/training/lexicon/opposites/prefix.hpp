#pragma once
#include "rules.hpp"
#include <sstream>

struct Event {
  Id document, start, x, gap, marker, answer;
};
static_assert(sizeof(Event) == 6 * sizeof(Id));

struct Candidates {
  std::vector<Words> links;
  Words initials;
  explicit Candidates(const std::string &root) {
    std::ifstream words(root + "/words");
    std::string row;
    while (std::getline(words, row)) {
      std::istringstream fields(row);
      Id i;
      std::string spelling;
      if (!(fields >> spelling >> i) || !i)
        throw std::runtime_error("Invalid word");
      if (i >= links.size())
        links.resize(i + 1);
    }
    std::ifstream occupants(root + "/occupants"), pairs(root + "/pairs");
    Id x, y, current = 0, pair;
    while (std::getline(occupants, row)) {
      std::istringstream fields(row);
      if (!(fields >> pair) || pair <= current)
        throw std::runtime_error("Unordered inventory");
      while (current < pair) {
        if (!(pairs >> x >> y))
          throw std::runtime_error("Missing pair");
        ++current;
      }
      links.at(x).push_back(y);
      links.at(y).push_back(x);
    }
    if (!current || !occupants.eof())
      throw std::runtime_error("Missing inventory");
    for (Id i = 0; i < links.size(); ++i)
      if (!links[i].empty()) {
        std::ranges::sort(links[i]);
        initials.push_back(i);
      }
  }
  bool contains(Id x) const { return x < links.size() && !links[x].empty(); }
  bool admit(Id x, Id y) const {
    return contains(x) && std::ranges::binary_search(links[x], y);
  }
};

struct Openings {
  struct Family {
    Id number;
    Words between;
    std::vector<Rule> signs;
  };
  std::vector<std::vector<Family>> groups;
  explicit Openings(const std::string &root) {
    std::unordered_map<Id, Family> by_gap;
    std::ifstream in(root + "/channels");
    Id i, g;
    while (in >> i) {
      Rule r{};
      r.id = i;
      in >> g >> r.earlier >> r.between;
      if (!in || !r.earlier || r.earlier > 2 || !r.between ||
          r.between >= radius || !g)
        throw std::runtime_error("Bad opening");
      if (r.earlier == 2)
        in >> r.extra;
      in >> r.left;
      Words k(r.between);
      for (auto &w : k)
        if (!(in >> w) || !w)
          throw std::runtime_error("Invalid interior");
      auto &row = by_gap[g];
      if (row.number && row.between != k)
        throw std::runtime_error("Changed gap");
      row.number = g;
      row.between = k;
      row.signs.push_back(r);
    }
    if (!in.eof() || by_gap.empty())
      throw std::runtime_error("Missing channels");
    for (auto &[g1, row] : by_gap) {
      for (const auto &[g2, other] : by_gap)
        if (g1 != g2 && row.between.size() <= other.between.size() &&
            std::equal(row.between.rbegin(), row.between.rend(),
                       other.between.rbegin()))
          throw std::runtime_error(" Two interiors end at the same cut");
      // More positions take precedence, with first eligible rule breaking ties.
      std::ranges::stable_sort(row.signs, std::greater<>(), &Rule::earlier);
      Id first = row.between.front();
      if (first >= groups.size())
        groups.resize(first + 1);
      groups[first].push_back(row);
    }
    for (auto &list : groups)
      std::ranges::sort(list, {}, &Family::number);
  }
};
