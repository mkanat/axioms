// Compare a rare origin with alternatives of equal frequency and observation
// count. Keep all actual earlier donor sites, even when the origin changes.
#include "compare.hpp"
#include <numeric>

namespace partners {
constexpr Id tries = 3;
constexpr Id search_limit = 64;
constexpr Id group_count = rare_stop * (sample + 1) * (sample + 1);

struct Alternatives {
  const Frequencies &freq;
  const Profiles &profiles;
  Map<Id> positions, text;
  std::vector<Id> offsets, ids;

  Alternatives(const Layout &data, const Frequencies &f, const Profiles &p)
      : freq(f), profiles(p), positions(data.train / "positions"),
        text(data.train / "text"), offsets(group_count + 1) {
    for (Id x = 1; x < freq.words(); ++x)
      if (freq.rare(x))
        ++offsets[key(x) + 1];
    std::partial_sum(offsets.begin(), offsets.end(), offsets.begin());
    ids.resize(offsets.back());
    auto current = offsets;
    for (Id x = 1; x < freq.words(); ++x)
      if (freq.rare(x))
        ids[current[key(x)]++] = x;
  }
  Id key(Id x) const {
    Id value = freq.count(x);
    for (Id n : profiles.seen.data()[x])
      value = value * (sample + 1) + std::min(sample, n);
    return value;
  }

  bool after(Id x, Id u) const {
    // Postings are ordered by the Mass at -1, then by the one at -2.
    auto a = positions.data().subspan(freq.bounds.data()[x], freq.count(x));
    auto site = std::lower_bound(a.begin(), a.end(), u, [&](Id p, Id w) {
      return text.data()[p - 1] < w;
    });
    return site != a.end() && text.data()[*site - 1] == u;
  }

  std::array<Id, tries> select(Id x, Id u) const {
    auto h = key(x);
    Id n = offsets[h + 1] - offsets[h];
    require(n && !after(x, u), "Opening already supplied");
    auto bits = Profiles::priority(x);
    Id at = bits % n;
    Id step = (bits >> 32) % n;
    while (std::gcd(n, step) != 1)
      ++step;
    std::array<Id, tries> result{};
    Id kept = 0;
    for (Id k = 0; k < std::min(search_limit, n) && kept < tries; ++k) {
      Id other = ids[offsets[h] + at];
      if (other != x && !after(other, u))
        result[kept++] = other;
      at = (at + step) % n;
    }
    return result;
  }
};

using Sites = std::vector<Id>;
constexpr Id base = 3;
constexpr Id arms = 2 * base;
struct Decision {
  Id n, chosen, majority;
};
struct Contest {
  Id number, draw, other;
  Decision fallback;
  std::array<Decision, arms> actual, alternative;
};
static_assert(sizeof(Contest) == 42 * sizeof(Id));

// Recount these ballots independently of the main implementation in write.cpp.
// A winner and its source index are meaningful only in this donor panel.
Decision decide(const Panel &p, Sites live) {
  Decision vote{Id(live.size()), 0, 0};
  if (live.empty())
    return vote;
  std::array<std::pair<Id, Id>, 256> cells;
  for (Id col = 0; col < 6; ++col) {
    Id n = 0;
    for (Id i : live)
      cells[n++] = {p.donors[i].words[col], i};
    std::sort(cells.begin(), cells.begin() + n);
    Id best = 0, first = invalid, value = 0;
    for (Id i = 0, j; i < n; i = j) {
      for (j = i + 1; j < n && cells[j].first == cells[i].first; ++j)
        ;
      if (j - i > best || (j - i == best && cells[i].second < first)) {
        best = j - i;
        first = cells[i].second;
        value = cells[i].first;
      }
    }
    std::erase_if(live, [&](Id i) { return p.donors[i].words[col] != value; });
    if (!col && 2 * best > vote.n) {
      bool page = false, spelling = false;
      for (Id k : live) {
        page |= p.donors[k].page != p.donors[first].page;
        spelling |= p.donors[k].y != p.donors[first].y;
      }
      vote.majority = page && spelling;
    }
    vote.chosen = first + 1;
    if (!value || best == 1)
      break;
  }
  return vote;
}

using Features = std::array<bool, base>;
Features align(const Examples &a, const Examples &b, Id f) {
  Witnesses common;
  bool hidden = false;
  for (Id i = 0; i < a.n; ++i) {
    auto x = a.rows[i];
    for (Id j = 0; j < b.n; ++j) {
      auto y = b.rows[j];
      if (same(x.left, x.far_left, y.left, y.far_left) &&
          same(x.right, x.far_right, y.right, y.far_right)) {
        common.add(i, j);
        hidden |= x.right != f && y.right != f;
      }
    }
  }
  return {common.x != 0, common.twice(), hidden};
}

struct Writing {
  const Frequencies &freq;
  const Profiles &profiles;
  const Followers &followers;
  using Sample = std::array<Examples, folds>;
  Sample examples(Id word, Id left) const {
    return {profiles.elsewhere(word, 0, left),
            profiles.elsewhere(word, 1, left)};
  }

