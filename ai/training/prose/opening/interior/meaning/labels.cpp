// Join external outcome labels only after the text-only comparison.
#include "../../../returns/shorter/labels.hpp"
#include "format.hpp"
#include <cstring>

namespace meaning {
struct Input {
  File<Id> data;
  size_t pos = 0;
  explicit Input(const Path &path) : data(path) {}
  template <class T> T take() {
    static_assert(std::is_trivially_copyable_v<T> && sizeof(T) % 4 == 0);
    auto v = data.view();
    require(pos + sizeof(T) / 4 <= v.size(), "Truncated alignment");
    T value;
    std::memcpy(&value, v.data() + pos, sizeof(T));
    pos += sizeof(T) / 4;
    return value;
  }
};

constexpr Id verified = 1, clear = 2, first = 4;
struct Question {
  Id number, row, position, page, word, width, key, flags, n;
};
struct Reference {
  Offer score;
  Id row, page, key, width, same;
};
static_assert(sizeof(Question) == 36 && sizeof(Reference) == 60);

struct Scorer {
  Text train, target;
  File<opening::Site> sites;
  File<Id> pages, source, overlap;
  references::Labels authors, donors;
  references::Titles titles;
  Input input;
  Binary out;
  size_t intervals = 0, centers = 0, offers = 0, linked = 0, single = 0;

  Scorer(Source corpus, const Path &folder, const Path &prior, const Path &dest)
      : train(corpus.index()), target(corpus.target()), sites(folder / "sites"),
        pages(corpus.target() / "pages"),
        source(corpus.dir() / "train" / "pages"),
        overlap(corpus.table("overlap", "rows")),
        authors(corpus.root / "links" / corpus.split, target),
        donors(corpus.root / "links" / "train", train),
        titles(corpus.root / "links" /
               (corpus.split == "dev" ? "dev.targets" : "targets")),
        input(prior), out(dest) {}

  void assign(const Interval &q, const Slot &x, references::Link a) {
    Id page = pages[q.row], flags = titles.exact(a.key) ? verified : 0;
    if (!overlap[2 * q.row] && !overlap[2 * q.row + 1])
      flags |= clear;
    if (!q.row || pages[q.row - 1] != page)
      flags |= first;
    out.add(Question{q.number, q.row, x.position, page, x.word, a.width(),
                     a.key, flags, x.n});
    ++centers;
    single += a.width() == 1;
    offers += x.n;
    Id previous = missing;
    references::Links labels;
    for (Id i = 0; i < x.n; ++i) {
      auto v = input.take<Offer>();
      auto site = sites[v.site];
      Id end = train.starts[site.row] + site.cut - q.trim;
      require(v.at >= train.starts[site.row] && v.at < end &&
                  train.words[v.at] == x.word && v.near <= v.forward &&
                  v.near_back <= v.backward,
              "Invalid donor");
      if (previous != site.row) {
        previous = site.row;
        labels = donors.read(site.row);
      }
      auto b = references::at(labels, v.at);
      if (b.end > end)
        b = {};
      bool same = b && std::ranges::equal(a.display(target.words.view()),
                                          b.display(train.words.view()));
      linked += bool(b);
      out.add(
          Reference{v, site.row, source[site.row], b.key, b.width(), Id(same)});
    }
  }
  void run() {
    while (input.pos < input.data.size()) {
      auto q = input.take<Interval>();
      ++intervals;
      Id begin = target.starts[q.row];
      auto line = authors.read(q.row);
      for (Id h = 0; h < q.slots; ++h) {
        auto x = input.take<Slot>();
        require(q.start <= x.position && x.position < q.end &&
                    x.word == target.words[begin + x.position],
                "Wrong prompt placement");
        auto a = references::at(line, begin + x.position);
        if (a && a.end <= begin + q.end)
          assign(q, x, a);
        else
          input.pos += size_t(x.n) * sizeof(Offer) / 4;
        require(input.pos <= input.data.size(), "Incomplete offers");
      }
    }
    out.close();
    std::cout << intervals << " intervals " << centers << " linked starts "
              << single << " singleton starts " << offers << " offers "
              << linked << " linked\n";
  }
};
} // namespace meaning
int main(int argc, char **argv) try {
  prose::require(argc == 6,
                 "Need corpus, split, opening tables, input and output");
  meaning::Scorer scorer({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  scorer.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
