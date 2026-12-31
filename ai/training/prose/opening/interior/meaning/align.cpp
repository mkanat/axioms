// Compare every shared alphabetic occurrence before opening any annotations.
#include "format.hpp"
#include <unordered_set>

namespace meaning {
struct Origin {
  Span x;
  std::unordered_map<Id, std::vector<Id>> columns;
  std::vector<std::vector<Offer>> offers;
  std::vector<Id> matches, forward, backward;
  std::vector<std::pair<Id, Id>> pairs;

  explicit Origin(Span v) : x(v), offers(v.size()) {
    for (Id i = 0; i < x.size(); ++i)
      columns[x[i]].push_back(i);
  }

  void compare(const opening::Study &s, const Original &q, Id index, Id flags) {
    auto entry = s.records[index];
    auto middle = entry.middle(s.train);
    if (middle.size() <= q.a + q.z)
      return;
    Span y = middle.subspan(q.a, middle.size() - q.a - q.z);
    Id n = x.size(), m = y.size();
    Id base = s.train.rows.starts[entry.row] + entry.w + q.a;
    Id amount = 0;
    pairs.clear();
    matches.assign(n, 0);
    forward.assign(n + m - 1, 0);
    backward.assign(n + m - 1, 0);
    for (Id j = 0; j < m; ++j) {
      auto at = columns.find(y[j]);
      if (at == columns.end())
        continue;
      auto &positions = at->second;
      amount += matches[positions.front()]++ < positions.size();
      for (Id i : positions) {
        ++forward[n - 1 + j - i];
        ++backward[i + j];
        if (s.alphabet[x[i]])
          pairs.emplace_back(i, j);
      }
    }
    if (pairs.empty())
      return;
    Id any = *std::max_element(forward.begin(), forward.end());
    for (auto [i, j] : pairs) {
      Id near = (i && j && x[i - 1] == y[j - 1]) +
                (i + 1 < n && j + 1 < m && x[i + 1] == y[j + 1]);
      Id opposite = (i && j + 1 < m && x[i - 1] == y[j + 1]) +
                    (i + 1 < n && j && x[i + 1] == y[j - 1]);
      offers[i].push_back({index, base + j, flags, amount - 1,
                           forward[n - 1 + j - i] - 1, backward[i + j] - 1,
                           near, opposite, any,
                           std::max(n, m) - std::min(n, m)});
    }
  }
};

struct Search {
  opening::Study s;
  File<Id> ties;
  File<Original> previous;
  Binary out;
  size_t positions = 0, total = 0, duplicate = 0, with_offer = 0, sources = 0;
  Search(Source input, const Path &opening, const Path &old, const Path &path)
      : s(input, opening, opening::strict),
        ties(opening / (input.split + ".ties")),
        previous(old / (input.split + ".ballots")), out(path) {}

  void search(const Original &q, Span pool) {
    auto a = q.width + q.a, b = q.cut - q.z;
    Id first = s.target.starts[q.row];
    require(a < b && q.number == first + q.cut - q.row - 3 &&
                first + q.cut < s.target.starts[q.row + 1],
            "Invalid request");
    Origin result(s.target.words.view().subspan(first + a, b - a));
    std::unordered_map<Reply, Id, opening::Hash> votes;
    for (Id id : pool)
      ++votes[opening::proposal(s.train, s.records[id], q.width)];
    Id prior = missing, n = 0;
    for (Id id : pool) {
      require(prior == missing || prior < id, "Wrong training order");
      prior = id;
      Id count = votes.at(opening::proposal(s.train, s.records[id], q.width));
      require(count <= q.top, "Different support");
      bool top = count == q.top;
      n += top;
      Id flags = (top ? leader : 0) + (id == q.winners[1] ? selected : 0);
      result.compare(s, q, id, flags);
    }
    require(n == q.n, "Different co-leaders");
    sources += pool.size();
    Id slots = 0;
    for (Id word : result.x)
      slots += bool(s.alphabet[word]);
    out.add(Interval{q.number, q.row, a, b, q.z, slots});
    for (Id i = 0; i < result.x.size(); ++i) {
      if (!s.alphabet[result.x[i]])
        continue;
      auto &p = result.offers[i];
      // A training position can appear in more than one retained site.
      std::unordered_set<Id> seen;
      if (p.size() > 1) {
        auto duplicates = std::erase_if(
            p, [&](const Offer &u) { return !seen.insert(u.at).second; });
        duplicate += duplicates;
      }
      require(p.size() < missing, "Too many placements at one position");
      out.add(Slot{a + i, result.x[i], Id(p.size())});
      for (auto &v : p)
        out.add(v);
      total += p.size();
      ++positions;
      with_offer += !p.empty();
    }
  }

  void run() {
    size_t i = 0;
    for (auto &q : previous.view()) {
      while (i < ties.size() && ties[i] < q.number)
        i += size_t(ties[i + 1]) + 2;
      require(i + 2 <= ties.size() && ties[i] == q.number &&
                  i + 2 + ties[i + 1] <= ties.size(),
              "Missing pool");
      Id n = ties[i + 1];
      search(q, ties.view().subspan(i + 2, n));
      i += 2 + n;
    }
    out.close();
    std::cout << previous.size() << " active cuts " << sources << " sites "
              << positions << " alphabetic positions " << with_offer
              << " with offers " << total << " pairs " << duplicate
              << " duplicate sites\n";
  }
};
} // namespace meaning
int main(int argc, char **argv) try {
  prose::require(
      argc == 6,
      "Need corpus, split, opening tables, previous ballots and output file");
  meaning::Search search({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  search.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
