// Recount each final choice with its own earlier evidence. All alternatives
// retain their actual full evidence in these counterfactual comparisons.
#include "../elect.hpp"

namespace {
using namespace roles;
enum Sharing { separate, punctuation_only, letters };
std::vector<uint8_t> overlap(const Path &dir) {
  Rows rows(dir);
  std::vector<uint8_t> out;
  std::vector<Id> seen(rows.letters.size()), pages(rows.letters.size());
  while (rows.next()) {
    int status = separate;
    if (group(rows.ordinal()) != 3 && rows.paired()) {
      for (Id x : rows.x) {
        pages[x] += seen[x] != rows.n;
        seen[x] = rows.n;
      }
      for (Id y : rows.y)
        if (seen[y] == rows.n)
          status = std::max(status,
                            int(rows.letters[y] ? letters : punctuation_only));
    }
    out.push_back(status);
  }
  // Keep the count for frequency-matched controls in the writing audit.
  std::ofstream uses(dir / "prose_uses", std::ios::binary);
  uses.write(reinterpret_cast<const char *>(pages.data()),
             pages.size() * sizeof(Id));
  uses.close();
  require(!!uses, "Could not save article totals");
  return out;
}
struct Evidence {
  Summary stats{};
  Id opportunities = 0;
  bool beats(const Evidence &other) const {
    if (!other.opportunities)
      return true;
    auto a = uint64_t(stats.articles_at_shape) * other.opportunities;
    auto b = uint64_t(other.stats.articles_at_shape) * opportunities;
    return a == b
               ? rank(stats, Rule::ordered) > rank(other.stats, Rule::ordered)
               : a > b;
  }
  bool qualifies() const {
    const auto &r = stats.record;
    return r.pages >= 3 && r.origins >= 2 && r.maximum >= 2 &&
           stats.articles_at_shape >= 2;
  }
};
struct Choice {
  Elected elected{};
  Id first = 3, listed = 4;
  Evidence rival, own;
  bool wins(const Summary &s) const {
    auto revised = Evidence{s, own.opportunities};
    return revised.qualifies() && revised.beats(rival);
  }
};
using Registry = std::map<Link, Choice>;
Registry choices(const Path &dir) {
  Registry selected;
  for (auto &last : read<Elected>(dir / "p3.fraction"))
    selected[last.pair].elected = last;
  std::map<Votes::Key, Choice *> x, y;
  for (auto &[pair, item] : selected) {
    x[{pair.x, width(pair.y)}] = &item;
    y[{pair.y, width(pair.x)}] = &item;
  }
  require(x.size() == selected.size() && y.size() == selected.size(),
          "Final choices compete on the same question");
  for (Id i : {2, 1})
    for (auto &r : read<Elected>(dir / ("p" + std::to_string(i) + ".fraction")))
      if (auto p = selected.find(r.pair); p != selected.end()) {
        p->second.first = i;
        p->second.listed |= 1u << (i - 1);
      }
  std::ifstream summary(dir / "p3", std::ios::binary),
      usage(dir / "p3.f", std::ios::binary);
  Summary s;
  Exposure f;
  while (summary.read(reinterpret_cast<char *>(&s), sizeof(s))) {
    if (!usage.read(reinterpret_cast<char *>(&f), sizeof(f)))
      throw std::runtime_error("Missing opportunity counts");
    auto &k = s.record.pair;
    Evidence current{s, f.x + f.y};
    auto record = [&](Choice &item) {
      if (item.elected.pair == k)
        item.own = current;
      else if (current.beats(item.rival))
        item.rival = current;
    };
    if (auto it = x.find({k.x, width(k.y)}); it != x.end())
      record(*it->second);
    if (auto it = y.find({k.y, width(k.x)}); it != y.end())
      record(*it->second);
  }
  require(summary.eof() && !summary.gcount(), "Missing rival summaries");
  return selected;
}
struct Placement {
  Hit h;
  Id stage;
  auto operator<=>(const Placement &) const = default;
};
using Series = std::vector<Placement>;
using Group = std::span<const Placement>;
struct Counterfactual {
  Counter counter;
  std::vector<Hit> selected;
  const std::vector<uint8_t> &shared;
  explicit Counterfactual(const std::vector<uint8_t> &mask) : shared(mask) {}
  template <class F> Summary inventory(Group records, F include) {
    selected.clear();
    for (auto &p : records)
      if (include(p))
        selected.push_back(p.h);
    if (selected.empty())
      return {};
    return counter.count(selected);
  }
  void audit(std::ostream &out, const Choice &choice, Group records) {
    auto all = inventory(records, [](auto &) { return true; });
    auto &e = choice.elected;
    auto &known = choice.own.stats;
    require(all.record.pages == e.pages && all.record.origins == e.origins &&
                all.record.maximum == e.maximum &&
                all.record.shape == e.shape &&
                all.articles_at_shape == known.articles_at_shape &&
                all.positions == known.positions && choice.wins(all),
            "Unable to recover the final decision");
    auto direct = inventory(records, [](auto &r) { return r.stage == 1; });
    auto earlier = inventory(records, [](auto &r) { return r.stage != 3; });
    auto later = inventory(records, [](auto &r) { return r.stage != 1; });
    auto apart = inventory(
        records, [&](auto &r) { return shared.at(r.h.page) == separate; });
    auto remaining = inventory(
        records, [&](auto &r) { return shared.at(r.h.page) != separate; });
    Id disjoint = 0, new_a = 0, new_b = 0, sample = none;
    std::array<Id, 4> masks{}, pages{};
    while (!records.empty()) {
      Id article = records.front().h.page;
      std::array<bool, 4> present{};
      while (!records.empty() && article == records.front().h.page) {
        auto r = records.front();
        present.at(r.stage) = true;
        masks[r.stage] |= 1u << r.h.shape;
        records = records.subspan(1);
      }
      for (Id k : {1, 2, 3})
        pages[k] += present[k];
      new_a += present[2] && !present[1];
      new_b += present[3] && !present[1] && !present[2];
      disjoint += shared.at(article) != letters;
      if (shared.at(article) == separate) {
        require(!present[1], "Unexpected literal origin on a disjoint page");
        sample = std::min(sample, article);
      }
    }
    require(pages[1] + new_a + new_b == e.pages, "Page recount failed");
    out << '\t' << choice.first << '\t' << choice.listed << '\t' << e.pages
        << '\t' << pages[1] << '\t' << pages[2] << '\t' << pages[3] << '\t'
        << new_a << '\t' << new_b << '\t' << later.record.pages << '\t'
        << apart.record.pages << '\t' << disjoint << '\t' << masks[1] << '\t'
        << masks[2] << '\t' << masks[3] << '\t' << prose(e.shape) << '\t'
        << short_row(e.shape) << '\t' << choice.wins(direct) << '\t'
        << choice.wins(earlier) << '\t' << choice.wins(later) << '\t'
        << choice.wins(apart) << '\t' << choice.wins(remaining) << '\t'
        << Evidence{direct, choice.own.opportunities}.qualifies() << '\t';
    if (sample != none)
      out << sample;
    out << '\n';
  }
};
void census(const Path &dir, const Path &dest) {
  const auto selected = choices(dir);
  auto shared = overlap(dir);
  Counterfactual compare(shared);
  Words names(dir);
  std::ofstream out(dest);
  out << "source\ttarget\tfirst\tballots\tpages\tliteral\tsecond\tthird"
         "\tnew_second\tnew_third\tchanged\tseparate\tno_alpha\tshapes1"
         "\tshapes2\tshapes3\tdx\tdy\tkeep_direct\tkeep_earlier\tkeep_changed"
         "\tkeep_separate\tkeep_together\tdirect_threshold\twitness\n";
  Dictionary<std::vector<Phrase>> mask;
  for (auto &[k, c] : selected)
    mask[k.x].push_back(k.y);
  size_t n = 0;
  for (Id bucket = 0; bucket < buckets; ++bucket) {
    std::map<Link, Series> observations;
    for (Id phase : {1, 2, 3}) {
      auto data = read<Hit>(file(dir, phase, bucket));
      for (auto &h : data)
        if (auto it = mask.find(h.pair.x);
            it != mask.end() &&
            std::ranges::find(it->second, h.pair.y) != it->second.end())
          observations[h.pair].push_back({h, phase});
    }
    for (auto &[k, marks] : observations) {
      std::ranges::sort(marks);
      out << names.show(k.x) << '\t' << names.show(k.y);
      compare.audit(out, selected.at(k), marks);
      ++n;
    }
  }
  out.close();
  require(!!out && n == selected.size(), "Missing final choices");
  std::cout << n << " full decisions independently recovered and reduced\n";
}
} // namespace
int main(int argc, char **argv) try {
  roles::require(argc == 3, "Need discovery and output");
  census(argv[1], argv[2]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
