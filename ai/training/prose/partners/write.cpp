// Transfer from the observed +1 through +6 positions of the selected partners.
#include "compare.hpp"
#include <numeric>

namespace partners {
using Small = std::uint16_t;
using List = std::vector<Id>;
struct Winner {
  // Indices run from one through 256. Zero records abstention.
  Small whole = 0, column = 0, size = 0, votes = 0, pages = 0, forms = 0,
        full_votes = 0, ties = 0;
};
struct Decision {
  Id number = 0, unseen = 0, alternatives = 0;
  std::array<Winner, NRules> result{};
};

struct Ballot {
  const Panel &p;
  List order, keep;
  std::vector<Evidence> cells;
  std::vector<Fraction> value;
  std::array<bool, 256> new_pair{};
  std::array<Membership, 256> membership{};
  using Donors = std::vector<Donor>;
  const Donors &d;

  explicit Ballot(const Panel &panel) : p(panel), d(p.donors) {}
  // Two controls take the same number of sites as Across or Repeated from each
  // half of the corpus, either first in source order or nearest in total
  // frequency.
  void same_size(const Frequencies &freq) {
    for (Id side = 0; side < folds; ++side) {
      keep.clear();
      Id k = 0, repeated = 0, known = 0;
      for (Id i = 0; i < d.size(); ++i) {
        auto &c = cells[i];
        if (c.side == side && c.measures.sites) {
          keep.push_back(i);
          k += c.measures.cross != 0;
          repeated += c.measures.repeated;
          known += c.measures.repeated && c.follower;
          value[i] = evaluate(Amount, d[i], c);
        }
      }
      for (Id i = 0; i < k; ++i)
        cells[keep[i]].measures.first_k = 1;
      for (Id i = 0; i < repeated; ++i)
        cells[keep[i]].measures.first_twice = 1;
      Id left = known;
      for (Id i : keep)
        if (left && cells[i].follower) {
          cells[i].measures.known_first = 1;
          --left;
        }
      std::sort(keep.begin(), keep.end(), [&](Id i, Id j) {
        return value[i] == value[j] ? i < j : value[i] > value[j];
      });
      for (Id i = 0; i < k; ++i)
        cells[keep[i]].measures.amount_k = 1;
      for (Id i = 0; i < repeated; ++i)
        cells[keep[i]].measures.amount_twice = 1;
      left = known;
      for (Id i : keep)
        if (left && cells[i].follower) {
          cells[i].measures.known_amount = 1;
          --left;
        }

      // Is the second alignment just selecting a smaller set of donors or
      // favouring high-frequency proposed followers?
      keep.clear();
      k = 0;
      for (Id i = 0; i < d.size(); ++i) {
        auto &c = cells[i];
        if (c.side == side && c.measures.admitted && c.measures.repeated) {
          keep.push_back(i);
          k += c.measures.follow;
        }
      }
      for (Id i = 0; i < k; ++i)
        cells[keep[i]].measures.pair_first = 1;
      std::sort(keep.begin(), keep.end(), [&](Id i, Id j) {
        Id a = freq.count(d[i].words[0]), b = freq.count(d[j].words[0]);
        return a == b ? i < j : a > b;
      });
      for (Id i = 0; i < k; ++i)
        cells[keep[i]].measures.pair_common = 1;
    }
  }
  void prepare(const Frequencies &freq, const Profiles &views,
               const Followers &follows) {
    auto &r = p.prompt.cut;
    std::array<Examples, folds> examples;
    for (Id i = 0; i < folds; ++i)
      examples[i] = views.elsewhere(r.x, i, r.left);
    order.resize(d.size());
    cells.resize(d.size());
    value.resize(d.size());
    std::iota(order.begin(), order.end(), 0);
    for (Id i : order) {
      const auto &row = d[i];
      require(row.y != r.x, "Direct witness of the excluded suffix");
      Id side = row.page % folds;
      auto y = views.elsewhere(row.y, side ^ 1, r.left);
      auto score = compare(examples[side ^ 1], y, row.words, freq);
      Id n = follows.count(r.x, row.words[0]);
      if (!n && score.sites)
        reciprocal(score, views, examples[side ^ 1], side ^ 1, r.x, row.y,
                   row.words[0]);
      cells[i] = {score,
                  freq.count(r.x),
                  freq.count(row.y),
                  n,
                  side,
                  r.one.width == 1 && r.one.first_votes == n};
      new_pair[i] = !n;
      membership[i] = {};
    }
    same_size(freq);
    std::sort(order.begin(), order.end(), [&](Id i, Id j) {
      auto &a = d[i], &b = d[j];
      return a.words == b.words ? i < j : a.words < b.words;
    });
  }

