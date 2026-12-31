// A separate writer. Require an ending with three training articles,
// remove all articles supporting the longer ending and consider the
// recurring Collections among the remaining sites.
#include "reopen.hpp"
#include <iostream>

namespace {
using namespace shorter;
struct Votes {
  Id first, place, n = 0;
  Count count{};
  Evidence articles{};
  void add(const Pair &d, Id page, Span text) {
    ++n;
    count.add(text, page, {d.p, d.y, d.v, d.h}, articles);
  }
  bool beats(const Votes &other) const {
    return articles.pages > other.articles.pages ||
           (articles.pages == other.articles.pages && first < other.first);
  }
};

struct Search {
  Text train;
  Span text;
  literal::Pages pages;
  Open inputs;
  File<Literal> three;
  File<Pair> pairs;
  std::vector<Ballot> ballots;
  std::vector<Votes> places, replies;
  explicit Search(Source s)
      : train(s.index()), text(train.words.view()),
        pages(s.index(), s.dir() / "train" / "pages", text), inputs(s),
        three(s.table("literal", "three")), pairs(name(s, "three", "pairs")) {}

  Reopened decide(Id articles) {
    places.clear();
    replies.clear();
    for (Id i = 0; i < ballots.size(); ++i) {
      auto &b = ballots[i];
      Id page = pages.at(b.pair.p);
      Id j = 0;
      while (j < places.size() &&
             !aligned(ballots[places[j].first].pair, b.pair))
        ++j;
      if (j == places.size())
        places.push_back({i, j});
      places[j].add(b.pair, page, text);
      Id k = 0;
      while (k < replies.size() &&
             (replies[k].place != j || ballots[replies[k].first].key != b.key))
        ++k;
      if (k == replies.size())
        replies.push_back({i, j});
      replies[k].add(b.pair, page, text);
    }
    Id first = 0;
    for (Id j = 1; j < places.size(); ++j)
      if (places[j].beats(places[first]))
        first = j;
    auto choose = [&](bool condition) {
      Id win = missing;
      for (Id k = 0; k < replies.size(); ++k) {
        if (condition && replies[k].place != first)
          continue;
        if (win == missing || replies[k].beats(replies[win]))
          win = k;
      }
      auto &r = replies.at(win);
      auto &p = places.at(r.place);
      return Proposal{ballots[r.first].pair, p.articles, r.articles, p.n, r.n};
    };
    return {choose(true), choose(false),     Id(ballots.size()),
            articles,     Id(places.size()), Id(replies.size())};
  }

  void write(Path path) {
    Binary out(path);
    Id all = 0, shorter = 0, issued = 0, plural = 0, varying = 0,
       unavailable = 0;
    size_t k = 0;
    while (k < pairs.size()) {
      ++all;
      auto i = pairs[k].number;
      auto &a = inputs.one[i], &b = three[i];
      require(a.width >= b.width && b.count() && b.pages >= 3,
              "Incorrect Three source");
      size_t end = k;
      while (end < pairs.size() && pairs[end].number == i)
        ++end;
      if (a.width == b.width || !a.count()) {
        unavailable += a.width != b.width;
        k = end;
        continue;
      }
      ++shorter;
      auto excluded = inputs.exclude(i, pages);
      require(excluded.size() <= 2, "Unexpected support for longer ending");
      ballots.clear();
      Id last = missing, articles = 0;
      while (k < end) {
        size_t start = k++;
        Id origin = pairs[start].p;
        while (k < end && pairs[k].p == origin)
          ++k;
        Id page = pages.at(origin);
        if (std::ranges::find(excluded, page) != excluded.end())
          continue;
        auto b = nomination(text, pairs.view().subspan(start, k - start),
                            Filter::joined)
                     .ballot;
        if (!b.moves())
          continue;
        if (page != last) {
          ++articles;
          last = page;
        }
        ballots.push_back(b);
      }
      if (ballots.empty())
        continue;
      auto r = decide(articles);
      ++issued;
      plural += r.by_place.placement.pages >= 2;
      varying += r.by_place.placement.varied();
      out.add(r);
    }
    out.close();
    std::cout << all << " openings with alignments, " << shorter << " shorter, "
              << unavailable << " without exclusion list, " << issued
              << " proposals, " << plural << " placed by multiple articles, "
              << varying << " with different repeated Collections\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split and output file");
  Search({argv[1], argv[2]}).write(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
