// Which placements of a single earlier Collection would have sufficed?
#include "counts.hpp"
#include "donor.hpp"

namespace {
using namespace audit;
struct Slot {
  Id h, w, v;
  bool earlier, same;
};
struct Proof {
  // Bits 1, 2 and 4 denote donor spans shorter than, equal in length
  // to and longer than the recipient span respectively.
  Id any = 0, other = 0, trimmed = 0, recurs = 0, same = 0, different = 0,
     learned = 0;
  Id original = 0, prior_x = 0, prior_y = 0;
  Wide visits = 0;
  void locate(const Exchange &moved, const NovelReply &q, Words prefix,
              Words article, const Training &training,
              std::pair<Id, Id> donor) {
    Words t = training.text(), proposal = q.reply;
    Words before = prefix.first(prefix.size() - 3);
    original = moved.h + moved.x.size() < 6;
    prior_x = occurs(before, moved.x);
    prior_y = prior_occurrence(t, moved.donor, moved.y);
    need(q.method == rest || (prior_x && prior_y), "Lost a prior repetition");
    std::array<std::vector<Slot>, 11> groups;
    for (Id h = 0; h < 5; ++h) {
      for (Id w = 1; h + w < 6; ++w) {
        auto x = proposal.subspan(h, w);
        if (!occurs(article, x))
          continue;
        bool prior = occurs(before, x);
        for (Id v = 1; v <= 5; ++v)
          groups[6 + v - w].push_back(
              {h, w, v, prior, h == moved.h && w == moved.x.size()});
      }
    }
    auto aligned = training.endings(prefix.last(3));
    visits = aligned.size();
    bool found = false, original_found = false;
    for (Id site : aligned) {
      bool separate = site < donor.first || site >= donor.second;
      if (site == moved.donor)
        found = true;
      Id left = 0;
      while (left < 4 && t[site + left + 1] == proposal[left])
        ++left;
      // The shifted final word is at +6+v-w. Checking the intervening words for
      // End ensures that the free span cannot pass through a paragraph break.
      for (Id end = 1; end <= 10 && t[site + end]; ++end) {
        if (t[site + end] != proposal[5] || groups[end].empty())
          continue;
        Id right = 1;
        while (right < 5 && right < end &&
               t[site + end - right] == proposal[5 - right])
          ++right;
        for (auto [h, w, v, earlier, actual] : groups[end]) {
          if (h > left || 6 - h - w > right)
            continue;
          auto y = t.subspan(site + h + 1, v);
          Id bit = v < w ? 1u : v == w ? 2u : 4u;
          if (site == moved.donor && actual && v == moved.y.size())
            original_found = true;
          any |= bit;
          if (!separate)
            continue;
          other |= bit;
          if (y.front() != proposal[h] && y.back() != proposal[h + w - 1])
            trimmed |= bit;
          bool variation = actual && !std::ranges::equal(y, moved.y);
          if (actual)
            same |= bit;
          if (variation)
            different |= bit;
          if (earlier && (!(recurs & bit) || (variation && !(learned & bit))) &&
              prior_occurrence(t, site, y)) {
            recurs |= bit;
            if (variation)
              learned |= bit;
          }
        }
      }
    }
    need(found && original_found == bool(original), "Lost selected source");
    need(!original || (any & moved.change()), "Missing specific width");
  }
};
Id shared(const Twelve &output, const Twelve &actual) {
  Id j = 0;
  while (j < 12 && output[j] == actual[j])
    ++j;
  return j;
}
Id size_of(const Twelve &x) { return std::ranges::find(x, 0u) - x.begin(); }
void record(std::ostream &out, const Further &f, const Twelve &result) {
  auto a = size_of(result);
  out << '\t' << a << '\t' << shared(result, f.reference) << '\t'
      << (a >= 6 && f.reference[6] == result[6]);
}
void run(const Paths &p) {
  Training corpus(p);
  Evidence sources(p);
  Table<NovelReply> rows(p.output / "novel");
  auto out = output(p.output / "flanks.tsv");
  out << "cut\trow\tpage\tsource\tdonor\th\tw\tv\texact\tclear\treaches_"
         "b\tprior_x\tprior_"
         "y\tany\tother\ttrimmed\trecurs\tsame\tdifferent\tlearned\tvisits\tava"
         "ilable";
  for (auto name : {"literal", "moved", "unshifted"})
    out << '\t' << name << "_size\t" << name << "_equal\t" << name
        << "_seventh";
  out << '\n';
  Wide scanned = 0;
  for (const auto &q : rows.view()) {
    auto c = sources.prefix(q);
    auto a = sources.article(q);
    auto x = sources.selected(q, corpus.text());
    check(x, q, c.last(3), a, corpus.text());
    Proof v;
    v.locate(x, q, c, a, corpus, sources.original_page(x.donor));
    Further f(x, q, sources, corpus.text());
    out << q.n << '\t' << q.row << '\t' << q.page << '\t' << names[q.method]
        << '\t' << x.donor << '\t' << x.h << '\t' << x.x.size() << '\t'
        << x.y.size() << '\t' << +q.exact << '\t' << +q.clear;
    out << '\t' << v.original << '\t' << v.prior_x << '\t' << v.prior_y << '\t'
        << v.any << '\t' << v.other << '\t' << v.trimmed << '\t' << v.recurs
        << '\t' << v.same << '\t' << v.different << '\t' << v.learned << '\t'
        << v.visits << '\t' << size_of(f.reference);
    record(out, f, f.literal);
    record(out, f, f.moved);
    record(out, f, f.unchanged_offset);
    out << '\n';
    scanned += v.visits;
  }
  out.close();
  std::cout << rows.size() << " exchanged sequences, " << scanned
            << " aligned sites\n";
}
} // namespace

int main(int argc, char **argv) try {
  run(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