  // In a prefix of the decision all voters still have the same previous
  // words. Their next positions are in lexical order, not vote order.
  std::pair<Id, Id> choose(Id lo, Id hi, Id at, Winner &w, Rule rule) const {
    Id first = invalid, begin = 0, end = 0, best = 0;
    bool tied = false;
    for (Id i = lo; i < hi;) {
      Id k = keep[i], j = i + 1;
      while (j < hi) {
        Id v = keep[j];
        if (at == 6 ? d[v].words != d[k].words
                    : d[v].words[at] != d[k].words[at])
          break;
        k = std::min(k, v);
        ++j;
      }
      Id size = j - i;
      // Every direct x f and earlier P y f occurrence pair is a separate
      // agreement. Record actual donor counts even under this ballot.
      if (count_pairs(rule))
        size *= cells[k].follower;
      if (size > best) {
        best = size;
        begin = i;
        end = j;
        first = k;
        tied = false;
      } else if (size == best) {
        tied = true;
        if (k < first) {
          begin = i;
          end = j;
          first = k;
        }
      }
      i = j;
    }
    if (at == 6) {
      w.whole = first + 1;
      w.full_votes = end - begin;
      w.ties |= tied;
    } else {
      w.column = first + 1;
      w.ties |= tied ? (at ? 2 : 6) : 0;
      if (at == 0) {
        w.votes = end - begin;
        diversity(w, begin, end);
      }
    }
    return {begin, end};
  }

  void diversity(Winner &w, Id begin, Id end) const {
    std::array<Id, 256> pages, forms;
    for (Id j = begin; j < end; ++j) {
      auto &row = d[keep[j]];
      pages[j - begin] = row.page;
      forms[j - begin] = row.y;
    }
    auto count = [n = end - begin](auto &items) {
      std::sort(items.begin(), items.begin() + n);
      return std::unique(items.begin(), items.begin() + n) - items.begin();
    };
    w.pages = count(pages);
    w.forms = count(forms);
  }

  Winner vote(Rule rule) {
    Fraction top;
    for (Id i : order) {
      value[i] = evaluate(rule, d[i], cells[i]);
      top = std::max(top, value[i]);
    }
    if (!top.n)
      return {};
    keep.clear();
    for (Id i : order)
      if (value[i] == top) {
        keep.push_back(i);
        membership[i][rule / 64] |= Wide(1) << (rule % 64);
      }
    Winner w;
    w.size = keep.size();
    choose(0, keep.size(), 6, w, rule);
    Id lo = 0, hi = keep.size();
    for (Id i = 0; i < 6; ++i) {
      std::tie(lo, hi) = choose(lo, hi, i, w, rule);
      if (hi - lo == 1 || !d[keep[lo]].words[i])
        break;
    }
    return w;
  }

  Decision decide() {
    Decision rec;
    rec.number = p.prompt.cut.number;
    List first;
    for (Id i : order) {
      if (!cells[i].measures.sites)
        continue;
      rec.unseen += new_pair[i];
      first.push_back(d[i].words[0]);
    }
    rec.alternatives = std::unique(first.begin(), first.end()) - first.begin();
    for (Id i = 0; i < NRules; ++i)
      rec.result[i] = vote(static_cast<Rule>(i));
    return rec;
  }
};

void write(const Layout &data, const std::string &split, Id cap) {
  Frequencies frequency(data);
  Followers follows(data);
  Profiles views(data, cap);
  require(views.seen.n == frequency.words() &&
              follows.offsets.n == frequency.words() + 1,
          "Vocabularies differ");
  std::ifstream in(data.work / (split + ".panels"), std::ios::binary);
  auto suffix = cap == sample ? "" : "." + std::to_string(cap);
  std::ofstream out(data.work / (split + ".decisions" + suffix),
                    std::ios::binary);
  std::ofstream sites(data.work / (split + ".members" + suffix),
                      std::ios::binary);
  require(in && out && sites, "Missing input or output");
  Panel panel;
  Ballot ballot(panel);
  Id n = 0;
  std::array<Id, NRules> counts{};
  while (panel.next(in)) {
    ballot.prepare(frequency, views, follows);
    auto record = ballot.decide();
    for (Id i = 0; i < NRules; ++i)
      counts[i] += record.result[i].size != 0;
    emit(out, record);
    sites.write(reinterpret_cast<const char *>(ballot.membership.data()),
                panel.donors.size() * sizeof(Membership));
    ++n;
  }
  out.close();
  sites.close();
  require(out && sites, "Cannot write decisions");
  std::cout << n << " openings\n";
  for (Id i = 0; i < NRules; ++i)
    std::cout << labels[i] << ' ' << counts[i] << '\n';
  std::ofstream legend(data.work / "rules");
  for (auto name : labels)
    legend << name << '\n';
  legend.close();
  require(bool(legend), "Cannot write rules");
}
} // namespace partners

int main(int argc, char **argv) {
  using namespace partners;
  require(argc == 3 || argc == 4,
          "Expected common root, split and optional sample cap");
  write(Layout(argv[1]), argv[2], argc == 4 ? std::stoul(argv[3]) : sample);
}
