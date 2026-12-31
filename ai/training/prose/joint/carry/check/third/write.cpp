// Three disjoint article sets. Only the proposed position's prefix enters
// the B lookup. The answer itself is accessed in another process.
#include "../../../../position.hpp"
#include <deque>
#include <iostream>
#include <vector>

namespace {
using namespace prose;
struct Entry {
  Id a, alternative, signature, next, links;
};
struct Witness {
  Id origin, page, next;
};
struct Decision {
  Id target, a, x, y, d, k, article, source;
  Id fixed_x, fixed_y;
  Id eligible, moves, stays, later, moved_later, stayed_later;
  Id first_move, first_stay, displaced_move, displaced_stay;
};
static_assert(sizeof(Decision) == 20 * sizeof(Id));

struct Once {
  Id previous = missing;
  void count(Id page, Id &total) {
    if (previous != page) {
      ++total;
      previous = page;
    }
  }
};

struct Archive {
  // These spans end before the first B article.
  Span text, starts, pages;
  std::vector<Id> head;
  std::deque<Entry> keys;
  std::deque<Witness> links;
  Id peak = 0;
  Archive(Span words, Span boundaries, Span articles, unsigned bits)
      : text(words), starts(boundaries), pages(articles), head(1u << bits),
        keys(1), links(1) {}

  void size_guard() {
    uint64_t bytes = head.size() * sizeof(Id) + keys.size() * sizeof(Entry) +
                     links.size() * sizeof(Witness);
    if (bytes > 220ull * 1024 * 1024)
      throw std::runtime_error("Reference table too large");
    peak = std::max(peak, Id(bytes));
  }

  static bool equal(Span fixed, Span other, Id d) {
    return fixed[0] == other[0] &&
           std::equal(fixed.begin() + 2, fixed.begin() + d + 1,
                      other.begin() + 2) &&
           std::equal(fixed.begin() + d + 2, fixed.end(),
                      other.begin() + d + 2);
  }

  Entry *find(Span visible, Id d, Id k, Id insert) {
    uint64_t h = 17 * d + k;
    for (size_t j = 0; j < visible.size(); ++j)
      if (j != 1 && j != d + 1)
        h = (h ^ visible[j]) * 11400714819323198485ull;
    Id sig = (Id(h >> 32) & ~127u) | (k << 3) | d;
    auto &first = head[h & (head.size() - 1)];
    for (Id p = first; p; p = keys[p].next) {
      Entry &e = keys[p];
      if (e.signature == sig &&
          equal(visible, text.subspan(e.a - 1, visible.size()), d))
        return &e;
    }
    if (!insert)
      return nullptr;
    keys.push_back({insert, 0, sig, first, 0});
    first = keys.size() - 1;
    size_guard();
    return &keys.back();
  }

  void example(Span visible, Id d, Id k, Id origin) {
    auto &e = *find(visible, d, k, origin);
    if (!e.alternative && visible[1] != text[e.a])
      e.alternative = origin;
  }

  void witness(Entry &e, Id p, Id page) {
    links.push_back({p, page, e.links});
    e.links = links.size() - 1;
    size_guard();
  }

  bool choose(Span visible, Id d, Id k, const Entry &e, Decision &r) const {
    r.x = visible[1];
    r.a = text[e.a] == r.x ? e.alternative : e.a;
    if (!r.a)
      return false;
    r.y = text[r.a];
    r.d = d;
    r.k = k;
    r.source = pages[std::upper_bound(starts.begin(), starts.end(), r.a) -
                     starts.begin() - 1];
    r.fixed_x = std::ranges::count(visible, r.x) - 2;
    r.fixed_y = std::ranges::count(visible, r.y);
    Once eligible, moves, stays, later, moved_later, stayed_later;
    // Reverse physical order keeps each article contiguous. The final
    // positive witness is the earliest one for that comparison.
    for (Id u = e.links; u; u = links[u].next) {
      const auto &c = links[u];
      Id z = text[c.origin];
      if (z == r.x || z == r.y)
        continue;
      eligible.count(c.page, r.eligible);
      Id p = c.origin + d + k;
      if (!text[p])
        continue;
      later.count(c.page, r.later);
      if (text[p] == z) {
        moves.count(c.page, r.moves);
        r.first_move = p;
      }
      if (text[p] == r.y) {
        stays.count(c.page, r.stays);
        r.first_stay = p;
      }
      if (text[p + 1] == z) {
        moved_later.count(c.page, r.moved_later);
        r.displaced_move = p + 1;
      }
      if (text[p + 1] == r.y) {
        stayed_later.count(c.page, r.stayed_later);
        r.displaced_stay = p + 1;
      }
    }
    return true;
  }
};

enum Stage { A, C, B };
struct Survey {
  uint64_t pairs = 0, aligned = 0, found = 0;

