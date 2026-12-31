// Score M(A,B) at the exact signed displacements of visible and issued words.
#include "../../position.hpp"
#include <iostream>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace {
using namespace prose;
using Key = std::array<Id, 3>;

struct Hash {
  size_t operator()(Key x) const {
    return (uint64_t(x[0]) * 1000003 + x[1]) * 1000003 + x[2];
  }
};

struct Forced {
  Id number, width, held, count, word;
};

class Cells {
  File<Id> corpus, counts, postings;
  Span text;
  std::array<Id, 32> frequent{};
  std::unordered_map<Key, bool, Hash> known;
  uint64_t tests = 0, searched = 0;

  Id frequency(Id word) const {
    return word < counts.size() - 1 ? counts[word + 1] - counts[word] : 0;
  }

  Span sites(Id word) const {
    return postings.view().subspan(counts[word], frequency(word));
  }

  bool inside(Id a, Id b) const {
    return std::find(text.begin() + a, text.begin() + b, 0) == text.begin() + b;
  }

  // The last spelling's postings are sorted by the preceding spelling.
  // For larger offsets look from the rarer side and exclude crossing End.
  bool exists(Key x) {
    auto [a, b, distance] = x;
    auto left = sites(a), right = sites(b);
    if (distance == 1)
      return std::ranges::binary_search(right, a, {},
                                        [&](Id p) { return text[p - 1]; });
    if (left.size() < right.size()) {
      for (Id p : left) {
        ++searched;
        if (distance < text.size() - p && text[p + distance] == b &&
            inside(p, p + distance))
          return true;
      }
    } else {
      for (Id p : right) {
        ++searched;
        if (distance <= p && text[p - distance] == a && inside(p - distance, p))
          return true;
      }
    }
    return false;
  }

  bool pair(Id a, Id b, Id distance) {
    ++tests;
    Key x{a, b, distance};
    auto it = known.find(x);
    if (it != known.end())
      return it->second;
    bool found = exists(x);
    // Cache limit only. Every question is answered.
    if (known.size() < 4000000)
      known.emplace(x, found);
    return found;
  }

  Id extend(Span q, Id before, Id joint) {
    if (joint > before + 1 || bool(joint) != bool(frequency(q.back())))
      throw std::runtime_error("Invalid joint evidence");
    if (!joint)
      return 0;
    for (Id d = joint; d <= before; ++d)
      if (!pair(q[q.size() - 1 - d], q.back(), d))
        return d;
    return before + 1;
  }

  // At one open position every possible alternative must occur at the
  // indicated displacement from even the least frequent fixed Mass.
  struct Choices {
    Id count = 0, word = missing;
  };
  Choices changes(Span s, Id slot, Id limit) {
    std::vector<Id> order;
    for (Id i = 0; i < s.size(); ++i)
      if (i != slot)
        order.push_back(i);
    std::sort(order.begin(), order.end(),
              [&](Id a, Id b) { return frequency(s[a]) < frequency(s[b]); });
    std::unordered_set<Id> checked{s[slot], 0};
    Choices answer;
    auto try_word = [&](Id a, Id first) {
      if (!checked.insert(a).second)
        return false;
      for (Id j = first; j < order.size(); ++j) {
        Id i = order[j];
        if (i < slot ? !pair(s[i], a, slot - i) : !pair(a, s[i], i - slot))
          return false;
      }
      answer.word = a;
      return ++answer.count == limit;
    };
    for (Id word : frequent)
      if (try_word(word, 0))
        return answer;
    Id i = order.front();
    for (Id p : sites(s[i])) {
      int64_t q = int64_t(p) + slot - i;
      if (q >= 0 && q < int64_t(text.size()) && text[q] &&
          inside(std::min(p, Id(q)), std::max(p, Id(q))) &&
          try_word(text[q], 1))
        break;
    }
    return answer;
  }

public:
  explicit Cells(const Source &src)
      : corpus(src.index() / "text"), counts(src.index() / "counts"),
        postings(src.index() / "positions"), text(corpus.view()) {
    // Reduces work when at least eight substitutes exist.
    for (Id i = 1; i + 1 < counts.size(); ++i)
      if (frequency(i) > frequency(frequent.back())) {
        Id j = frequent.size() - 1;
        while (j && frequency(i) > frequency(frequent[j - 1])) {
          frequent[j] = frequent[j - 1];
          --j;
        }
        frequent[j] = i;
      }
  }

  Id opening(Span q, Id joint) {
    for (Id width = joint; width < q.size(); ++width) {
      Id i = q.size() - width - 1;
      if (!frequency(q[i]))
        return width;
      for (Id d = 1; d <= width; ++d)
        if (!pair(q[i], q[i + d], d))
          return width;
    }
    return q.size();
  }

  // Start with a maximal valid ending. A literal match at any width
  // certifies every internal offset in that shorter or equal part.
  Id finish(Span start, Span r, Span joint) {
    Id g = start.size();
    std::vector<Id> q(start.begin(), start.end());
    for (Id i = 0; i < r.size(); ++i) {
      q.push_back(r[i]);
      g = extend(q, g, joint[i]);
    }
    return g;
  }

