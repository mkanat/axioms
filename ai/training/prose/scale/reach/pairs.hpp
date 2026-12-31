#pragma once
#include "common.hpp"

namespace reach {
constexpr Key pair_key(Id a, Id b) {
  return (Key(std::max(a, b)) << 32) | std::min(a, b);
}
constexpr Id cell(Id a, Id b, Id d) { return d - 1 + (a > b ? distances : 0); }
using Forms = std::array<Mask, 2 * distances>;

struct Record {
  Key key;
  Forms seen;
};

struct PairResults {
  Draws mass = all, known = all, adjacent = all, internal = all, cross = all;
  Draws reverse = all, either = all, nearby = all;
  Draws seam = 0;
};
static_assert(sizeof(PairResults) == 9 * sizeof(Draws));

// Each pair of spellings has an exact key. Neighboring positions are
// compared in both directions. A zero is usable only at the far end.
struct PairTable {
  struct Candidate {
    Key key;
    Id slot, feature;
    Mask group;
  };
  struct Slot {
    Id row, tag;
  };
  std::vector<Record> records;
  std::vector<Slot> slots;
  std::vector<Key> possible;
  std::vector<Mask> singles;
  Id mask;
  std::array<Candidate, 64> batch;
  Id count{};

  static Key bit(Id x) { return 1ull << ((x * 2654435761u) >> 26); }

  Id seek(Key key, Id home) const {
    Id i = home;
    while (slots[i].row &&
           (slots[i].tag != Id(key) || records[slots[i].row - 1].key != key))
      i = (i + 1) & mask;
    return i;
  }

  explicit PairTable(const Questions &input, Id vocabulary)
      : possible(vocabulary), singles(vocabulary) {
    size_t reserve = 0;
    input.each([&](const Probe &, const Question &q) {
      reserve += q.h * q.k + (q.h - 1) * q.h / 2;
    });
    std::vector<Key> keys;
    keys.reserve(reserve);
    input.each([&](const Probe &, const Question &q) {
      q.pairs([&](Id i, Id j) {
        if (std::max(q.w[i], q.w[j]) < vocabulary)
          keys.push_back(pair_key(q.w[i], q.w[j]));
      });
    });
    std::sort(keys.begin(), keys.end());
    keys.erase(std::unique(keys.begin(), keys.end()), keys.end());
    keys.shrink_to_fit();
    size_t capacity = std::bit_ceil(2 * keys.size() + 1);
    require(capacity <= missing, "Pair map too large");
    mask = capacity - 1;
    std::cerr << reserve << " pair questions, " << keys.size()
              << " unique keys, estimate "
              << (capacity * sizeof(Slot) +
                  keys.size() * (sizeof(Record) + sizeof(Key)) +
                  vocabulary * (sizeof(Key) + sizeof(Mask))) /
                     1048576
              << " MiB\n";
    records.resize(keys.size());
    slots.resize(capacity);
    for (Id i = 0; i < keys.size(); ++i) {
      auto key = keys[i];
      auto j = seek(key, mix(key) & mask);
      slots[j] = Slot{i + 1, Id(key)};
      records[i].key = key;
      possible[key >> 32] |= bit(Id(key));
    }
  }

  void drain() {
    for (Id i = 0; i < count; ++i) {
      const auto &p = batch[i];
      auto id = slots[seek(p.key, p.slot)].row;
      if (id)
        records[id - 1].seen[p.feature] |= p.group;
    }
    count = 0;
  }

  void put(const Id *p, Mask group) {
    auto x = *p;
    if (x >= singles.size())
      throw std::runtime_error("Unknown training Mass");
    singles[x] |= group;
    for (Id d = 1; d <= distances; ++d) {
      Id y = p[d];
      if (y >= singles.size())
        throw std::runtime_error("Unknown lookahead Mass");
      auto key = pair_key(x, y);
      if (possible[key >> 32] & bit(Id(key))) {
        Id home = mix(key) & mask;
        __builtin_prefetch(&slots[home]);
        batch[count++] = {key, home, cell(x, y, d), group};
        if (count == batch.size())
          drain();
      }
      if (!y)
        break;
    }
  }
  void end(Mask group) { singles[0] |= group; }
  void finish() { drain(); }

  Forms table(Id a, Id b) const {
    if (std::max(a, b) >= singles.size())
      return {};
    Key key = pair_key(a, b);
    auto id = slots[seek(key, mix(key) & mask)].row;
    require(id > 0, "Missing pair query");
    return records[id - 1].seen;
  }

  std::vector<PairResults> answers(const Questions &questions) const {
    std::vector<PairResults> answers;
    answers.reserve(questions.probes.size());
    Id before = missing;
    std::unordered_map<Id, std::vector<Id>> sites;
    Span given;
    questions.each([&](const Probe &p, const Question &q) {
      if (p.number != before) {
        before = p.number;
        given = questions.given(p);
        sites.clear();
        for (Id i = 0; i < given.size(); ++i)
          sites[given[i]].push_back(i);
      }
      PairResults out;
      for (Id j = 0; j < q.k + q.h; ++j) {
        Id x = q.w[j];
        Mask m = x < singles.size() ? singles[x] : 0;
        if (sites.contains(x))
          m |= local;
        out.known &= expand(m);
        if (j >= q.k)
          out.mass &= expand(m);
      }
      q.pairs([&](Id i, Id j) {
        auto a = q.w[i], b = q.w[j], d = j - i;
        Forms support = table(a, b);
        for (auto x : {a, b}) {
          auto pos = sites.find(x);
          if (pos == sites.end() || !x)
            continue;
          Id y = x == a ? b : a;
          for (Id from : pos->second) {
            auto lim = std::min<size_t>(given.size() - from, q.k + q.h);
            for (Id gap = 1; gap < lim; ++gap) {
              Id actual = given[from + gap];
              if (actual == y)
                support[cell(x, y, gap)] |= local;
              if (!actual)
                break;
            }
          }
          if (a == b)
            break;
        }
        Mask yes = support[cell(a, b, d)];
        if (d == 1)
          out.adjacent &= expand(yes);
        if (i >= q.k)
          out.internal &= expand(yes);
        else {
          if (d == 1)
            out.seam = expand(yes);
          out.cross &= expand(yes);
          Mask opposite = support[cell(b, a, d)];
          out.reverse &= expand(opposite);
          out.either &= expand(yes | opposite);
          Mask near = 0;
          for (Id h = 1; h < q.k + q.h; ++h)
            near |= support[cell(a, b, h)];
          out.nearby &= expand(near);
        }
      });
      out.internal &= out.mass;
      answers.push_back(out);
    });
    return answers;
  }
};
} // namespace reach
