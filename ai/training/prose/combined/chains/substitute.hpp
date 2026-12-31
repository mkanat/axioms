// Examine only passages matched in full. Replacing any one decision that
// gives the same committed words preserves the opening of every later one.
#pragma once
#include "revision.hpp"
#include <set>

namespace chains {
inline Id cycle(Span row, Id cut, Id h) {
  auto next = row.begin() + cut + 1;
  for (Id d = horizon; d < h && d <= cut + 1; ++d)
    if (std::equal(next, next + h, next - d))
      return d;
  return 0;
}

struct Replacements {
  Id history = 0, literal = 0, first = 0, second = 0;
  void take(Id turn, Id source, bool change_history, bool change_literal) {
    if (!turn)
      first = source;
    if (turn == 1)
      second = source;
    if (change_history) {
      history |= 1u << turn;
    }
    if (change_literal)
      literal |= 1u << turn;
  }
};

struct OriginCount {
  Id total = 0, clear = 0, letters = 0, link = 0, inside = 0, ended = 0;
  void add(const Observation &o, Id h, bool stopped) {
    ++total;
    clear += o.clear;
    letters += o.spelling.other > o.cut + h;
    link += o.gaps.boundary;
    inside += o.gaps.pair <= h;
    ended += stopped;
  }
  static void columns(std::ostream &out) {
    out << "\thits\tclear\talphabetic\tnew_join\tnew_pair\tcomplete";
  }
  void show(std::ostream &out) const {
    for (auto n : {total, clear, letters, link, inside, ended})
      out << '\t' << n;
  }
};

struct Need : OriginCount {
  Id articles = 0, page = missing, disjoint = 0, limit = 0;
  Id multiple = 0, every = 0, several = 0, vs_one = 0;
  void observe(const Observation &o, Id h, Id step, Id history, Id literal,
               Id sources, bool ended) {
    add(o, h, ended);
    if (page != o.page)
      ++articles;
    page = o.page;
    if (o.number >= limit) {
      limit = o.number + h;
      ++disjoint;
    }
    multiple += history > 1;
    every += history == h / step;
    several += std::popcount(sources) > 1;
    vs_one += literal > 1;
  }
};

struct PairKind {
  Id hits = 0, spelling = 0, vocabulary = 0, both = 0, clear = 0;
  Id articles = 0, last = missing, disjoint = 0, limit = 0;
  std::set<PairKey> pairs;
  void add(const Observation &o, Id h, Span row, Id p, Id known,
           std::span<const uint8_t> alpha) {
    Id a = row[p - 1], b = row[p];
    bool words = alpha[a] && alpha[b], familiar = a < known && b < known;
    ++hits;
    spelling += words;
    vocabulary += familiar;
    if (!words || !familiar)
      return;
    ++both;
    clear += o.clear;
    pairs.insert((PairKey(a) << 32) + b);
    articles += o.page != last;
    last = o.page;
    if (o.number >= limit) {
      ++disjoint;
      limit = o.number + h;
    }
  }
};

struct Substitution {
  // Compact counts for actual successful passages with no overlapping copy.
  std::map<std::array<Id, 3>, Id> cycles;
  std::map<std::array<Id, 5>, OriginCount> pairs;
  std::map<std::array<Id, 4>, Id> links;
  std::array<std::array<Need, targets.size()>, 4> turns{};
  std::array<std::array<std::array<PairKind, 2>, targets.size()>, 4> kinds{};
  Id known;
  std::span<const uint8_t> alpha;
  std::ofstream examples;
  Substitution(Path out, Id training, std::span<const uint8_t> letters)
      : known(training), alpha(letters), examples(dest(out, "cases")) {
    examples << "number\tvoice\tfirst\tsecond\thistory\tone\tnew_join\tnew_"
                "pair\tclear\tletters\n";
  }
  void witness(Span row, const Observation &o, Id j, Id which,
               const std::vector<Runs> &runs, const Revision &revision) {
    Id s = step(j), v = j / 2 % 2, h = targets[which];
    auto &records = v ? revision.column : revision.whole;
    Id hj = mode(article, v, j % 2), lj = mode(one, v, j % 2);
    Id changes = 0, alternatives = 0, sources = 0;
    Replacements both;
    for (Id k = 0; k < h; k += s) {
      const auto &r = runs[o.cut + k];
      if (r[j].real < s)
        throw std::runtime_error("Inconsistent chain");
      auto source = records[o.number + k];
      if (source >= combined::options)
        throw std::runtime_error("Unknown source");
      bool article_misses = r[hj].real < s, literal_misses = r[lj].real < s;
      changes += article_misses;
      alternatives += literal_misses;
      if (article_misses)
        sources |= 1u << source;
      if (k < 12 && s == 6)
        both.take(k / s, source, article_misses, literal_misses);
    }
    if (!changes || !alternatives)
      throw std::runtime_error("Expected at least one different placement");
    bool stopped = runs[o.cut][j].reason == exact;
    turns[j % 4][which].observe(o, h, s, changes, alternatives, sources,
                                stopped);
    auto placement = [&](Id position, bool boundary) {
      Id off = (position - 1) % s;
      auto source = records[o.number + position - 1 - off];
      ++links[{j, h, boundary ? 0 : off + 1, source}];
      kinds[j % 4][which][boundary].add(o, h, row, o.cut + position, known,
                                        alpha);
    };
    if (o.gaps.boundary)
      placement(1, true);
    if (o.gaps.pair <= h)
      placement(o.gaps.pair, false);
    if (h != 12 || s != 6)
      return;
    pairs[{v, both.first, both.second, both.history, both.literal}].add(
        o, h, stopped);
    examples << o.number << '\t' << voices[v] << '\t'
             << combined::labels[both.first] << '\t'
             << combined::labels[both.second] << '\t' << both.history << '\t'
             << both.literal << '\t' << o.gaps.boundary << '\t'
             << (o.gaps.pair <= h ? o.gaps.pair : 0) << '\t' << o.clear << '\t'
             << (o.spelling.other > o.cut + h) << '\n';
  }
  void accept(Span row, const Observation &o, const std::vector<Runs> &runs,
              const Revision &revision, Id total) {
    Id seen = o.source.length();
    for (Id j = 0; j < total; ++j) {
      auto r = runs[o.cut][j];
      if (r.real < horizon || r.real <= seen)
        continue;
      Id d = cycle(row, o.cut, r.real);
      if (j / 4 == article && (!d || r.reason == exact))
        throw std::runtime_error("Unexpected direct article construction");
      ++cycles[{j, 0, d}];
      for (Id t = 3; t < targets.size() && targets[t] <= r.real; ++t) {
        Id h = targets[t];
        if (h <= seen)
          continue;
        Id period = cycle(row, o.cut, h);
        ++cycles[{j, h, period}];
        if (!period && h >= 12 && j / 4 == unified)
          witness(row, o, j, t, runs, revision);
      }
    }
  }
  void publish(const Path &out) {
    examples.close();
    auto repeats = dest(out, "cycles"), steps = dest(out, "required"),
         both = dest(out, "twelve"), edges = dest(out, "links");
    repeats << "writer\th\tperiod\thits\n";
    for (auto &[key, n] : cycles) {
      auto [j, h, d] = key;
      repeats << title(j) << '\t' << h << '\t' << d << '\t' << n << '\n';
    }
    steps << "writer\th";
    OriginCount::columns(steps);
    steps << "\tarticles\tdisjoint\tmultiple\tevery\tseveral_sources\tmultiple_"
             "vs_one\n";
    auto kinds_table = dest(out, "adjacent");
    kinds_table << "writer\th\tlocation\thits\tletters\tknown\tboth\tclear_"
                   "both\tdistinct_both\tarticles_both\tdisjoint_both\n";
    for (Id side = 0; side < 4; ++side)
      for (Id t = 4; t < targets.size(); ++t) {
        auto &c = turns[side][t];
        steps << title(4 * unified + side) << '\t' << targets[t];
        c.show(steps);
        for (Id n :
             {c.articles, c.disjoint, c.multiple, c.every, c.several, c.vs_one})
          steps << '\t' << n;
        steps << '\n';
        for (Id k = 0; k < 2; ++k) {
          auto &p = kinds[side][t][k];
          require(p.hits == (k ? c.link : c.inside), "New pair count differs");
          kinds_table << title(4 * unified + side) << '\t' << targets[t] << '\t'
                      << (k ? "join" : "inside");
          for (Id value : {p.hits, p.spelling, p.vocabulary, p.both, p.clear,
                           Id(p.pairs.size()), p.articles, p.disjoint})
            kinds_table << '\t' << value;
          kinds_table << '\n';
        }
      }
    both << "voice\tfirst\tsecond\thistory\tone";
    OriginCount::columns(both);
    both << '\n';
    constexpr std::array changes{"neither", "first", "second", "both"};
    for (auto &[key, c] : pairs) {
      auto [v, a, b, h, l] = key;
      both << voices[v] << '\t' << combined::labels[a] << '\t'
           << combined::labels[b] << '\t' << changes[h] << '\t' << changes[l];
      c.show(both);
      both << '\n';
    }
    edges << "writer\th\tposition\tsource\thits\n";
    for (auto &[key, n] : links) {
      auto [j, h, where, source] = key;
      edges << title(j) << '\t' << h << '\t' << where << '\t'
            << combined::labels[source] << '\t' << n << '\n';
    }
  }
};
} // namespace chains