  Id alternatives(Span start, Span r, Id keep) {
    auto s = start.last(keep);
    std::vector<Id> words(s.begin(), s.end());
    words.insert(words.end(), r.begin(), r.end());
    Id n = 0;
    for (Id i = keep; i < words.size() && n < 8; ++i)
      n += changes(words, i, 8 - n).count;
    return n;
  }

  Forced force(Id number, Span q) {
    Id g = opening(q, 0);
    auto start = q.last(g);
    std::vector<Id> s(start.begin(), start.end());
    s.push_back(0);
    for (Id kept = g; kept; --kept) {
      auto answer = changes(Span(s).last(kept + 1), kept, 2);
      if (answer.count)
        return {number, g, kept, answer.count,
                answer.count == 1 ? answer.word : missing};
    }
    return {number, g, 0, 0, missing};
  }

  void report() const {
    std::cerr << tests << " offset questions, " << known.size() << " cached, "
              << searched << " positions visited for offsets above one\n";
  }
};

using Record = std::array<Id, 90>; // Sealed decisions in ../issue.cpp
struct Result {
  Id joint = missing, matrix = missing, offered = 0, admitted = 0,
     changes = missing;
};
struct Row {
  Id number, one, three, width, clear;
  std::array<Result, 4> answers{};
};
static_assert(sizeof(Row) == 25 * sizeof(Id));

Row measure(Cells &cells, const Record &x, Span prompt, Span rest,
            std::span<const Literal> one, bool clear, bool nested) {
  Row out{x[0], x[1], x[2], cells.opening(prompt, x[1]), Id(clear)};
  auto start = prompt.last(out.width);
  std::map<Reply, Id> generated;
  for (Id k = 0; k < 2; ++k) {
    Reply r{}, widths{};
    for (Id j = 0; j < horizon; ++j) {
      Id p = 42 + 24 * k + 4 * j;
      r[j] = x[p];
      widths[j] = x[p + 2];
    }
    if (!r.back() || r.back() == missing)
      continue;
    Id g = cells.finish(start, r, widths);
    out.answers[k + 2] = {widths.back(), g};
    generated[r] = g;
  }
  for (Id arm = 0; arm < 2; ++arm) {
    Id h = arm ? horizon : 1;
    if (rest.size() < h)
      continue;
    Reply truth{}, widths{};
    for (Id j = 0; j < h; ++j) {
      truth[j] = rest[j];
      widths[j] = one[j + 1].width;
    }
    auto &a = out.answers[arm];
    auto real = rest.first(h);
    a.joint = widths[h - 1];
    a.matrix = cells.finish(start, real, widths);
    if (a.matrix <= h)
      continue;
    auto offers = arm ? generated : std::map<Reply, Id>{};
    std::array<Id, 5> retained{x[1], x[2], x[3 + 2 * arm], x[4 + 2 * arm],
                               x[4 + 2 * arm]};
    for (Id i = 0; i < retained.size(); ++i) {
      Reply r{};
      for (Id j = 0; j < h; ++j) {
        r[j] = arm ? x[12 + horizon * i + j] : x[7 + i];
        widths[j] = retained[i] + j + 1;
      }
      if (!r[h - 1] || r[h - 1] == missing || r == truth || offers.contains(r))
        continue;
      offers[r] = cells.finish(start, Span(r).first(h), widths);
    }
    for (auto &[r, g] : offers)
      if (r != truth) {
        ++a.offered;
        a.admitted += g >= a.matrix;
      }
    if (nested)
      a.changes = cells.alternatives(start, real, a.matrix - h);
  }
  return out;
}

// A separate issuance pass. It has no access to the earlier votes,
// literal widths, held-out answers or overlap flags.
void propose(Cells &cells, const Text &target, bool pilot, const Path &dir) {
  Binary out(dir / "forced");
  Id i = 0;
  for (Id row = 0; row < target.rows(); ++row) {
    auto words = target.row(row);
    for (Id j = 1; j <= words.size(); ++j, ++i)
      if (!(i * 11400714819323198485ull >> (pilot ? 58 : 50)))
        out.add(cells.force(i, words.first(j)));
  }
  out.close();
  cells.report();
}

void run(Source src, bool pilot, const Path &dir) {
  Text target(src.target());
  Cells cells(src);
  propose(cells, target, pilot, dir);
  File<Record> issued(dir / "claims");
  File<Literal> one(src.table("literal", "one"));
  File<Id> screens(src.table("overlap", "rows"));
  Binary result(dir / "matrix");
  Id row = 0, done = 0;
  for (auto &x : issued.view()) {
    Id i = x[0];
    while (i + row + 3 >= target.starts[row + 1])
      ++row;
    Id cut = i + row + 3 - target.starts[row];
    auto words = target.row(row);
    bool clear = !screens[2 * row] && !screens[2 * row + 1];
    bool nested = !(i * 11400714819323198485ull >> (pilot ? 58 : 50));
    result.add(measure(cells, x, words.first(cut), words.subspan(cut),
                       one.view().subspan(i), clear, nested));
    if (!(++done % 5000))
      cells.report();
  }
  result.close();
  cells.report();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected root, split, pilot|full, paths output");
  run({argv[1], argv[2]}, std::string_view(argv[3]) == "pilot", argv[4]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
