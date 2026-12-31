// Pair different target articles before looking at correctness. The same
// comparison can be asked again requiring the same three origin Masses.
#include "decide.hpp"
#include "table.hpp"
#include <set>

namespace {
using namespace shorter;
using Stratum = std::array<Id, 15>;
constexpr std::array trials{"neighbors",  "neighbors_full", "position",
                            "new_Z",      "more_Z",         "origin",
                            "contrast_Y", "opportunities",  "decision"};
struct Candidate {
  Stratum key;
  Id page, index;
  Id positive = 0, control = 0;
};

struct Pairing : Scores {
  File<Result> votes;
  File<Report> guard;
  File<Record> facts;
  File<Reverse> context;
  File<fixed::Record> outside;
  std::vector<Candidate> rows;
  Pairing(Source s, Path directory)
      : Scores(s), votes(name(s, "one", "all")),
        guard(output(s) / "support" / (s.split + ".whole")),
        facts(directory / (s.split + ".facts")),
        context(directory / (s.split + ".reverse")),
        outside(output(s) / "fixed" / (s.split + ".whole.facts")) {}

  void prepare() {
    Id i = 0, r = 0;
    for (Id j = 0; j < votes.size(); ++j) {
      auto &a = votes[j];
      if (!a.moves())
        continue;
      auto k = i++;
      auto &d = a.pair;
      auto n = d.number;
      require(facts[k].number == n && guard[k].number == n &&
                  outside[k].number == n && context[k].number == n,
              "Unmatched decision");
      if (allow(d, guard[k]) || a.chosen == a.literal)
        continue;
      while (target.starts[r + 1] - r - 3 <= n)
        ++r;
      Id p = n + r + 2;
      if (p + horizon >= target.starts[r + 1] - 1)
        continue;
      auto &l = one[n];
      auto &f = facts[k].visible, &s = facts[k].shifted;
      auto &m = context[k].visible;
      Stratum shape{l.width,
                    l.n,
                    a.votes,
                    d.h,
                    d.w,
                    d.v,
                    d.x == 0,
                    d.start(),
                    d.joined(),
                    a.tied(),
                    fixed_y(outside[k]),
                    l.whole == d.p,
                    target.words[p - 2],
                    target.words[p - 1],
                    target.words[p]};
      Candidate c{shape, pages[r], j};
      auto mark = [&](Id index, bool left, bool right) {
        if (left != right)
          (left ? c.positive : c.control) |= Id(1) << index;
      };
      mark(0, f.has(edge), f.has(loose_edge));
      if (d.h + d.w < int(horizon))
        mark(1, f.has(frame), f.has(loose_frame));
      mark(2, f.has(place), f.has(adjacent));
      mark(3, f.has(frame), f.has(original_frame));
      if (f[frame].pages >= 2)
        mark(4, f[frame].varied(), !f[frame].varied());
      if (s.has(frame) && d.h)
        mark(5, f.has(frame), !f.has(frame));
      if (f.has(lead)) {
        mark(6, m[back] > m[left_y], m[back] <= m[left_y]);
        mark(7, m[back] * 2 > m[ready], m[back] * 2 <= m[ready]);
      }
      bool chosen = Longer(facts[k], outside[k], context[k]).take();
      mark(8, chosen, !chosen);
      if (c.positive || c.control)
        rows.push_back(c);
    }
    require(i == facts.size(), "Unused requests");
  }

  void run(bool origin) {
    using Sides = std::array<std::vector<Id>, 2>;
    for (Id k = 0; k < trials.size(); ++k) {
      std::map<Stratum, Sides> strata;
      for (Id i = 0; i < rows.size(); ++i) {
        auto &c = rows[i];
        if (!((c.positive | c.control) & (1u << k)))
          continue;
        auto key = c.key;
        if (!origin)
          std::fill(key.end() - 3, key.end(), 0);
        auto &side = strata[key][bool(c.positive & (1u << k))];
        if (side.empty() || rows[side.back()].page != c.page)
          side.push_back(i);
      }
      std::set<Id> used;
      Sides selected;
      for (auto &[_, s] : strata) {
        size_t j = 0;
        for (auto a : s[0]) {
          Id first = rows[a].page;
          if (used.contains(first))
            continue;
          while (j < s[1].size() && (rows[s[1][j]].page == first ||
                                     used.contains(rows[s[1][j]].page)))
            ++j;
          if (j == s[1].size())
            break;
          Id b = s[1][j++];
          used.insert(first);
          used.insert(rows[b].page);
          selected[0].push_back(a);
          selected[1].push_back(b);
        }
      }
      require(selected[0].size() * 2 == used.size(), "Article used twice");
      for (Id side = 0; side < 2; ++side) {
        row = 0;
        std::ranges::sort(selected[side]);
        auto key = std::string(origin ? "origin." : "shape.") + trials[k] +
                   (side ? ".yes" : ".control");
        auto &out = table[key];
        for (auto j : selected[side]) {
          auto &a = votes[rows[j].index];
          auto q = read(a.pair);
          require(q.page == rows[j].page && q.remaining() >= horizon &&
                      a.chosen == q.proposed && q.one == a.literal,
                  "Invalid matched position");
          out.add(q, q.one, q.proposed);
        }
      }
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split and output directory");
  Pairing p({argv[1], argv[2]}, argv[3]);
  p.prepare();
  p.run(false);
  p.run(true);
  p.show();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
