// Share the scan of a common L among all its proposed recipients.
// Independent implementation of the counts in evidence.hpp. The only
// shortlist uses necessary word equalities. Every whole X and Y is checked.
#include "evidence.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace fixed;

struct Query {
  Pair d;
  Id x; // absolute in the held-out array, always to the left of the cut
  Id article, xs, ys, number;
  Id at() const { return d.p + 1 + d.h; }
};

struct Counter {
  Id previous = missing, total = 0;
  void hit(Id page) {
    if (page != previous) {
      ++total;
      previous = page;
    }
  }
};

struct Subset {
  Id word, mask = 0;
  std::array<std::vector<Id>, 6> hits;
};
struct Columns {
  std::vector<Id> index;
  std::vector<Subset> groups;
  std::unordered_map<Id, Counter> fourth;
  Counter all;
  Id mask = 0;
  explicit Columns(size_t count) : index(count, missing) {}
  void add(Id w, Id offset) {
    if (index.at(w) == missing) {
      index[w] = groups.size();
      groups.push_back({w, 0, {}});
    }
    mask |= 1u << offset;
    groups[index[w]].mask |= 1u << offset;
  }
  void clear() {
    for (auto &g : groups)
      index[g.word] = missing;
    all = {};
    groups.clear();
    mask = 0;
    fourth.clear();
  }
  void collect(const literal::Training &t, Span posts) {
    for (Id p : posts) {
      Id a = t.pages.at(p);
      all.hit(a);
      auto f = fourth.find(t.text[p - 3]);
      if (f != fourth.end())
        f->second.hit(a);
      for (Id bits = mask; bits; bits &= bits - 1) {
        Id j = std::countr_zero(bits);
        if (p + 1 + j >= t.text.size())
          break;
        Id group = index[t.text[p + 1 + j]];
        if (group != missing && (groups[group].mask & (1u << j)))
          groups[group].hits[j].push_back(p + 1);
      }
    }
  }
  Span get(Id w, Id offset) const { return groups.at(index[w]).hits[offset]; }
};

struct Recount {
  literal::Training training;
  Earlier links;
  Spellings names;
  Positions source;
  Columns columns;
  Span text;
  Text target;
  using Key = std::array<Id, 3>;
  std::map<Key, std::vector<Query>> requests;
  std::vector<Record> records;

  explicit Recount(Source s)
      : training(s.index(), s.dir() / "train" / "pages"),
        links({s.root, "train"}), names(s), source{training, links, names, {}},
        columns(names.alphabet.size()), text(training.text),
        target(s.target()) {}

  Span x(const Query &q) const {
    return target.words.view().subspan(q.x, q.d.w);
  }
  Span y(const Query &q) const { return text.subspan(q.d.y, q.d.v); }

  void load(Source s, const std::string &rule) {
    File<Result> results(name(s, "one", rule));
    Id row = 0;
    for (auto &ballot : results.view()) {
      if (!ballot.moves())
        continue;
      auto &d = ballot.pair;
      while (target.starts[row + 1] - row - 3 <= d.number)
        ++row;
      auto start = target.starts[row];
      require(start + d.x + d.w < d.number + row + 3, "Future recipient");
      Query q{d, start + d.x, training.pages.at(d.p), 0, 0, Id(records.size())};
      q.xs = source.seed(x(q));
      q.ys = source.seed(y(q));
      Id p = q.at();
      require(text[p - 3] && text[p - 2] && text[p - 1] &&
                  source.found(p, y(q)),
              "Invalid donor");
      requests[{text[p - 1], text[p - 2], text[p - 3]}].push_back(q);
      records.emplace_back();
    }
  }
  bool earlier_x(const Query &q, Id u) const {
    auto recipient = x(q);
    // Direct row search with the final element aligned first.
    for (Id i = u; i && text[i - 1]; --i)
      if (recipient.size() <= i && text[i - 1] == recipient.back() &&
          source.found(i - recipient.size(), recipient))
        return true;
    return false;
  }

