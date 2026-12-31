// Test whether a change observed elsewhere completes a supplied
// change, or identifies a place to resume in the source.
#pragma once
#include "position.hpp"
namespace prose_pair {
struct Exchange {
  Words x, y;
  Id round, count;
  bool mutual = false;
};
struct Use {
  Id support = 0, left = 0, written = 0, at_source = 0, round = 0, reply = pass;
  bool better(const Use &prior) const {
    auto value = [](const Use &u) {
      return std::tuple{u.left + u.written, u.written, u.support,
                        pass - u.round, pass - u.at_source};
    };
    return value(*this) > value(prior);
  }
};
struct Uses {
  std::array<Use, 3> all;
  Use mutual;
};
class Lexicon {
  std::vector<Exchange> rows;
  std::unordered_map<Big, Words> index;
  static void nominate(const Words &row, Id i,
                       std::map<Words, std::pair<Id, Id>> &places, Id n) {
    auto &[support, who] = places[row];
    if (support < n) {
      support = n;
      who = i;
    } else if (support == n)
      who = pass;
  }

public:
  void read(const Path &path, Alphabet &abc) {
    if (path == "-")
      return;
    std::ifstream input(path);
    check(input.good(), "Missing exchanges");
    std::map<Words, std::pair<Id, Id>> sources, targets;
    for (std::string line; std::getline(input, line);) {
      std::istringstream in(line);
      std::string a, b;
      std::getline(in, a, '\t');
      std::getline(in, b, '\t');
      Id n, c;
      check(bool(in >> n >> c) && n && n <= 3 && c, "Invalid exchange counts");
      Exchange e{abc.read(a), abc.read(b), n, c};
      check(!e.x.empty() && !e.y.empty(), "Empty exchange");
      for (auto token : e.y) {
        auto &candidate = index[key(e.x.front(), token)];
        if (candidate.empty() || candidate.back() != rows.size())
          candidate.push_back(rows.size());
      }
      nominate(e.x, rows.size(), sources, c);
      nominate(e.y, rows.size(), targets, c);
      rows.push_back(std::move(e));
    }
    for (Id i = 0; i < rows.size(); ++i) {
      auto &e = rows[i];
      e.mutual = sources.at(e.x).second == i && targets.at(e.y).second == i;
    }
  }
  size_t size() const { return rows.size(); }
  Uses find(Row a, Row prefix) const {
    Uses out;
    if (prefix.empty() || rows.empty())
      return out;
    for (Id i = 0; i < a.size(); ++i) {
      auto it = index.find(key(a[i], prefix.back()));
      if (it == index.end())
        continue;
      for (auto number : it->second) {
        auto &e = rows[number];
        if (i + e.x.size() > a.size() ||
            !std::equal(e.x.begin(), e.x.end(), a.begin() + i))
          continue;
        for (Id k = 1; k <= std::min(prefix.size(), e.y.size()); ++k) {
          Id t = prefix.size() - k;
          if (!std::equal(e.y.begin(), e.y.begin() + k, prefix.begin() + t))
            continue;
          Id w = 0;
          while (w < std::min(t, i) && prefix[t - w - 1] == a[i - w - 1])
            ++w;
          if (w == i && w == t)
            ++w;
          if (!w)
            continue;
          Id reply = k == e.y.size() ? at(a, i + e.x.size()) : e.y[k];
          Use next{e.count, w, k, i, e.round, reply};
          for (Id r = e.round - 1; r < out.all.size(); ++r)
            if (next.better(out.all[r]))
              out.all[r] = next;
          if (e.mutual && next.better(out.mutual))
            out.mutual = next;
        }
      }
    }
    return out;
  }
};
} // namespace prose_pair
