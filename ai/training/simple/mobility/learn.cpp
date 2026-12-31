// Grow two-sided observations without using a page in its own ancestry.
#include "learn.hpp"

namespace placement {
using Sets = std::array<Hits, folds>;
struct Origin {
  Link pair;
  Id support;
};
struct Lexicon {
  std::string x, y;
  std::array<Variation, folds> evidence;
};
std::ofstream output(const Path &p) {
  std::ofstream f;
  f.exceptions(std::ios::failbit | std::ios::badbit);
  f.open(p);
  return f;
}

struct Build {
  const Corpus &c;
  Path dir;
  bool shuffle;
  Sets initial;
  std::ofstream origins, ancestry;

  Build(const Corpus &c, Path dest, bool random)
      : c(c), dir(std::move(dest)), shuffle(random),
        origins(output(dir / "origins.tsv")),
        ancestry(output(dir / "ancestry.tsv")) {}

  void dump(std::ostream &out, const Hit &h, bool seed) const {
    auto &k = h.candidate;
    out << spelling(c, k.x) << '\t' << spelling(c, k.y) << '\t' << h.page
        << '\t' << h.i - 1 << '\t' << h.j - 1 << '\t' << h.round << '\t'
        << h.side << '\t' << h.u << '\t' << h.v;
    if (h.side && seed) {
      auto a = h.seed(c);
      out << '\t' << spelling(c, a.x) << '\t' << spelling(c, a.y);
    }
    out << '\n';
  }

  // Each call reads the designated receiving residue only.
  Hits via(Id target, const Table &prior, Id round, Id withheld) {
    Anchors seeds(prior, shuffle);
    for (auto &[k, n] : seeds.support)
      origins << withheld << '\t' << round << '\t' << target << '\t'
              << spelling(c, k.x) << '\t' << spelling(c, k.y) << '\t' << n
              << '\n';
    Hits learned;
    for (Id i = target; i < c.rows.size(); i += folds)
      Finder(c, i).via(learned, seeds, round);
    // Retain every possible origin path here. Count one page only
    // even when several paths suffice.
    for (auto &h : learned) {
      ancestry << withheld << '\t';
      dump(ancestry, h, true);
    }
    unique(learned);
    return learned;
  }

  Hits grow(Id target) {
    Id a = (target + 1) % folds, b = (target + 2) % folds;
    Table direct;
    append(direct, c, initial[a]);
    append(direct, c, initial[b]);
    Hits result = via(target, direct, 2, target);
    for (auto [first, second] : {std::pair{a, b}, std::pair{b, a}}) {
      Table only;
      append(only, c, initial[first]);
      auto new_hits = via(second, only, 2, target);
      append(direct, c, new_hits);
    }
    auto later = via(target, direct, 3, target);
    result.insert(result.end(), later.begin(), later.end());
    unique(result);
    return result;
  }
  void run(bool recursive, Id skip) {
    size_t source = 0, target = 0;
    for (Id i = 0; i < c.rows.size(); ++i) {
      Finder(c, i).literal(initial[i % folds], skip);
      source += c.rows[i].en.size() - 2;
      target += c.rows[i].simple.size() - 2;
    }
    std::cout << c.rows.size() << " row pairs, " << source << " and " << target
              << " tokens, " << c.word.size() - 3 << " distinct spellings\n";
    Hits all;
    for (auto &h : initial) {
      unique(h);
      all.insert(all.end(), h.begin(), h.end());
    }
    std::cout << all.size() << " initial placements\n";
    if (recursive) {
      for (Id target = 0; target < folds; ++target) {
        auto learned = grow(target);
        std::cout << learned.size() << " later placements on set " << target
                  << '\n';
        all.insert(all.end(), learned.begin(), learned.end());
      }
    }
    origins.close();
    ancestry.close();
    for (auto &h : initial)
      Hits{}.swap(h);
    unique(all);
    publish(all, !skip);
  }

  void publish(const Hits &all, bool seed) {
    std::vector<Lexicon> entries;
    std::array<Id, folds> strong{}, weak{}, obs{};
    auto full = output(dir / "records.tsv");
    auto witnesses = output(dir / "witnesses.tsv");
    for (size_t l = 0; l < all.size();) {
      size_t r = l;
      auto &key = all[l].candidate;
      Lexicon item{spelling(c, key.x), spelling(c, key.y), {}};
      while (r < all.size() && all[r].candidate == key) {
        const auto &h = all[r++];
        dump(full, h, seed);
        ++obs.at(h.round - 1);
        for (Id k = h.round - 1; k < folds; ++k)
          item.evidence[k].add(c, h);
      }
      if (item.evidence.back().allowed(3))
        for (size_t j = l; j < r; ++j) {
          auto &h = all[j];
          witnesses << item.x << '\t' << item.y << '\t' << h.page << '\t'
                    << h.i - 1 << '\t' << h.j - 1 << '\t' << h.round << '\n';
        }
      if (item.evidence.back().count >= 2)
        entries.push_back(item);
      l = r;
    }
    witnesses.close();
    full.close();
    std::ranges::sort(entries, [](const Lexicon &a, const Lexicon &b) {
      return std::tie(a.x, a.y) < std::tie(b.x, b.y);
    });
    auto main = output(dir / "exchanges.tsv");
    auto loosen = output(dir / "weak.tsv");
    auto counts = output(dir / "observations.tsv");
    for (auto &entry : entries) {
      auto emit = [&](Id threshold, auto &file, auto &total) {
        for (Id k = 0; k < folds; ++k) {
          const auto &s = entry.evidence[k];
          if (s.allowed(threshold)) {
            file << entry.x << '\t' << entry.y << '\t' << k + 1 << '\t'
                 << s.count << '\n';
            ++total[k];
            return;
          }
        }
      };
      emit(2, loosen, weak);
      emit(3, main, strong);
      counts << entry.x << '\t' << entry.y;
      for (auto &s : entry.evidence)
        counts << '\t' << s.count << '\t' << s.x << '\t' << s.y;
      counts << '\n';
    }
    main.close();
    loosen.close();
    counts.close();
    for (Id k = 0; k < folds; ++k)
      std::cout << "Pass " << k + 1 << ", " << obs[k] << " new placements, "
                << strong[k] << " new correspondences, " << weak[k]
                << " new at two pages\n";
  }
};
} // namespace placement
int main(int argc, char **argv) try {
  using namespace placement;
  require(argc == 4, "Expected encoded data, output directory and method");
  Corpus corpus(argv[1]);
  std::string method = argv[3];
  require(method == "paired" || method == "swapped" || method == "skip1" ||
              method == "skip3" || method == "direct",
          "Bad method");
  Id skip = method == "skip1" ? 1 : method == "skip3" ? 3 : 0;
  Build build(corpus, argv[2], method == "swapped");
  build.run(method == "paired" || method == "swapped", skip);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