  void answer(const Query &q) {
    auto old = y(q), recipient = x(q);
    Id yw = old[q.ys], xw = recipient[q.xs], k = q.at(), r = text[k + q.d.v];
    std::array<Counter, fields> seen{};
    for (Id u : columns.get(yw, q.ys)) {
      if (!source.found(u, old))
        continue;
      Id article = training.pages.at(u);
      if (article == q.article)
        continue;
      seen[Y].hit(article);
      bool stand = !source.before(old, q.ys, u);
      seen[stand ? F : P].hit(article);
      if (text[u - 4] == text[k - 4]) {
        seen[four_y].hit(article);
        if (stand)
          seen[four_f].hit(article);
      }
      if (text[u + q.d.v] == r) {
        seen[y_right].hit(article);
        if (stand)
          seen[f_right].hit(article);
      }
      seen[earlier_x(q, u) ? with_x : without_x].hit(article);
    }
    for (Id u : columns.get(xw, q.xs)) {
      if (!source.found(u, recipient))
        continue;
      Id article = training.pages.at(u);
      if (article == q.article)
        continue;
      seen[X].hit(article);
      if (source.before(recipient, q.xs, u))
        seen[x_earlier].hit(article);
      if (text[u + q.d.w] == r)
        seen[x_right].hit(article);
    }
    for (Id u : columns.get(yw, q.ys + 1)) {
      if (!text[u] || !source.found(u + 1, old))
        continue;
      Id article = training.pages.at(u);
      if (article == q.article)
        continue;
      seen[later_y].hit(article);
      if (!source.before(old, q.ys, u + 1))
        seen[later_f].hit(article);
    }
    Counts tally{};
    for (Id i = 0; i < fields; ++i)
      tally[i] = seen[i].total;
    // Both base counts include this donor's article exactly once.
    auto longer = columns.fourth.at(text[k - 4]).total;
    require(longer && columns.all.total >= longer, "Lost supporting article");
    tally[A] = columns.all.total - 1;
    tally[four] = longer - 1;
    records[q.number] = {q.d.number, tally, source.frequency(old),
                         source.frequency(recipient)};
  }
  void run() {
    uint64_t separate = 0, scanned = 0;
    for (auto &[key, group] : requests) {
      auto left = source.triple(text.subspan(group.front().at() - 3, 3));
      separate += left.size() * group.size();
      if (left.size() < 128 || group.size() == 1) {
        // A single small list can be searched more cheaply by direct iteration.
        for (auto &q : group) {
          auto first = q.x - q.d.x;
          auto prefix = target.words.view().subspan(first, q.d.x + q.d.w);
          records[q.number] = source.check(prefix, q.d);
        }
        scanned += left.size() * group.size();
        continue;
      }
      columns.clear();
      for (auto &q : group) {
        columns.add(x(q)[q.xs], q.xs);
        columns.add(y(q)[q.ys], q.ys);
        columns.add(y(q)[q.ys], q.ys + 1);
        columns.fourth.try_emplace(text[q.at() - 4]);
      }
      columns.collect(training, left);
      scanned += left.size();
      for (auto &q : group)
        answer(q);
    }
    std::cout << requests.size() << " distinct origins, " << separate
              << " sites before reuse, " << scanned << " scanned\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  using namespace fixed;
  require(argc == 5, "Expected base, split and two output files");
  Source s{argv[1], argv[2]};
  Recount work(s);
  work.load(s, "all");
  size_t stop = work.records.size();
  work.load(s, "all_columns");
  work.run();
  Binary a(argv[3]), b(argv[4]);
  for (size_t i = 0; i < work.records.size(); ++i)
    (i < stop ? a : b).add(work.records[i]);
  a.close();
  b.close();
  std::cout << stop << " whole and " << (work.records.size() - stop)
            << " column replies\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
