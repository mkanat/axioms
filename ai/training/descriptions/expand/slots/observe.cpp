// For each short-row Collection requested, observe positions before
// and after an earlier connector. The future of a new article is unavailable.
#include "../aligned.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace expand;

constexpr Id letters = 4, kinds = 4, right = 2, forms = 3;
constexpr Id cells = kinds * forms;
constexpr Id tests = 5, widths = 2;
using Counts = std::array<Id, cells>;
using Key = std::array<Id, letters>;
using Table = std::array<std::array<Counts, tests>, widths>;
enum Origin { head, last, anywhere, prose_start, joint };

struct Common {
  std::array<Counts, widths> totals{};
  std::array<std::array<Id, kinds>, kinds> later{};
};
struct Evidence {
  Id width = 0, offset = 0;
  Counts answers{};
};
struct Result {
  Id number;
  std::array<std::array<Evidence, tests>, widths> evidence{};
};
static_assert(sizeof(Common) == (2 * cells + kinds * kinds) * 4);
static_assert(sizeof(Result) == (1 + widths * tests * (2 + cells)) * 4);

struct Hash {
  size_t operator()(const Key &key) const {
    size_t result = 0;
    for (auto v : key)
      result = result * 1000003U + v;
    return result;
  }
};

Key term(Span text) {
  Key key{};
  std::ranges::copy(text, key.begin());
  return key;
}

struct Reading {
  Id support = 0, different = 0;
  auto rank(Id w) const { return std::tuple{w, kinds - different, support}; }
};

Reading count(const Counts &a) {
  Reading r;
  for (Id i = 0; i < kinds; ++i) {
    Id n = 0;
    for (Id j = 0; j < forms; ++j)
      n += a[forms * i + j];
    r.support += n;
    r.different += n > 0;
  }
  return r;
}

class Study {
  std::array<Id, kinds> primary{};
  std::array<Id, right> secondary{};
  std::unordered_map<Key, Table, Hash> terms;
  Common basic;
  Id first(Id v) const {
    return std::ranges::find(primary, v) - primary.begin();
  }
  void add(Span words, Origin axis, Id answer, bool fixed) {
    auto pos = terms.find(term(words));
    if (pos == terms.end())
      return;
    ++pos->second[0][axis][answer];
    if (fixed)
      ++pos->second[1][axis][answer];
  }
  void observe(Span d, Span line) {
    for (Id j = 1; j < line.size() && j <= 24; ++j) {
      Id start = first(line[j]);
      if (start == kinds)
        continue;
      std::array<bool, kinds> seen{};
      for (Id a = j + 1; a <= j + 32 && a < line.size(); ++a) {
        Id t = first(line[a]);
        if (t < kinds && !seen[t]) {
          seen[t] = true;
          ++basic.later[start][t];
        }
      }
      Id ad = 0;
      if (j + 1 < line.size()) {
        auto place = std::ranges::find(secondary, line[j + 1]);
        if (place != secondary.end())
          ad = 1 + Id(place - secondary.begin());
      }
      Span z = line.subspan(j + 1 + (ad > 0));
      Id answer = start * forms + ad;
      bool two = j == 2;
      ++basic.totals[0][answer];
      if (two)
        ++basic.totals[1][answer];
      for (Id w = 1; w <= letters; ++w) {
        if (w <= d.size()) {
          add(d.first(w), head, answer, two);
          add(d.last(w), last, answer, two);
          if (w <= z.size() && same(d.first(w), z.first(w)))
            add(d.first(w), joint, answer, two);
        }
        if (w <= z.size())
          add(z.first(w), prose_start, answer, two);
      }
      // Within the short row, repeated occurrences have separate positions.
      for (Id at = 0; at < d.size(); ++at) {
        Key key{};
        for (Id w = 1; w <= letters && at + w <= d.size(); ++w) {
          key[w - 1] = d[at + w - 1];
          auto it = terms.find(key);
          // All shorter prefixes of requested Collections are in the map.
          if (it == terms.end())
            break;
          ++it->second[0][anywhere][answer];
          if (two)
            ++it->second[1][anywhere][answer];
        }
      }
      return;
    }
  }

  void pick(Result &result, Span d, Id offset, Id width, Origin mode) const {
    const auto &a = terms.at(term(d.subspan(offset, width)));
    for (Id subset = 0; subset < widths; ++subset) {
      auto &chosen = result.evidence[subset][mode];
      auto totals = count(a[subset][mode]);
      if (totals.support < 3)
        continue;
      if (totals.rank(width) > count(chosen.answers).rank(chosen.width))
        chosen = {width, offset, a[subset][mode]};
    }
  }

  Result reply(const Request &q) const {
    Result out{q.number};
    Span d = q.description;
    for (Id subset = 0; subset < widths; ++subset)
      for (auto &e : out.evidence[subset])
        e.answers = basic.totals[subset];
    for (Id w = 1; w <= letters && w <= d.size(); ++w) {
      for (auto axis : {head, prose_start, joint})
        pick(out, d, 0, w, axis);
      pick(out, d, d.size() - w, w, last);
      for (Id at = 0; at + w <= d.size(); ++at)
        pick(out, d, at, w, anywhere);
    }
    return out;
  }

public:
  explicit Study(Path choices) {
    std::ifstream in(choices);
    for (auto &v : primary)
      require(bool(in >> v) && v, "Missing first column");
    for (auto &v : secondary)
      require(bool(in >> v) && v, "Missing second column");
  }
  void request(Path input) {
    std::ifstream stream(input);
    require(bool(stream), "Missing prompts");
    Request q;
    while (read(stream, q)) {
      Span d = q.description;
      for (Id k = 0; k < d.size(); ++k)
        for (Id w = 1; w <= letters && k + w <= d.size(); ++w)
          terms.try_emplace(term(d.subspan(k, w)));
    }
    std::cout << terms.size() << " requested Collections" << std::endl;
  }
  void train(Path index) {
    Text descriptions(index / "short"), intros(index / "source");
    require(descriptions.rows() == intros.rows(), "Unpaired articles");
    for (Id i = 0; i < descriptions.rows(); ++i) {
      if (descriptions.starts[i + 1] == descriptions.starts[i] + 1 ||
          intros.starts[i + 1] == intros.starts[i] + 1)
        continue;
      observe(descriptions.row(i), intros.row(i));
    }
    for (auto &total : basic.totals)
      std::cout << count(total).support << " observations" << std::endl;
  }
  void write(Path input, Path destination) const {
    std::ifstream source(input);
    require(bool(source), "Missing prompts");
    prose::Binary out(destination);
    out.add(basic);
    Request q;
    while (read(source, q))
      out.add(reply(q));
    out.close();
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::invalid_argument(
        "Expected index, candidate IDs, prompts and output");
  Study study(argv[2]);
  study.request(argv[3]);
  study.train(argv[1]);
  study.write(argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
