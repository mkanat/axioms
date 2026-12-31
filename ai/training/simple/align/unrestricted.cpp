// Enumerate every positive spelling comparison for each active question.
// An inverted list only skips alternatives with a provable score of zero.
#include "align.hpp"
using namespace articles;
namespace {
enum MethodId {
  all_places,
  all_bag,
  all_start,
  all_numbers,
  all_uppercase,
  all_single,
  all_pair,
  all_seldom,
  all_anywhere,
  all_count,
  all_positioned,
  methods
};
constexpr Wide rank(Id a, Id b = 0, Id c = 0, Id d = 0) {
  return (Wide(a) << 36) | (Wide(b) << 16) | (c << 8) | d;
}
struct Winner {
  Wide best = 0;
  Id index = none, ties = 0;
  void offer(Wide value, Id i) {
    if (!value || value < best)
      return;
    if (value > best) {
      best = value;
      index = i;
      ties = 1;
    } else {
      ++ties;
      index = std::min(index, i);
    }
  }
};
struct Record {
  Id j = 0, n = 0;
  std::array<Winner, methods> votes;
};
static_assert(sizeof(Record) == 8 + 16 * methods);
struct Item {
  Id begin, n, strength, flags;
};
constexpr Id is_pair = 1u << 25, initial = 1u << 26;
Id lexical(const Row &row, Id word) {
  for (auto z : row.first)
    if ((z.value & form) == word)
      return (z.value & (numeric | marked)) | (z.at == 0 ? initial : 0u);
  throw std::runtime_error("Missing first occurrence");
}
struct Index {
  std::vector<Id> target;
  std::vector<std::vector<Item>> lists;
  Index(const Rows &en, const Rows &s, const std::vector<uint8_t> &mask,
        const Path &path)
      : lists(s.size()) {
    std::ofstream out(path, std::ios::binary);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    Origins positions(en, s);
    const auto &all = positions.events;
    target.reserve(2 * en.tokens);
    for (Id a = 0; a < all.size();) {
      Wide key = all[a] >> row_bits;
      Id b = a + 1;
      while (b < all.size() && (all[b] >> row_bits) == key)
        ++b;
      Id k = a;
      while (k < b && (all[k] & address) < en.size())
        ++k;
      if (k > a && k < b) {
        Id first = target.size();
        Id strength = en.size() + s.size() + 1 - (b - a);
        bool used = false;
        for (Id x = k; x < b; ++x) {
          Id j = (all[x] & address) - en.size();
          if (!mask[j])
            continue;
          used = true;
          Id flags = key > form ? is_pair : lexical(s[j], key);
          lists[j].push_back({first, k - a, strength, flags});
        }
        if (used) {
          for (Id x = a; x < k; ++x) {
            Id i = all[x] & address;
            Id flags = key > form ? 0 : lexical(en[i], key);
            target.push_back(i | flags);
          }
          Wide support = (key << row_bits) | strength;
          out.write(reinterpret_cast<const char *>(&support), 8);
        }
      }
      a = b;
    }
    out.close();
    for (auto &list : lists)
      std::ranges::sort(list, {}, &Item::strength);
  }
};
struct Evidence {
  Id word_peak = 0, pair_peak = 0;
  uint8_t words = 0, pairs = 0, number_count = 0, cap_count = 0;
  Id total() const { return Id(words) + pairs; }
  Id peak() const { return std::max(word_peak, pair_peak); }
};
struct Leader {
  Wide top = 0;
  std::vector<Id> tied;
  void enter(Wide score, Id i) {
    if (score < top)
      return;
    if (score > top) {
      tied.clear();
      top = score;
    }
    tied.push_back(i);
  }
};
struct Search {
  const Rows &en;
  const Index &index;
  std::vector<Id> at;
  std::vector<Evidence> available;
  Search(const Rows &a, const Rows &b, const Index &table)
      : en(a), index(table), at(std::max(a.vocabulary, b.vocabulary) + 1, none),
        available(a.size()) {}
  void gather(const Item &p, Record &out, const Row &q) {
    // Postings arrive in increasing strength, so the latest observation
    // of either type is always the strongest of that type.
    if (p.flags & is_pair) {
      for (Id x = p.begin; x < p.begin + p.n; ++x) {
        auto &z = available[index.target[x]];
        ++z.pairs;
        z.pair_peak = p.strength;
      }
    } else {
      for (Id x = p.begin; x < p.begin + p.n; ++x) {
        Id token = index.target[x];
        Id i = token & address;
        auto &z = available[i];
        ++z.words;
        z.word_peak = p.strength;
        z.cap_count += bool(p.flags & token & marked);
        z.number_count += bool(p.flags & token & numeric);
        if (p.flags & token & initial) {
          Id k = 1;
          const auto &t = en[i];
          while (k < q.size() && k < t.size() && q[k] && q[k] == t[k])
            ++k;
          out.votes[all_start].offer(rank(k), i);
        }
      }
    }
  }
  Record choose(const Row &q, Id j) {
    Record out;
    out.j = j;
    if (index.lists[j].empty())
      return out;
    for (const auto &p : index.lists[j])
      gather(p, out, q);
    Leader all, singletons;
    auto &votes = out.votes;
    for (Id i = 0; i < en.size(); ++i) {
      const auto &z = available[i];
      if (!z.words)
        continue;
      ++out.n;
      Id w = z.words, n = z.total(), r = z.peak();
      votes[all_bag].offer(rank(w), i);
      votes[all_numbers].offer(rank(z.number_count), i);
      votes[all_uppercase].offer(rank(z.cap_count), i);
      votes[all_single].offer(rank(w, z.word_peak, w), i);
      if (z.pairs)
        votes[all_pair].offer(rank(z.pairs, z.pair_peak, w), i);
      votes[all_seldom].offer(rank(r, n, w), i);
      votes[all_anywhere].offer(rank(n, r, w), i);
      votes[all_count].offer(rank(n, w), i);
      all.enter(rank(n, r), i);
      singletons.enter(rank(w, z.word_peak), i);
    }
    // Displacements break ties only. Compute them on the complete
    // tied set after the two higher-priority comparisons.
    for (auto t : q.first)
      at[t.value & form] = t.at;
    auto finish = [&](const Leader &old, Winner &result) {
      for (Id i : old.tied) {
        const auto d = Displacements(en[i], q, at);
        result.offer(old.top | (d.forward << 8) | d.common, i);
      }
    };
    finish(all, votes[all_places]);
    finish(singletons, votes[all_positioned]);
    for (auto t : q.first)
      at[t.value & form] = none;
    std::ranges::fill(available, Evidence{});
    return out;
  }
};
void run(const Path &folder, const Path &active, const Path &output,
         bool hidden) {
  Rows en(folder / "en", hidden), s(folder / "simple", hidden);
  std::string mode = hidden ? "hidden" : "visible";
  std::vector<uint8_t> mask(s.size());
  std::ifstream f(active, std::ios::binary);
  require(bool(f.read(reinterpret_cast<char *>(mask.data()), mask.size())) &&
              f.peek() == EOF,
          "Invalid active mask");
  Index index(en, s, mask, output / (mode + ".support"));
  std::ofstream out(output / mode, std::ios::binary);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  Search study(en, s, index);
  for (Id j = 0; j < s.size(); ++j)
    if (mask[j]) {
      Record r = study.choose(s[j], j);
      out.write(reinterpret_cast<const char *>(&r), sizeof(r));
    }
  out.close();
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4,
          "Expected positions, destination and active question file");
  for (bool hidden : {false, true})
    run(argv[1], argv[3], argv[2], hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
