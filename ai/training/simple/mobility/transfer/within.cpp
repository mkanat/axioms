// Competing assignments from a common article, then the same observations
// rearranged so the competitors are from different articles.
#include "signed.hpp"
#include <random>

using namespace movement;
namespace {
struct Use {
  Id page, offset, position, width, origin, z, band;
  auto row_order() const { return std::tuple{page, offset, position, width}; }
  auto group() const { return std::tuple{offset, width, band}; }
};
struct Contest {
  Use a, b;
};
struct Display {
  Contest item;
  Id kind, block;
};
struct Summary {
  Id occurrences = 0, distinct = 0, eligible = 0, legal = 0, retained = 0,
     matched = 0;
};
struct Questions {
  const Sources &source;
  const Rows &prompts;
  Words counts;
  std::vector<Phrase> origins;
  std::vector<Words> exercised;
  std::vector<Use> pool;
  std::vector<Contest> retained;
  std::vector<Display> final;
  std::array<Summary, 8> stats{};
  std::mt19937 generator{0x49534c45};
  std::mt19937 ordering{0x544f5049};
  std::mt19937 flipping{0x54455854};
  explicit Questions(const Sources &data, const Rows &eval)
      : source(data), prompts(eval), counts(data.letters.size()) {
    for (Id w : data.local.text)
      ++counts[w];
    for (Id w : data.other.text)
      ++counts[w];
  }
  static Id random_index(std::mt19937 &rng, Id n) {
    require(n > 0, "empty choice");
    Id limit = (Id(0) - n) % n;
    Id chosen;
    do {
      chosen = rng();
    } while (chosen < limit);
    return chosen % n;
  }
  static Id code(Id word, Id offset) { return word * 2 + (offset == 4); }
  bool seen(const Use &y, Id z) const {
    return std::ranges::binary_search(exercised[y.origin], code(z, y.offset));
  }
  bool allowed(const Use &a, const Use &b) const {
    if (a.group() != b.group() || a.origin == b.origin || a.z == b.z)
      return false;
    for (Id z : {a.z, b.z}) {
      if (contains(origins[a.origin], z) || contains(origins[b.origin], z))
        return false;
    }
    return !seen(a, b.z) && !seen(b, a.z);
  }
  void gather(const Lexicon &lex) {
    std::map<Phrase, Id> ids;
    for (auto &e : lex.links)
      if (!e.table && !ids.contains(e.y)) {
        ids[e.y] = origins.size();
        origins.push_back(e.y);
      }
    exercised.resize(origins.size());
    std::vector<Words> sites_by_y(origins.size());
    for (Id page = 0; page < prompts.pages(); ++page) {
      auto text = prompts.row(page);
      for (Id start = 0; start < text.size(); ++start) {
        for (Id width = 1; width <= 3 && start + width <= text.size();
             ++width) {
          Id w = text[start + width - 1];
          if (w >= counts.size() || !source.letters[w])
            break;
          auto it = ids.find(phrase(text.subspan(start, width)));
          if (it != ids.end())
            sites_by_y[it->second].push_back(prompts.starts[page] + start +
                                             width - 1);
        }
      }
    }
    Presence known(counts.size());
    for (Id y = 0; y < origins.size(); ++y) {
      if (sites_by_y[y].empty())
        continue;
      auto phrase_y = origins[y];
      Id width = trim(phrase_y).size();
      known.inspect(source, phrase_y, 1);
      auto &list = exercised[y];
      for (Id z : known.used)
        if (counts[z] >= 8 && source.letters[z]) {
          for (Id off : {0, 4})
            if (known.found(z, off))
              list.push_back(code(z, off));
        }
      std::ranges::sort(list);
      for (Id pos : sites_by_y[y]) {
        visit(prompts, pos, width, 1, [&](Id off, Id z) {
          if (z >= counts.size() || !source.letters[z] || counts[z] < 8)
            return;
          auto &s = stats[off];
          ++s.occurrences;
          if (known.found(z, off))
            return;
          ++s.distinct;
          known.add(z, off);
          pool.push_back({prompts.page(pos), off, pos, width, y, z,
                          Id(std::bit_width(counts[z]))});
        });
      }
    }
    std::ranges::sort(pool, {}, &Use::row_order);
  }
  void select() {
    for (Id i = 0; i < pool.size();) {
      Id end = i + 1;
      while (end < pool.size() && pool[end].page == pool[i].page &&
             pool[end].offset == pool[i].offset)
        ++end;
      Id different = 0;
      Contest chosen{};
      auto &s = stats[pool[i].offset];
      for (Id j = i; j < end; ++j) {
        auto &a = pool[j];
        for (Id k = j + 1; k < end; ++k) {
          auto &b = pool[k];
          if (a.group() != b.group() || b.position - a.position <= a.width)
            continue;
          ++s.eligible;
          if (!allowed(a, b))
            continue;
          ++s.legal;
          // Equal chance of retaining any one legal pair on this page.
          if (!random_index(generator, ++different))
            chosen = {a, b};
        }
      }
      if (different) {
        if (ordering() & 1U)
          std::swap(chosen.a, chosen.b);
        ++s.retained;
        retained.push_back(chosen);
      }
      i = end;
    }
  }
  void cross() {
    std::map<std::tuple<Id, Id, Id>, Words> buckets;
    for (Id i = 0; i < retained.size(); ++i) {
      auto &question = retained[i];
      buckets[question.a.group()].push_back(i);
      final.push_back({question, 0, 0});
    }
    Id block = 0;
    for (auto &[_, indices] : buckets) {
      for (Id k = indices.size(); k > 1; --k)
        std::swap(indices[k - 1], indices[random_index(ordering, k)]);
      for (Id k = 1; k < indices.size(); k += 2) {
        Id i = indices[k - 1], j = indices[k];
        auto &first = retained[i];
        auto &second = retained[j];
        require(first.a.page != second.a.page,
                "duplicated page within a matched block");
        if (!allowed(first.a, second.b) || !allowed(second.a, first.b))
          continue;
        ++block;
        final[i].block = final[j].block = block;
        final.push_back({{first.a, second.b}, 1, block});
        final.push_back({{second.a, first.b}, 1, block});
        stats[first.a.offset].matched += 2;
      }
    }
    for (Id k = final.size(); k > 1; --k)
      std::swap(final[k - 1], final[random_index(ordering, k)]);
  }
  void save(const Path &dir) {
    Output questions(dir / "questions"), solutions(dir / "solutions"),
        groups(dir / "groups");
    for (auto &[q, kind, block] : final) {
      auto &[a, b] = q;
      require(allowed(a, b) && !seen(a, a.z) && !seen(b, b.z),
              "unusable question");
      Id swap = flipping() & 1U;
      Pair options{a.z, b.z};
      if (swap)
        std::swap(options[0], options[1]);
      questions.add(
          Question{{origins[a.origin], origins[b.origin]}, options, a.offset});
      solutions.add(Solution{{a.position, b.position}, swap});
      groups.add(Pair{kind, block});
    }
    questions.close();
    solutions.close();
    groups.close();
    std::ofstream summary(dir / "counts.tsv");
    summary.exceptions(std::ios::badbit | std::ios::failbit);
    summary << "offset\toccurrences\tdistinct\teligible\tlegal\tretained\tmatch"
               "ed\n";
    for (Id o : {0, 4}) {
      auto &s = stats[o];
      summary << signed_distance(o) << '\t' << s.occurrences << '\t'
              << s.distinct << '\t' << s.eligible << '\t' << s.legal << '\t'
              << s.retained << '\t' << s.matched << '\n';
      std::cout << signed_distance(o) << ' ' << s.retained << " within, "
                << s.matched << " with matched comparison\n";
    }
    summary.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "expected indexes, prompts, edition and output");
  std::string side = argv[3];
  Sources data(argv[1], side);
  Lexicon lex(argv[1], side == "simple");
  Rows rows(argv[2]);
  Questions test(data, rows);
  test.gather(lex);
  test.select();
  test.cross();
  test.save(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
