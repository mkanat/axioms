// Persist all qualifying alignments for the same training sites as the
// unrestricted literal comparison. Do not read outcomes or overlap flags.
#include "find.hpp"
#include <future>
#include <iostream>

using namespace returns;

struct Scan {
  Text train, query;
  Spellings words;
  Earlier index;
  File<Literal> choices;
  File<Id> sites;
  std::vector<Wide> offsets;
  explicit Scan(Source s, const std::string &kind)
      : train(s.index()), query(s.target()), words(s), index(s),
        choices(s.table("literal", kind)),
        sites(s.table("literal", kind + ".witnesses")) {
    require(choices.size() == query.tokens() &&
                (train.words.size() + 63) / 64 == index.bits.size(),
            "Length mismatch");
    Wide n = 0;
    for (Id r = 0; r < query.rows(); ++r) {
      offsets.push_back(n);
      for (Id i = query.starts[r] - r - 2; i < query.starts[r + 1] - r - 3; ++i)
        n += choices[i].count();
    }
    offsets.push_back(n);
    require(n == sites.size(), "Wrong witness count");
  }

  Wide range(Id first, Id last, const Path &output) const {
    Binary saved(output);
    Find find{train.words.view(), words, index};
    Openings open;
    Wide at = offsets[first], pairs = 0;
    for (Id r = first; r < last; ++r) {
      open.clear();
      auto line = query.row(r);
      for (Id cut = 1; cut <= line.size(); ++cut) {
        Id i = query.starts[r] + cut - r - 3;
        auto prefix = line.first(cut);
        open.add(prefix, words);
        auto d = choices[i];
        Id n = d.count();
        if (!n || open.empty() || d.width >= cut) {
          at += n;
          continue;
        }
        Prompt q{i, r, cut, prefix};
        for (Id k = 0; k < n; ++k) {
          Id p = sites[at++];
          if (p < d.width + 1 || p + 1 >= train.words.size())
            throw std::runtime_error("Invalid origin");
          find.pairs(q, open, d.width, p, [&](const Pair &a) {
            saved.add(a);
            ++pairs;
          });
        }
      }
    }
    require(at == offsets[last], "Wrong row boundary");
    saved.close();
    return pairs;
  }
};

int main(int argc, char **argv) try {
  require(argc == 6,
          "Expected base, split, literal rule, output folder, threads");
  Scan work({argv[1], argv[2]}, argv[3]);
  Id jobs = std::stoul(argv[5]);
  require(jobs > 0 && jobs <= 8, "Invalid worker count");
  std::vector<std::future<Wide>> all;
  auto start = [&](Id j) -> Id { return Wide(work.query.rows()) * j / jobs; };
  for (Id j = 0; j < jobs; ++j) {
    all.push_back(std::async(std::launch::async, [&, j]() {
      return work.range(start(j), start(j + 1),
                        Path(argv[4]) / std::to_string(j));
    }));
  }
  Wide total = 0;
  for (auto &r : all)
    total += r.get();
  std::cout << work.query.tokens() << " openings, " << work.sites.size()
            << " witnesses, " << total << " pairs\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
