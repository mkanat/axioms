// Read a generated draft backwards through the same sort of observations.
// Input has no authentic second text, only a source, draft and changed
// intervals.
#include "../vote.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>

struct Terms {
  std::unordered_map<std::string, Id> keys;
  Text parse(const std::string &s) {
    Text out;
    std::istringstream stream(s);
    std::string w;
    while (stream >> w) {
      if (w == "[Start]" || w == "[End]")
        throw std::runtime_error("Special boundary used as text");
      auto i = keys.emplace(w, int(keys.size()) + 2).first;
      out.push_back(i->second);
    }
    if (out.empty())
      throw std::runtime_error("Missing text");
    out.push_back(END);
    return out;
  }
  Rows reverse(const std::string &s) {
    auto i = s.find('\t');
    if (i == std::string::npos || i != s.rfind('\t'))
      throw std::runtime_error("Expected two texts");
    return {parse(s.substr(i + 1)), parse(s.substr(0, i))};
  }
};

inline Partition twice(const Corpus &train) {
  auto one = learn(train, divide_all(train, {}), {});
  auto two = learn(train, divide_all(train, one), one);
  return divide_all(train, two);
}

struct Reverse {
  PositionTable target, source;
  std::map<Text, Tallies> dictionary;
  Reverse(const Corpus &train, const Partition &cuts)
      : target(train, cuts, Origin::Target),
        source(train, cuts, Origin::Source) {
    for (auto s : target.sites) {
      auto &item = train[s.row];
      auto y = copy_part(s.z.left(item.a));
      auto x = copy_part(s.z.right(item.b));
      dictionary[y].enter(s.number, {s.z.width(), x});
    }
  }

  void inspect(Line a, Line b, int x, int y, int take, int height) const {
    if (std::min(x, y) < 0 || std::min(take, height) < 1 ||
        std::max(take, height) > WIDE || x > int(a.size()) - take ||
        y > int(b.size()) - height)
      throw std::runtime_error("Out-of-range changed interval");
    auto first = a.subspan(x, take), second = b.subspan(y, height);
    if (std::ranges::equal(first, second))
      throw std::runtime_error("Unchanged proposal");
    // No part of X or its following text is visible to these decisions.
    At offset{y, x};
    const auto prior = a.first(x);
    auto full = target.decide(b, prior, offset, Choice::Consistent);
    auto draft = source.decide(b, prior, offset, Choice::Consistent);
    // Beyond the drafted Collection, force the column comparison to stop at
    // the first unavailable spelling. An absent suffix would resemble padding.
    Text truncated = copy_part(b.first(y + height));
    if (y + height < int(b.size()))
      truncated.push_back(-2);
    auto left = target.decide(truncated, prior, offset, Choice::Consistent);
    Vote only;
    auto series = dictionary.find(copy_part(second));
    if (series != dictionary.end())
      only = series->second.best(0, Choice::Consistent);
    auto match = [&](const Vote &v) {
      return v.valid() && v.proposal.take == height &&
             std::ranges::equal(v.proposal.words, first);
    };
    std::cout << x << ',' << y << ',' << take << ',' << height << ','
              << match(full) << ',' << match(draft) << ',' << match(left) << ','
              << match(only) << ',' << full.n << ',' << full.sites << ','
              << full.depth << ',' << full.witness;
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Give a paired training file");
  Terms terms;
  std::ifstream source(argv[1]);
  std::string row;
  Corpus train;
  while (std::getline(source, row))
    train.push_back(terms.reverse(row));
  if (!source.eof() || train.empty())
    throw std::runtime_error("No training data");
  Reverse check(train, twice(train));
  while (std::getline(std::cin, row)) {
    auto i = row.rfind('\t');
    if (i == std::string::npos)
      throw std::runtime_error("Missing intervals");
    auto draft = terms.reverse(row.substr(0, i));
    std::istringstream in(row.substr(i + 1));
    bool first = true;
    int x, y, t, h;
    while (in >> x) {
      if (!(in >> y >> t >> h))
        throw std::runtime_error("Partial interval");
      if (!first)
        std::cout << ' ';
      first = false;
      check.inspect(draft.b, draft.a, x, y, t, h);
    }
    if (!in.eof())
      throw std::runtime_error("Bad interval");
    std::cout << '\n';
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete input or output");
}
