// All literal continuations of the chosen branch after k supported positions.
#include "../../../../../training.hpp"
#include <unordered_set>

namespace witnesses {
using namespace prose;
struct Branch {
  Id k, step, evidence, alternate;
  Reply words;
};
struct Request {
  Id number, row, cut, width, w;
  Branch pair, prefix;
};
struct Counts {
  Id n{}, outside{}, keep{}, different{}, complete{}, other_complete{},
      alternate{}, other_alternate{};
};
struct Record {
  Id number;
  Counts pair, prefix;
};
static_assert(sizeof(Request) == 100 && sizeof(Record) == 68);
using Pages = std::unordered_set<Id>;

struct Corpus {
  opening::Training train;
  Text prompts;
  File<Id> positions, ties;
  File<opening::Site> sites;
  Corpus(Source input, const Path &p)
      : train(input, p), prompts(input.target()),
        positions(input.index() / "positions"),
        ties(p / (input.split + ".ties")), sites(p / "sites") {
    require(positions.size() == train.rows.tokens(), "Incorrect positions");
  }

  // The occurrence table within a spelling is sorted by the prior two.
  Span triple(Span words, size_t j) const {
    auto word = words[j];
    Id start = train.counts[word], stop = train.counts[word + 1];
    Span options = positions.view().subspan(start, stop - start);
    auto before = [&](Id at) {
      Id a = train.rows.words[at - 1];
      return std::pair{a, a ? train.rows.words[at - 2] : 0u};
    };
    return Span(std::ranges::equal_range(
        options, std::pair{words[j - 1], words[j - 2]}, {}, before));
  }

  Counts measure(Span suffix, const Branch &x, const Pages &excluded) const {
    if (!x.k || x.k == 6)
      return {};
    require(x.k < 6 && x.evidence < 4 && x.alternate != x.words[x.k],
            "Wrong partial agreement");
    std::vector<Id> extended(suffix.begin(), suffix.end());
    std::copy_n(x.words.begin(), x.k, std::back_inserter(extended));
    require(std::ranges::all_of(
                extended,
                [&](Id word) { return word && word < train.letters.size(); }),
            "Initial agreement must contain ordinary training words");
    size_t pivot = 2;
    Span candidates = triple(extended, pivot);
    for (size_t j = 3; j < extended.size(); ++j) {
      auto places = triple(extended, j);
      if (places.size() < candidates.size()) {
        pivot = j;
        candidates = places;
      }
    }
    auto data = train.rows.words.view();
    Counts c;
    for (Id site : candidates) {
      if (site < pivot)
        continue;
      size_t a = site - pivot, stop = a + extended.size();
      if (stop >= data.size() ||
          !std::equal(extended.begin(), extended.end(), data.begin() + a))
        continue;
      Id at = Id(a + suffix.size() - 1);
      bool outside = !excluded.contains(train.pages[train.rows.row_at(at)]);
      ++c.n;
      c.outside += outside;
      if (data[stop] == x.alternate) {
        ++c.alternate;
        c.other_alternate += outside;
      } else if (data[stop] == x.words[x.k]) {
        ++c.keep;
        c.different += outside;
        if (after(data, at) == x.words) {
          ++c.complete;
          c.other_complete += outside;
        }
      }
    }
    require(c.other_alternate &&
                (x.evidence == 3 || bool(c.keep) == (x.evidence < 2)) &&
                !(x.evidence == 0 && c.keep == c.different),
            "Invalid support");
    return c;
  }

  void scan(const Path &source, const Path &dest) const {
    File<Request> old(source);
    Binary output(dest);
    size_t p = 0, partial = 0, visits = 0;
    for (const auto &q : old.view()) {
      size_t a = prompts.starts[q.row];
      require(q.number == a + q.cut - q.row - 3 && q.w >= 3 && q.w <= q.cut &&
                  a + q.cut < prompts.starts[q.row + 1],
              "Invalid visible positions");
      Span suffix = prompts.words.view().subspan(a + q.cut - q.w, q.w);
      while (p < ties.size() && ties[p] < q.number)
        p += size_t(ties[p + 1]) + 2;
      require(p + 2 <= ties.size() && ties[p] == q.number &&
                  p + 2 + ties[p + 1] <= ties.size(),
              "Missing retained sites");
      Pages excluded;
      auto pool = ties.view().subspan(p + 2, ties[p + 1]);
      for (Id k : pool)
        excluded.insert(train.pages[sites[k].row]);
      p += pool.size() + 2;
      Counts x = measure(suffix, q.pair, excluded);
      Counts y = measure(suffix, q.prefix, excluded);
      output.add(Record{q.number, x, y});
      partial += bool(x.n) + bool(y.n);
      visits += size_t(x.n) + y.n;
    }
    output.close();
    std::cout << old.size() << " cuts " << partial << " partial agreements "
              << visits << " surviving sites\n";
  }
};
} // namespace witnesses

int main(int argc, char **argv) try {
  prose::require(argc == 6,
                 "Expected root, split, sites, prior table and destination");
  witnesses::Corpus c({argv[1], argv[2]}, argv[3]);
  c.scan(argv[4], argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
