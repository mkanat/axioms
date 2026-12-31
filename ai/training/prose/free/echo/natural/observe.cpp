// Collect the requested M(G,G) cells in one forward pass over training.
// Only proposed intervals are provided. The author's outcomes are separate.
#include "../../../position.hpp"
#include <iostream>
#include <unordered_map>
#include <vector>

namespace {
using namespace prose;

struct Hash {
  size_t operator()(Span s) const {
    size_t h = 0;
    for (Id x : s)
      h = h * 0x9e3779b185ebca87ULL + x;
    return h ^ (h >> 32);
  }
};
struct Equal {
  bool operator()(Span a, Span b) const { return std::ranges::equal(a, b); }
};
template <class T> using Index = std::unordered_map<Span, T, Hash, Equal>;

struct Sites {
  Id count{}, first{}, last{}, recent{}, observed{}, wanted{};

  // At p the old occurrence at last is distance p-last away. The others
  // have aged by the same amount. Only bits 1..31 in this paragraph count.
  Id add(Id p, Id begin) {
    if (!count++)
      first = p;
    Id d = p - last;
    recent = last < begin || d > 31 ? 0 : (recent | 1u) << d;
    last = p;
    observed |= recent;
    return recent;
  }
};

struct Six : Sites {
  Id three{}, five{}, varied{};

  // Keep every disjoint triple return through distance 31 for the companion
  // writer. The partial-question flags here require room to finish the six.
  void prefixes(Span words, Id p, Id end, Id row, Binary &sites) {
    for (Id d = 1; d <= 31 && end - p >= d + 3; ++d) {
      if (words[p] != words[p + d] || words[p + 1] != words[p + d + 1] ||
          words[p + 2] != words[p + d + 2])
        continue;
      if (d >= 6)
        sites.add(std::array<Id, 3>{p, d, row});
      if (end - p < d + 6)
        continue;
      three |= 1u << d;
      if (words[p + 3] == words[p + d + 3] && words[p + 4] == words[p + d + 4])
        five |= 1u << d;
    }
  }
};

struct Answer {
  Id count, first, distances, left, right, exact, intact, three, five, varied;
};
static_assert(sizeof(Answer) == 10 * sizeof(Id));

struct Questions {
  Index<Sites> triples;
  Index<Six> sixes;
  Index<Id> intact;
  Index<std::array<Id, 32>> witnesses;

  // A cheap negative check only. Every candidate must still match all IDs.
  static constexpr size_t buckets = 1u << 22;
  std::vector<uint8_t> possible = std::vector<uint8_t>(buckets);
  size_t bucket(Span s) const { return Hash{}(s) & (buckets - 1); }

  void ask(Span span) {
    Span g = span.first(6), a = g.first(3), b = g.last(3);
    require(std::ranges::equal(g, span.last(6)) &&
                std::ranges::find(span, 0u) == span.end(),
            "Expected a real proposed repeat");
    triples[a].wanted = 1;
    triples.try_emplace(b);
    possible[bucket(a)] = possible[bucket(b)] = 1;
    sixes[g].wanted |= 1u << (span.size() - 6);
    intact.try_emplace(span);
  }

  void scan(const Text &train, Binary &sites) {
    auto words = train.words.view();
    madvise(const_cast<Id *>(words.data()), words.size_bytes(),
            MADV_SEQUENTIAL);
    for (Id r = 0; r < train.rows(); ++r) {
      if (r && r % 4'000'000 == 0)
        std::cerr << r << " / " << train.rows() << " training paragraphs\n";
      Id begin = train.starts[r], end = train.starts[r + 1] - 1;
      for (Id p = begin; p + 3 <= end; ++p) {
        Span a = words.subspan(p, 3);
        if (!possible[bucket(a)])
          continue;
        auto i = triples.find(a);
        if (i == triples.end())
          continue;
        i->second.add(p, begin);
        if (!i->second.wanted || end - p < 6)
          continue;
        Span g = words.subspan(p, 6);
        auto j = sixes.find(g);
        if (j == sixes.end())
          continue;
        Six &s = j->second;
        s.prefixes(words, p, end, r, sites);
        Id here = s.add(p, begin) & s.wanted;
        while (here) {
          Id d = std::countr_zero(here);
          auto &first = witnesses[j->first][d];
          if (!first)
            first = p - d;
          else if (d > 6 && !(s.varied & (1u << d)) &&
                   !std::ranges::equal(words.subspan(first + 6, d - 6),
                                       words.subspan(p - d + 6, d - 6)))
            s.varied |= 1u << d;
          auto k = intact.find(words.subspan(p - d, d + 6));
          if (k != intact.end() && !k->second)
            k->second = p - d;
          here &= here - 1;
        }
      }
    }
  }

  Answer answer(Span span) const {
    Span g = span.first(6);
    auto &s = sixes.at(g);
    Id d = span.size() - 6;
    Id exact = s.observed & (1u << d) ? witnesses.at(g)[d] : 0;
    return {s.count,
            s.first,
            s.observed,
            triples.at(g.first(3)).observed,
            triples.at(g.last(3)).observed,
            exact,
            intact.at(span),
            (s.three >> d) & 1u,
            (s.five >> d) & 1u,
            (s.varied >> d) & 1u};
  }
};

// These spans point into the immutable questions file throughout the search.
template <class F> void each(Span data, F visit) {
  while (!data.empty()) {
    Id n = data[0];
    require(n >= 7 && n <= 36 && data.size() > n, "Invalid repeat interval");
    visit(data.subspan(1, n));
    data = data.subspan(n + 1);
  }
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 5,
                 "Expected training index, questions, answers, sites");
  prose::File<prose::Id> input(argv[2]);
  Questions q;
  each(input.view(), [&](prose::Span s) { q.ask(s); });
  prose::Binary sites(argv[4]);
  q.scan(prose::Text(argv[1]), sites);
  sites.close();
  prose::Binary out(argv[3]);
  each(input.view(), [&](prose::Span s) { out.add(q.answer(s)); });
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