  void issue(const Panel &p, const std::array<Id, tries> &alts,
             std::ostream &out) const {
    const auto &r = p.prompt.cut;
    auto actual = examples(r.x, r.left);
    std::array<Features, 256> witness{};
    Sites common;
    std::vector<Examples> partners;
    for (Id i = 0; i < p.donors.size(); ++i) {
      const auto &d = p.donors[i];
      Id side = 1 - d.page % folds;
      partners.push_back(profiles.elsewhere(d.y, side, r.left));
      if (std::min(actual[side].n, partners.back().n) >= 2) {
        common.push_back(i);
        witness[i] = align(actual[side], partners.back(), d.words[0]);
      }
    }
    for (Id draw = 0; draw < tries; ++draw) {
      Id other = alts[draw];
      Contest c{};
      c.number = r.number;
      c.draw = draw;
      c.other = other;
      if (other) {
        auto alt = examples(other, r.left);
        for (Id h = 0; h < folds; ++h)
          require(actual[h].n == alt[h].n, "Unmatched sample sizes");
        std::array<Sites, arms> yes, no;
        Sites unseen;
        for (Id i : common) {
          const auto &d = p.donors[i];
          require(d.y != other, "Alternative occurs in opening");
          Id f = d.words[0];
          auto aligned = align(alt[1 - d.page % folds], partners[i], f);
          bool fresh = freq.letters.data()[f] && !followers.count(r.x, f) &&
                       !followers.count(other, f);
          if (fresh)
            unseen.push_back(i);
          for (Id j = 0; j < (fresh ? arms : base); ++j) {
            if (witness[i][j % base])
              yes[j].push_back(i);
            if (aligned[j % base])
              no[j].push_back(i);
          }
        }
        c.fallback = decide(p, unseen);
        for (Id j = 0; j < arms; ++j) {
          c.actual[j] = decide(p, yes[j]);
          c.alternative[j] = decide(p, no[j]);
        }
      }
      emit(out, c);
    }
  }
};

void match(const Layout &data, const std::string &split) {
  Frequencies freq(data);
  Profiles profiles(data);
  Followers followers(data);
  Alternatives controls(data, freq, profiles);
  Writing writer{freq, profiles, followers};
  std::ifstream in(data.work / (split + ".panels"), std::ios::binary);
  std::ofstream out(data.work / (split + ".matched"), std::ios::binary);
  require(in && out, "Missing panels or output");
  Panel p;
  Id n = 0;
  std::array<Id, tries> sizes{};
  while (p.next(in)) {
    auto &r = p.prompt.cut;
    if (r.one.width != 1)
      continue;
    auto alts = controls.select(r.x, r.left);
    writer.issue(p, alts, out);
    for (Id i = 0; i < tries; ++i)
      sizes[i] += alts[i] != 0;
    ++n;
  }
  out.close();
  require(bool(out), "Unwritten controls");
  std::cout << n << " eligible, with matches on";
  for (Id n : sizes)
    std::cout << " " << n;
  std::cout << " cuts\n";
}
} // namespace partners

int main(int argc, char **argv) {
  try {
    partners::require(argc == 3, "Usage: matched BASE SPLIT");
    partners::match(partners::Layout(argv[1]), argv[2]);
  } catch (const std::exception &e) {
    std::cerr << e.what() << "\n";
    return 1;
  }
}
