// Fixed contrasts for both partitions. Neither search consults this file.
#include "decide.hpp"
#include "table.hpp"

namespace {
using namespace shorter;

struct Comparisons : Scores {
  File<Result> votes, broad;
  File<Report> acceptance;
  File<Record> observations;
  File<Reverse> reverse;
  File<fixed::Record> fixed;
  File<Written> prior;
  File<Reopened> proposals;

  Comparisons(Source s, Path dest)
      : Scores(s), votes(name(s, "one", "all")), broad(name(s, "three", "all")),
        acceptance(output(s) / "support" / (s.split + ".whole")),
        observations(dest / (s.split + ".facts")),
        reverse(dest / (s.split + ".reverse")),
        fixed(output(s) / "fixed" / (s.split + ".whole.facts")),
        prior(output(s) / "support" / (s.split + ".whole.replies")),
        proposals(dest / (s.split + ".reopened")) {}

  void existing() {
    Id k = 0;
    for (auto &a : votes.view()) {
      if (!a.moves())
        continue;
      auto i = k++;
      auto &d = a.pair;
      auto &v = observations[i].visible, &s = observations[i].shifted;
      auto &m = reverse[i].visible;
      require(
          observations[i].number == d.number && reverse[i].number == d.number &&
              fixed[i].number == d.number && acceptance[i].number == d.number,
          "Unmatched observations");
      auto q = read(d);
      auto add = [&](const std::string &label, bool ok = true) {
        if (ok)
          table["one." + label].add(q, q.one, q.proposed);
      };
      add("unrestricted");
      if (allow(d, acceptance[i])) {
        add("supported");
        continue;
      }
      add("remaining");
      add("position", v.has(place));
      add("displaced", v.has(adjacent));
      add("reversed", v.has(reversed));
      add("lead", v.has(lead));
      add("same_Y", v.has(original) && !v.has(lead));
      add("same_Y_frame", v.has(original_frame) && !v.has(frame));
      add("frame", v.has(frame));
      add("fit", v.has(fit));
      add("shift", s.has(lead));
      add("shift_frame", s.has(frame));
      add("only_shift", s.has(lead) && !v.has(lead));
      add("only_suggested", s.has(lead) && !v.has(lead) && d.h >= 3);
      add("later_only", v.has(loose_frame) && !v.has(frame));
      add("frame_varied", v[frame].varied());
      add("frame_same", v[frame].pages > 1 && !v[frame].varied());
      add("frame_single", v[frame].pages == 1);
      add("direct_fixed", (v.has(frame) || v.has(fit)) && fixed_y(fixed[i]));
      if (!v.has(lead))
        continue;
      require(v[lead].pages == m[back], "Inconsistent article counts");
      add("rare", 10 * m[back] <= m[ready]);
      add("minor", 10 * m[back] > m[ready] && 2 * m[back] <= m[ready]);
      add("major", 2 * m[back] > m[ready]);
      add("major_no_Y", 2 * m[back] > m[ready] && !m[left_y]);
      add("major_spaced",
          2 * m[tied_back] > m[tied_gap] && m[tied_back] > m[tied_y]);
      add("Y_as_common", m[left_y] >= m[back]);
    }
    require(k == observations.size(), "Unused votes");
  }

  void independent() {
    row = 0;
    Id m = 0, z = 0;
    for (auto &r : proposals.view()) {
      auto &p = r.by_reply;
      auto &d = p.d;
      Id n = d.number;
      while (m < prior.size() && prior[m].number < n)
        ++m;
      if (m < prior.size() && prior[m].number == n)
        continue;
      if (r.by_place.placement.varied()) {
        auto &selected = r.by_place.d;
        auto point = read(selected);
        table["three.place_first"].add(point, point.one, point.proposed);
        table["three.place_vs_donor"].add(point, point.donor(), point.proposed);
        if (selected.x + selected.w + one[n].width > point.cut)
          table["three.place_overlap"].add(point, point.one, point.proposed);
      }
      auto q = read(d);
      auto add = [&](const std::string &label, bool ok = true) {
        if (ok)
          table["three." + label].add(q, q.one, q.proposed);
      };
      add("any");
      add("single", p.placement.pages == 1);
      add("same_Z", p.placement.pages > 1 && !p.placement.varied());
      if (!p.placement.varied())
        continue;
      while (z < broad.size() && broad[z].pair.number < n)
        ++z;
      auto &a = broad[z];
      require(a.pair.number == n, "Missing ballot");
      add("different_Z");
      add("overlap", d.x + d.w + one[n].width > q.cut);
      add("complete", p.whole.varied());
      table["three.vs_donor"].add(q, q.donor(), q.proposed);
      table["three.vs_three"].add(q, a.literal, q.proposed);
      table["three.vs_marked"].add(q, a.moves() ? a.chosen : q.one, q.proposed);
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split and study directory");
  Comparisons review({argv[1], argv[2]}, argv[3]);
  review.existing();
  review.independent();
  review.show();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
