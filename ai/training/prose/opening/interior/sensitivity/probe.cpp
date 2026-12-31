// Probe one absent spelling at a time. The upstream decisions cannot move
// at these positions. Only interior agreements and their votes are redone.
#include "effect.hpp"

namespace probe {
struct Group {
  Reply symbolic;
  Id count = 0, label = missing;
};

struct Offers {
  std::vector<Group> groups;
  std::vector<Reply> words;
  std::vector<Id> membership;
  Id leaders = 0;

  Offers(const opening::Study &s, Span prefix, const Original &o, Span pool) {
    std::unordered_map<Reply, Id, opening::Hash> index;
    for (Id id : pool) {
      auto text = opening::proposal(s.train, s.records[id], o.width);
      auto p = index.emplace(text, groups.size());
      if (p.second)
        groups.push_back({text});
      Id i = p.first->second;
      ++groups[i].count;
      membership.push_back(i);
    }
    // Co-leaders come first. Preserve order by earliest site within each block.
    for (bool keep : {true, false})
      for (auto &g : groups) {
        require(g.count <= o.top, "Wrong maximum support");
        if ((g.count == o.top) != keep)
          continue;
        g.label = words.size();
        words.push_back(opening::surface(g.symbolic, prefix));
        leaders += keep;
      }
    require(leaders >= 2 && leaders * o.top == o.n, "Wrong co-leaders");
  }
};

Span inside(Span p, Id a, Id z) {
  if (p.size() <= a + z)
    return {};
  return p.subspan(a, p.size() - a - z);
}

struct Study {
  opening::Study s;
  File<Literal> one;
  File<opening::Result> votes;
  File<Id> ties;
  File<Original> earlier;
  Binary output;
  size_t positions = 0, proposed = 0, compared = 0, active = 0;

  Study(Source source, const Path &folder, const Path &saved, const Path &path)
      : s(source, folder, opening::strict), one(source.table("literal", "one")),
        votes(folder / (source.split + ".votes")),
        ties(folder / (source.split + ".ties")),
        earlier(saved / (source.split + ".ballots")), output(path) {}

  void run_one(const Original &o, const opening::Result &result, Span pool) {
    auto q = result.x;
    require(q.number == o.number && q.row == o.row && q.cut == o.cut &&
                q.w == o.width && q.b <= o.a && q.c <= o.z &&
                one[o.number].width <= o.z &&
                result.retained.n == pool.size() && result.moving.whole.tie &&
                o.a + o.z + o.width < o.cut,
            "Wrong earlier ballot");
    Span prefix = s.prefix(q), p = prefix.subspan(o.width);
    Span x = inside(p, o.a, o.z);
    Offers table(s, prefix, o, pool);
    Overlays overlays(x);
    std::vector<Site> sites;
    sites.reserve(o.n);
    Id prior = missing;
    for (Id k = 0; k < pool.size(); ++k) {
      require(prior == missing || pool[k] > prior, "Changed support order");
      prior = pool[k];
      Id group = table.groups[table.membership[k]].label;
      if (group >= table.leaders)
        continue;
      auto d = s.records[prior].middle(s.train);
      Id distance = std::max(p.size(), d.size()) - std::min(p.size(), d.size());
      sites.push_back(
          overlays.compare(prior, group, inside(d, o.a, o.z), distance));
    }
    require(sites.size() == o.n, "Incorrect number of sites");
    Election vote(sites, table.leaders);
    auto observed = vote.vote(missing, missing);
    for (Id k = 0; k < n_arms; ++k)
      require(o.winners[arm[k]] == observed.sources[k] &&
                  o.replies[arm[k]] == table.words[observed.answer[k]],
              "Unedited decision mismatch");
    Id end = o.cut - o.z;
    Id start = std::min(end, std::max(opening::width_limit, o.width + o.a));
    output.add(Header{o.number, q.frame, start, end - start,
                      Id(table.words.size()), table.leaders, observed.answer});
    for (auto &r : table.words)
      output.add(r);
    positions += end - start;
    proposed += table.words.size();
    compared += sites.size() * (end - start);
    active += end > start;
    for (Id j = start; j < end; ++j) {
      auto edited = vote.vote(j - o.width - o.a, observed.sources[0]);
      Id flags = edited.flags;
      Id w = prefix[j];
      if (s.alphabet[w]) {
        flags |= alphabetic;
        if (s.train.frequency(w) < opening::limit[0])
          flags |= uncommon;
      }
      if (o.cut - j - 1 >= 12)
        flags |= distant;
      if (overlays.multiplicity(w) > 1)
        flags |= repeated;
      output.add(Record{flags, edited.answer});
    }
  }

  void run() {
    size_t v = 0, i = 0;
    for (auto &o : earlier.view()) {
      while (v < votes.size() && votes[v].x.number < o.number)
        ++v;
      while (i < ties.size() && ties[i] < o.number)
        i += size_t(ties[i + 1]) + 2;
      require(v < votes.size() && i + 2 <= ties.size() && ties[i] == o.number &&
                  i + 2 + ties[i + 1] <= ties.size(),
              "Missing candidate pool");
      size_t n = ties[i + 1];
      run_one(o, votes[v], ties.view().subspan(i + 2, n));
      ++v;
      i += n + 2;
    }
    output.close();
    std::cout << earlier.size() << " ties " << proposed << " proposals "
              << active << " eligible " << positions << " positions "
              << compared << " site comparisons\n";
  }
};
} // namespace probe

int main(int argc, char **argv) try {
  prose::require(
      argc == 6,
      "Expected corpus root, split, opening tables, ballots and output path");
  probe::Study study({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  study.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
