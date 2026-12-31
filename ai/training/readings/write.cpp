// Construct +1 in turn for each use before any assignment is judged.
// The same withheld columns disappear in ALL four windows. Only training
// words actually witnessed at +1 after W can be proposed.
#include "compare.hpp"
#include <bit>
#include <unordered_map>

enum Plan {
  pool,
  solo,
  run,
  focused,
  joint,
  reciprocal,
  combined,
  tied,
  plans
};
constexpr std::array<const char *, plans> kinds = {
    "pool",  "solo",       "run",      "focused",
    "joint", "reciprocal", "combined", "tied"};
constexpr int limit = 10;

// Counts for one possible continuation of one use. Keep all alignments and
// separately those with the longest unbroken literal surroundings of +1.
struct Evidence {
  int longest = -1;
  Word own = 0, common[uses] = {};
  Word rows = 0, mine = 0, both[uses] = {};
  void add(int span, bool witness, Word companions) {
    if (witness)
      ++own;
    if (span > longest) {
      longest = span;
      rows = mine = 0;
      std::fill_n(both, uses, 0);
    }
    if (span == longest) {
      ++rows;
      mine += witness;
    }
    while (companions) {
      int j = std::countr_zero(companions);
      ++common[j];
      if (span == longest)
        ++both[j];
      companions &= companions - 1;
    }
  }
};

using Rank = std::array<Word, 7>;
struct Candidate {
  Word word = 0, count = 0;
  Evidence state[2][uses];
  Rank rank(int view, int i, Plan method, int j) const {
    const auto &e = state[view][i];
    Word length = e.longest;
    // Larger counts first. Resolve final ties by the first training ID.
    Word id = UINT32_MAX - word;
    switch (method) {
    case pool:
      return {count, id};
    case solo:
      return {e.own, count, id};
    case run:
      return {length, e.rows, count, id};
    case focused:
      return {length, e.mine, e.rows, e.own, count, id};
    case joint:
      return {e.common[j], e.own, count, id};
    case reciprocal:
      return {std::min(e.own, state[view][j].own), e.own, count, id};
    case combined:
      return {length, e.both[j], e.mine, e.rows, e.own, count, id};
    case tied:
      return {length, e.mine, e.rows, e.own, state[view][j].own, count, id};
    default:
      throw std::runtime_error("Unknown construction");
    }
  }
};

struct Alignment {
  Columns c;
  View view;
  Alignment(const Panel &q, View v) : c(q, v), view(v) {}
  void add(Evidence *counts, const Row &r) const {
    Mask m = c.read(r);
    Word mine = part(m, shared), distinct = part(m, near);
    int n[uses] = {};
    auto step = [&](Word mask, int d) {
      mask &= c.identical[radius + d][r.at(d)];
      for (Word k = mask; k; k &= k - 1)
        ++n[std::countr_zero(k)];
      return mask;
    };
    Word mask = 15;
    for (int k = 1; mask && k <= radius; ++k)
      mask = step(mask, -k);
    if (view == View::hole) {
      mask = 15;
      for (int k = 2; mask && k <= radius; ++k)
        mask = step(mask, k);
    }
    for (int i = 0; i < uses; ++i) {
      Word b = 1u << i, others = distinct & b ? distinct ^ b : 0;
      counts[i].add(n[i], mine & b, others);
    }
  }
};

void predict(Word q, const Panel &panel, Stream &source, std::ostream &out) {
  std::array<Alignment, 2> align = {Alignment(panel, View::left),
                                    Alignment(panel, View::hole)};
  std::unordered_map<Word, Candidate> vocab;
  source.each_panel(panel[0][radius].frequency, [&](const Row &r) {
    if (!r.next)
      return;
    auto &x = vocab[r.next];
    x.word = r.next;
    ++x.count;
    for (int v = 0; v < 2; ++v)
      align[v].add(x.state[v], r);
  });
  // Evaluate every partner. No chosen or true partner is supplied here.
  std::vector<std::pair<Rank, Word>> ranked(vocab.size());
  for (int v = 0; v < 2; ++v)
    for (int i = 0; i < uses; ++i)
      for (int method = 0; method < plans; ++method)
        for (int j = (method < joint ? -1 : 0); j < (method < joint ? 0 : uses);
             ++j) {
          if (j == i)
            continue;
          auto k = ranked.begin();
          for (auto &entry : vocab)
            *k++ = {entry.second.rank(v, i, Plan(method), j), entry.first};
          auto end = ranked.begin() + std::min<size_t>(ranked.size(), limit);
          std::partial_sort(ranked.begin(), end, ranked.end(),
                            std::greater<>());
          out << q << ' ' << (v ? "hole" : "left") << ' ' << i << ' '
              << kinds[method] << ' ' << j;
          for (k = ranked.begin(); k != end; ++k)
            out << ' ' << k->second;
          out << '\n';
        }
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected batch and number of shards");
  std::string path = argv[1];
  auto queries = load(path);
  Stream source(path, std::stoi(argv[2]));
  std::ofstream out(path + ".next");
  for (Word i = 0; i < queries.size(); ++i)
    predict(i, queries[i], source, out);
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete predictions");
}
