// Restrict rows of a training alignment using only visible article Masses
// and Collections, then ask the same column questions.
#include "restrict.hpp"
#include "origins.hpp"
#include "unrelated.hpp"
#include <unordered_set>
using namespace history;

struct Inventory {
  std::unordered_set<Id> seen;
  std::unordered_map<Wide, std::vector<Id>> pairs;
  void clear() {
    seen.clear();
    pairs.clear();
  }
  static Wide key(Id a, Id b) { return (Wide(a) << 32) | b; }
  void add(View words, Id first, Id stop, Id) {
    for (Id p = first; p < stop; ++p) {
      seen.insert(words[p]);
      if (words[p - 1])
        pairs[key(words[p - 1], words[p])].push_back(p);
    }
  }
  Id width(View words, const Tail &answer, Id need) const {
    if (need > horizon || !answer[1])
      return 0;
    auto it = pairs.find(key(answer[0], answer[1]));
    if (it == pairs.end())
      return 0;
    Id best = 0;
    for (Id p : it->second) {
      Id n = 2;
      while (n < horizon && answer[n] && p + n - 1 < words.size() &&
             words[p + n - 1] == answer[n])
        ++n;
      best = std::max(best, n);
      if (best == horizon)
        break;
    }
    return best >= need ? best : 0;
  }
  Id separate(const Tail &answer, Id need) const {
    Id w = 0;
    while (w < horizon && answer[w] && seen.contains(answer[w]))
      ++w;
    return w >= need ? w : 0;
  }
};

struct Candidate {
  Id origin, first;
  Tail reply;
  std::array<unsigned char, Criteria> evidence{};
};

struct Table {
  Inventory earlier, within, synthetic, outside;
  File<Id> counts;
  Unrelated foreign;
  Marks letters;
  std::vector<Id> support;
  Vote voter;
  Match retained;
  std::vector<Candidate> candidates;
  explicit Table(const Files &f, View train, Marks flags)
      : counts(f.index() / "counts"), foreign(f, train), letters(flags),
        support(counts.size()) {}

  void add(Id p, View visible, View shuffled) {
    auto train = foreign.text;
    auto answer = read(train, p);
    ++support[answer[0]];
    candidates.push_back({p, answer[0], answer});
    auto &s = candidates.back().evidence;
    Id need = horizon + 1;
    for (Id i = 0; i < horizon && answer[i]; ++i) {
      Id x = answer[i];
      if (!letters[x])
        continue;
      if (need > horizon)
        need = std::max(2u, i + 1);
      if (!i) {
        s[MassE] = earlier.seen.contains(x);
        s[MassU] = outside.seen.contains(x);
      }
      if (counts[x + 1] - counts[x] < 4096) {
        s[RareAll] = 1;
        s[RareE] |= earlier.seen.contains(x);
        s[RareP] |= within.seen.contains(x);
        s[RareU] |= outside.seen.contains(x);
      }
    }
    s[PhraseE] = earlier.width(visible, answer, need);
    s[PhraseP] = within.width(visible, answer, need);
    s[PhraseS] = synthetic.width(shuffled, answer, need);
    s[PhraseU] = outside.width(train.first(foreign.next), answer, need);
    s[AnyOrderE] = earlier.separate(answer, need);
    s[PhraseJ] = std::max(s[PhraseE], s[PhraseP]);
    s[RareJ] = s[RareE] || s[RareP];
    s[PhraseETop] = s[PhraseE];
    s[PhraseJTop] = s[PhraseJ];
    s[RareETop] = s[RareE];
    s[RareJTop] = s[RareJ];
  }