  void inspect(Stage stage, Archive &archive, Span row, Id first, Id article,
               Binary &out) {
    for (Id i = 1; i + 8 <= row.size(); ++i)
      for (Id d = 2; d <= 5 && i + d + 6 <= row.size(); ++d) {
        if (row[i] != row[i + d])
          continue;
        ++pairs;
        for (Id k = 6; k <= 12 && i + d + k <= row.size(); ++k) {
          Id target = i + d + k;
          Span visible = row.subspan(i - 1, d + k + 1);
          if (stage == A) {
            if (target < row.size() && row[i] == row[target]) {
              archive.example(visible, d, k, first + i);
              ++found;
              break;
            }
            continue;
          }
          auto entry = archive.find(visible, d, k, 0);
          if (!entry)
            continue;
          ++aligned;
          if (stage == C) {
            archive.witness(*entry, first + i, article);
            ++found;
            continue;
          }
          Decision result{};
          if (archive.choose(visible, d, k, *entry, result)) {
            result.article = article;
            result.target = first + target;
            out.add(result);
            ++found;
          }
        }
      }
  }
};

Id boundary(Span starts, Span pages, Id threshold) {
  require(threshold < starts.back(),
          "The third block must end inside the file");
  Id row = std::upper_bound(starts.begin(), starts.end(), threshold) -
           starts.begin() - 1;
  while (row && pages[row - 1] == pages[row])
    --row;
  return row;
}

void run(Path base, const Path &file, Id width) {
  Text train(base / "links" / "index");
  File<Id> pages(base / "prose" / "train" / "pages");
  require(width >= 10 && width <= 280000000 && pages.size() == train.rows(),
          "Unexpected block width or article count");
  auto starts = train.starts.view();
  std::array<Id, 4> cuts{0};
  for (Id i = 1; i < 4; ++i) {
    cuts[i] = boundary(starts, pages.view(), width * i);
    require(cuts[i] > cuts[i - 1], "Empty block");
  }
  Archive archive(train.words.view().first(starts[cuts[B]]),
                  starts.first(cuts[B]), pages.view().first(cuts[B]),
                  width > 300000 ? 22 : 13);
  Binary out(file);
  std::cout << "block\tstart\tstop\tfirst_article\tlast_"
               "article\tpairs\taligned\tselected\tkeys\twitnesses\tbytes\n";
  for (Stage stage : {A, C, B}) {
    Survey stats;
    Id first = cuts[stage], stop = cuts[stage + 1];
    for (Id row = first; row < stop; ++row)
      stats.inspect(stage, archive, train.row(row), starts[row], pages[row],
                    out);
    std::cout << "ACB"[stage] << '\t' << starts[first] << '\t' << starts[stop]
              << '\t' << pages[first] << '\t' << pages[stop - 1] << '\t'
              << stats.pairs << '\t' << stats.aligned << '\t' << stats.found
              << '\t' << archive.keys.size() - 1 << '\t'
              << archive.links.size() - 1 << '\t' << archive.peak << '\n'
              << std::flush;
  }
  out.close();
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 4,
                 "Expected training base, output file and block width");
  run(argv[1], argv[2], std::stoul(argv[3]));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
