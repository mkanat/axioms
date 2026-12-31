// Read all eligible first-column ties in the sampled openings. Keep the
// earliest supporting position for order and the column vote for feedback.
#include "frames.hpp"
#include <iostream>
#include <map>

namespace {
using namespace shapes;
using Positions = std::vector<Id>;

// Begin after the tied first Mass and choose the remaining five columns
// on observations supporting exactly that first decision.
Id finish(Span text, Positions positions) {
  for (Id j = 1; j < horizon; ++j) {
    if (positions.size() < 2 || !text[positions.front() + j])
      break;
    std::map<Id, Id> counts;
    for (Id p : positions)
      ++counts[text[p + j + 1]];
    Id best = 0, choice = 0;
    for (Id p : positions) {
      Id y = text[p + j + 1];
      if (counts[y] > best) {
        best = counts[y];
        choice = y;
      }
    }
    std::erase_if(positions, [&](Id p) { return text[p + j + 1] != choice; });
  }
  return positions.front();
}

struct Select {
  Text train, target;
  File<Id> positions, offsets, pages, witnesses;
  File<Literal> one;
  bool pilot;

  Select(Source s, bool small)
      : train(s.index()), target(s.target()),
        positions(s.index() / "positions"), offsets(s.index() / "counts"),
        pages(s.target() / "pages"),
        witnesses(s.table("literal", "one.witnesses")),
        one(s.table("literal", "one")), pilot(small) {
    require(one.size() == target.tokens() && pages.size() == target.rows(),
            "Different requests");
  }

  Span sites(const Literal &a, Span prefix, size_t prev) const {
    if (a.width >= 3)
      return witnesses.view().subspan(prev, a.n);
    Id x = prefix.back();
    auto group =
        positions.view().subspan(offsets[x], offsets[x + 1] - offsets[x]);
    if (a.width == 1)
      return group;
    auto left = prefix[prefix.size() - 2];
    return Span(std::ranges::equal_range(
        group, left, {}, [&](Id p) { return train.words[p - 1]; }));
  }

  std::vector<Alternative> choices(const Literal &a, Span prefix,
                                   size_t prev) const {
    auto input = sites(a, prefix, prev);
    require(input.size() == a.n, "Lost literal witnesses");
    auto text = train.words.view();
    std::map<Id, Positions> votes;
    for (Id p : input) {
      if (!std::ranges::equal(prefix.last(a.width),
                              text.subspan(p + 1 - a.width, a.width)))
        throw std::runtime_error("Wrong witness");
      votes[text[p + 1]].push_back(p);
    }
    std::vector<std::pair<Id, Alternative>> ordered;
    for (auto &[y, group] : votes) {
      if (group.size() > a.first_votes)
        throw std::runtime_error("Wrong first vote total");
      if (group.size() == a.first_votes) {
        std::sort(group.begin(), group.end());
        ordered.emplace_back(group.front(),
                             Alternative{y, finish(text, group)});
      }
    }
    std::ranges::sort(ordered, {}, &std::pair<Id, Alternative>::first);
    std::vector<Alternative> result;
    for (const auto &r : ordered)
      result.push_back(r.second);
    if (result.size() < 2 || result.front().witness != a.column)
      throw std::runtime_error("Different first-column decision");
    return result;
  }

  void run(const Path &dest) const {
    Binary questions(dest / "frames"), candidates(dest / "options");
    size_t start = 0;
    Id all = 0, selected = 0, begin = 0, articles = 0, last = missing;
    for (Id r = 0; r < target.rows(); ++r) {
      Id page = pages[r];
      bool keep = sample(page, pilot);
      auto line = target.row(r);
      for (Id cut = 1; cut <= line.size(); ++cut) {
        Id i = target.starts[r] + cut - r - 3;
        auto &a = one[i];
        size_t at = start;
        start += a.count();
        if (!keep)
          continue;
        ++all;
        if (last != page) {
          ++articles;
          last = page;
        }
        if (cut < length || !(a.flags & 4) || !a.width || a.width >= length ||
            a.n > cap)
          continue;
        auto prefix = line.first(cut);
        auto result = choices(a, prefix, at);
        Frame f{i, begin, Id(result.size()), {}};
        std::ranges::copy(prefix.last(length), f.visible.begin());
        questions.add(f);
        for (auto option : result)
          candidates.add(option);
        begin += result.size();
        ++selected;
      }
    }
    require(start == witnesses.size(), "Wrong witness total");
    questions.close();
    candidates.close();
    std::cout << articles << " pages, " << all << " turns, " << selected
              << " tied choices, " << begin << " eligible options\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected root split output pilot");
  Select({argv[1], argv[2]}, std::stoi(argv[4])).run(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
