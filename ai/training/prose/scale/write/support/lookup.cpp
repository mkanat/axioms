// Count exact placements before or after changing an alignment. In tied
// unchanged alignments also replay the votes with the retained articles first.
#include "../../../literal/catalog.hpp"
#include <iostream>
#include <memory>
#include <sstream>

namespace {
using namespace literal;
using check::Words;

void require(bool ok, const char *why) {
  if (!ok)
    throw std::runtime_error(why);
}

struct Sites {
  const Training &training;
  const live::Layout &table;
  // When all columns are common, the tree directly gives the count, even
  // for a terminal placement. Otherwise at most minimum-1 sites remain.
  struct Match {
    View posts;
    Id node;
    size_t examined;
  };
  Match find(View words) const {
    Id parent = 0;
    for (size_t d = 1; d <= words.size(); ++d) {
      Id x = words[words.size() - d], child = table.next(parent, x);
      if (!child)
        return {table.rest(parent, x), 0, d};
      parent = child;
    }
    return {table.sites(parent), parent, words.size()};
  }
  bool agrees(View words, size_t width, Id p) const {
    for (size_t d = width; d < words.size(); ++d)
      if (p < d || training.text[p - d] != words[words.size() - d - 1])
        return false;
    return true;
  }
  Id count(View words) const {
    bool end = !words.back();
    if (end)
      words = words.first(words.size() - 1);
    require(!words.empty() && std::ranges::find(words, 0u) == words.end(),
            "Invalid placement");
    auto m = find(words);
    if (m.node) {
      const auto &e = table.entries[m.node];
      return end ? e.ends : e.choice.sites;
    }
    Id n = 0;
    for (Id p : m.posts)
      if ((!end || !training.text[p + 1]) && agrees(words, m.examined, p))
        ++n;
    return n;
  }
};

struct Ages {
  // The shared literal reader numbers only articles containing prose.
  // Restore each source's original number before looking up its draw.
  std::vector<uint8_t> codes;
  Ages(const Path &base, const Path &groups, const Training &training) {
    Map<uint8_t> group(groups);
    auto folder = base / "prose" / "train";
    Map<Id> pages(folder / "pages");
    std::unique_ptr<Map<Id>> original;
    if (std::filesystem::exists(folder / "original"))
      original = std::make_unique<Map<Id>>(folder / "original");
    Id previous = UINT32_MAX;
    for (Id page : pages.data()) {
      if (page == previous)
        continue;
      previous = page;
      if (original) {
        require(page < original->n, "Missing source ordinal");
        page = original->base[page];
      }
      require(page < group.n && group.base[page] < 10, "Missing training draw");
      codes.push_back(group.base[page]);
    }
    require(codes.size() + 1 == training.pages.begin.size(),
            "Incorrect article map");
  }
  bool retained(Id code, Id article) const {
    Id group = codes.at(article);
    return group / 5 == code / 5 && group <= code;
  }
};

struct Counts {
  Id total = 0, prior = 0, first = UINT32_MAX, previous = UINT32_MAX;
  void add(Id p, bool old) {
    ++total;
    first = std::min(first, p);
    if (old) {
      ++prior;
      previous = std::min(previous, p);
    }
  }
};
struct Leader {
  Id n = 0, origin = UINT32_MAX;
  Words answer{};
  void offer(Id count, Id p, const Words &w) {
    if (count > n || (count == n && p < origin)) {
      n = count;
      origin = p;
      answer = w;
    }
  }
  void send() const {
    std::cout << ' ' << n;
    for (Id x : answer)
      std::cout << ' ' << x;
  }
};

struct Recount {
  Sites sites;
  Ages ages;
  void ties(View words, Id code, bool column) const {
    require(code < 10 && std::ranges::find(words, 0u) == words.end(),
            "Invalid alignment");
    auto m = sites.find(words);
    std::unordered_map<Words, Counts, ties::Spelling> votes;
    Id all = 0, old = 0;
    const auto &t = sites.training;
    for (Id p : m.posts) {
      if (!sites.agrees(words, m.examined, p))
        continue;
      bool retained = ages.retained(code, t.pages.at(p));
      ++all;
      old += retained;
      Words w{};
      Id current = p;
      for (Id &x : w) {
        x = t.text[++current];
        if (!x || column)
          break;
      }
      votes[w].add(p, retained);
    }
    require(old > 0 && all >= old, "Missing retained votes");
    Leader first, usual, reordered;
    for (const auto &[w, c] : votes) {
      first.offer(c.prior, c.previous, w);
      usual.offer(c.total, c.first, w);
      if (c.prior)
        reordered.offer(c.total, c.previous, w);
    }
    if (reordered.n < usual.n)
      reordered = usual;
    std::cout << old << ' ' << all;
    first.send();
    usual.send();
    reordered.send();
    std::cout << std::endl;
  }
};

} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected a training folder and group file");
  Path base(argv[1]);
  Training train(base / "links" / "index", base / "prose" / "train" / "pages");
  live::Catalog db(base / "prose" / "literal" / "catalog", train);
  Recount search{{train, db.table}, Ages(base, argv[2], train)};
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream input(line);
    char op;
    Id code = 0;
    require(bool(input >> op), "Missing command");
    if (op != 'N')
      require((op == 'W' || op == 'C') && bool(input >> code),
              "Invalid command");
    std::vector<Id> words;
    Id x;
    while (input >> x)
      words.push_back(x);
    require(input.eof() && !words.empty(), "Missing words");
    if (op == 'N')
      std::cout << search.sites.count(words) << std::endl;
    else
      search.ties(words, code, op == 'C');
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
