// Two possible first words unseen in the supplied article. Which later
// position in one of the candidate replies has an article witness?
#include "clues.hpp"
#include "origins.hpp"
#include "unrelated.hpp"
#include <unordered_set>
using namespace history;
using namespace history::clues;

struct Inventory {
  std::unordered_set<Id> masses;
  void clear() { masses.clear(); }
  void add(View text, Id first, Id stop, Id) {
    masses.insert(text.begin() + first, text.begin() + stop);
  }
};

struct Candidate {
  Id first, origin;
  Tail words, counts{};
  std::array<Id, sources> seen{};
};

struct Clues {
  prose::Binary out;
  Marks letters;
  View counts, train;
  std::array<Inventory, sources> labels;
  std::vector<std::pair<Id, Id>> rows;
  std::vector<Candidate> options;
  Match group;
  Vote ballot;
  Clues(const Files &f, Marks flags, View offsets, View text)
      : out(f.path("clues")), letters(flags), counts(offsets), train(text) {}

  void nominate(Id start, Id end) {
    auto [x, earliest] = rows[start];
    if (!letters[x] || labels[E].masses.contains(x) ||
        labels[P].masses.contains(x))
      return;
    Id p = earliest;
    if (end - start > 1) {
      group.reset();
      for (Id i = start; i < end; ++i)
        group.add(1, {rows[i].second, 0});
      p = ballot.tally(train, group, {}).column;
    }
    Candidate proposal{earliest, p, read(train, p)};
    for (Id i = 0; i < horizon; ++i) {
      Id m = proposal.words[i];
      if (!m)
        break;
      if (letters[m])
        proposal.counts[i] = counts[m + 1] - counts[m];
      for (Id z = 0; z < sources; ++z)
        proposal.seen[z] |= labels[z].masses.contains(m) << i;
    }
    options.push_back(proposal);
  }

  void choose(Id n, Id votes, View panel) {
    options.clear();
    rows.clear();
    for (Id p : panel)
      rows.emplace_back(train[p + 1], p);
    std::sort(rows.begin(), rows.end());
    for (Id i = 0, end; i < rows.size(); i = end) {
      for (end = i + 1; end < rows.size() && rows[end].first == rows[i].first;
           ++end) {
      }
      if (end - i == votes)
        nominate(i, end);
    }
    if (options.size() < 2)
      return;
    std::sort(options.begin(), options.end(),
              [](auto &x, auto &y) { return x.first < y.first; });
    Id remaining = 15;
    for (Id k = 1; k < horizon && remaining; ++k) {
      for (Id i = 0; i + 1 < options.size() && remaining; ++i) {
        auto &a = options[i];
        if (!a.counts[k] || a.words[0] == a.words[k])
          continue;
        for (Id j = i + 1; j < options.size() && remaining; ++j) {
          auto &b = options[j];
          if (!b.counts[k] || b.words[k] == b.words[0] ||
              b.words[k] == a.words[0] || b.words[k] == a.words[k] ||
              b.words[0] == a.words[k] || !matched(a.counts[0], b.counts[0]) ||
              !matched(a.counts[k], b.counts[k]))
            continue;
          Record result{n, a.origin, b.origin, {}, (unsigned char)k, 1};
          for (Id z = 0; z < sources; ++z) {
            result.mask[z] = a.seen[z] | (b.seen[z] << horizon);
            if (result.distinguishes(z))
              result.methods |= 2u << z;
          }
          // Bit zero always takes the first pair, ignoring clue presence.
          // The next three bits each require a distinction in one source.
          result.methods &= remaining;
          if (result.methods) {
            out.add(result);
            remaining ^= result.methods;
          }
        }
      }
    }
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Input in(f);
  File<Id> train(f.index() / "text"), counts(f.index() / "counts"),
      sites(f.table("literal", "one.witnesses"));
  Records<Reply> one(f.table("literal", "one"));
  Records<Counterpart> controls(f.source("sources"));
  Unrelated outside(f, train.view());
  Clues study(f, in.letters, counts.view(), train.view());
  size_t offset = 0;
  Id n = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r))
      study.labels[E].clear();
    study.labels[P].clear();
    outside.start(controls.get(), study.labels[U]);
    for (Id p = start; p < in.stop(r); ++p, ++n) {
      study.labels[P].masses.insert(in.text[p]);
      auto t = one.get();
      require(offset + t.count() <= sites.size(), "Truncated training panel");
      if (t.count() >= 2 && (t.flags & 4))
        study.choose(n, t.first_votes, sites.view().subspan(offset, t.n));
      offset += t.count();
    }
    study.labels[E].add(in.text.first(in.stop(r)), start, in.stop(r), r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens() && offset == sites.size(), "Missing training sites");
  one.close();
  controls.close();
  study.out.close();
}