  // Compare the same slot across all matching training rows. A bit set
  // at k, k+5, or k+10 marks an alternative alphabetic Mass with no
  // further condition, both neighbors fixed, or all other positions fixed.
  Id variation(Id origin) const {
    auto chosen =
        std::find_if(candidates.begin(), candidates.end(),
                     [&](const auto &x) { return x.origin == origin; });
    require(chosen != candidates.end(), "Missing training column ballot");
    auto &a = chosen->reply;
    Id flags = 0;
    for (auto &x : candidates) {
      if (x.origin == origin)
        continue;
      auto &b = x.reply;
      Id different = 0;
      for (Id i = 0; i < horizon; ++i)
        different += (a[i] != b[i]) << i;
      for (Id i = 0; i + 1 < horizon && a[i + 1]; ++i) {
        if (!letters[a[i]] || !letters[b[i]])
          continue;
        if (a[i] == b[i]) {
          flags |= 1u << (i + 15);
          continue;
        }
        flags |= 1u << i;
        if ((!i || a[i - 1] == b[i - 1]) && a[i + 1] == b[i + 1])
          flags |= 1u << (i + 5);
        if (different == (1u << i))
          flags |= 1u << (i + 10);
      }
    }
    return flags;
  }

  void ballot(prose::Binary &out, Id n, Reply t) {
    std::array<unsigned char, Criteria> best{};
    Id eligible = 0;
    for (auto &x : candidates) {
      if (support[x.first] == t.first_votes)
        ++eligible;
      else
        std::fill(x.evidence.begin() + PhraseETop, x.evidence.end(), 0);
      for (Id k = 0; k < Criteria; ++k)
        best[k] = std::max(best[k], x.evidence[k]);
    }
    require(eligible, "No maximum support witness");
    for (Id k = 0; k < Criteria; ++k) {
      if (!best[k])
        continue;
      retained.reset();
      bool kept = false;
      for (auto &x : candidates)
        if (x.evidence[k] == best[k]) {
          retained.add(t.width, {x.origin, 0});
          kept |= x.origin == t.column;
        }
      Id kept_n = retained.sites.size();
      if (kept_n == (k >= PhraseETop ? eligible : t.n))
        continue;
      auto r = voter.tally(foreign.text, retained, {});
      Id x = foreign.text[r.column + 1];
      require(k < PhraseETop || support[x] == t.first_votes,
              "Lost maximum-support Mass");
      out.add(Filter{n, r.column, std::uint16_t(kept_n),
                     std::uint16_t(support[x]), static_cast<unsigned char>(k),
                     best[k], kept,
                     static_cast<unsigned char>(earlier.seen.contains(x) +
                                                2 * within.seen.contains(x))});
    }
    for (auto &x : candidates)
      support[x.first] = 0;
    candidates.clear();
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  File<Id> train(f.index() / "text"), permuted(f.source("permuted"));
  Records<Reply> one(f.table("literal", "one"));
  Records<Counterpart> sources(f.source("sources"));
  Records<Id> sites(f.table("literal", "one.witnesses"));
  Input in(f);
  Table table(f, train.view(), in.letters);
  prose::Binary out(f.path("filters")), mobility(f.path("mobility"));
  Id n = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r)) {
      table.earlier.clear();
      table.synthetic.clear();
    }
    table.within.clear();
    table.foreign.start(sources.get(), table.outside);
    for (Id p = start; p < in.stop(r); ++p, ++n) {
      auto visible = in.text.first(p + 1);
      table.within.add(visible, p, p + 1, r);
      auto t = one.get();
      if (t.count() < 2)
        mobility.add(Id{});
      if (!t.count())
        continue;
      if (t.n == 1) {
        require(sites.get() == t.column, "Single witness mismatch");
        continue;
      }
      for (Id j = 0; j < t.n; ++j)
        table.add(sites.get(), visible, permuted.view().first(start));
      mobility.add(table.variation(t.column));
      table.ballot(out, n, t);
    }
    table.earlier.add(in.text.first(in.stop(r)), start, in.stop(r), r);
    table.synthetic.add(permuted.view().first(in.stop(r)), start, in.stop(r),
                        r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens(), "Incomplete alternative scan");
  out.close();
  mobility.close();
  sites.close();
  one.close();
  sources.close();
}
