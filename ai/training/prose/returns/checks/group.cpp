// Keep the proposed phrases fixed. Vary which contributions count together.
// This program can see only the prefix, training rows and earlier decisions.
#include "../shared.hpp"
#include <iostream>
#include <numeric>
#include <tuple>

namespace check {
using namespace returns;
enum Rule { literal, position, marked_mass, written, offset, identity, ways };
constexpr Id mark = 1u << 31;
using Family = std::array<Reply, ways>;
struct Decision {
  Id origin, n, flags;
  Reply answer;
};
struct Panel {
  std::array<Decision, ways> choices;
  Reply late;
};
struct Trial {
  Id i;
  Panel whole, columns;
};
static_assert(sizeof(Trial) == 484);

struct Expected {
  Pair a;
  Id n, votes, flags;
  Reply chosen, plain, late;
};
static_assert(sizeof(Expected) == 112);

struct Proposal {
  Pair a{};
  bool ambiguity = false;
  Family words{};
  bool marked(Id rule) const {
    return rule != literal && a.w && (rule == identity || !a.unchanged());
  }
};

auto primary(const Pair &a) {
  return std::pair{!a.joined(), -int64_t(a.left + a.right + a.start())};
}
auto order(const Pair &a) {
  return std::tuple{primary(a), a.h,           a.v + a.w,
                    a.w,        -int64_t(a.x), -int64_t(a.y)};
}

Proposal propose(Span train, Span prompt, Id i, Id p,
                 std::span<const Pair> alternatives) {
  Proposal d;
  auto raw = after(train, p);
  d.words.fill(raw);
  if (alternatives.empty()) {
    d.a = {i, p, 0, 0, 0, 0, 0, 0, horizon, 0};
    return d;
  }
  auto &a = d.a;
  a = *std::ranges::min_element(alternatives, {}, order);
  for (const Pair &other : alternatives) {
    d.ambiguity |= primary(a) == primary(other) &&
                   std::tie(a.x, a.w, a.v, a.h) !=
                       std::tie(other.x, other.w, other.v, other.h);
  }
  require(a.x + a.w <= prompt.size() && a.h < horizon && a.w && a.v &&
              a.p + a.h + a.v < train.size(),
          "Bad exchange");
  bool same = std::ranges::equal(prompt.subspan(a.x, a.w),
                                 train.subspan(a.p + a.h + 1, a.v));
  require(a.unchanged() == same, "Changed spelling flag");
  Reply actual{};
  std::copy_n(raw.begin(), a.h, actual.begin());
  for (Id u = a.h; u < horizon; ++u) {
    if (u < a.h + a.w)
      actual[u] = prompt[a.x + u - a.h];
    else {
      Id k = p + u + 1 + a.v - a.w;
      if (k >= train.size())
        throw std::runtime_error("No paragraph end");
      actual[u] = train[k];
      if (!actual[u])
        break;
    }
  }
  d.words.fill(actual);
  d.words[literal] = raw;
  for (Id k = 0; k < a.w && a.h + k < horizon; ++k) {
    Id u = a.h + k;
    d.words[identity][u] = mark + a.x + k;
    if (!same) {
      d.words[position][u] = mark + a.x + k;
      d.words[marked_mass][u] = mark + actual[u];
      d.words[offset][u] = mark + k;
    }
  }
  return d;
}

template <class Key> bool retain(std::vector<Id> &active, const Key &key) {
  // Sort by candidate then by input rank. Pick the largest contiguous
  // group, retaining the earliest contributing origin in a tie.
  std::sort(active.begin(), active.end(), [&](Id a, Id b) {
    if (key(a) == key(b))
      return a < b;
    return key(a) < key(b);
  });
  Id best = 0, n = 0;
  bool tied = false;
  for (Id k = 0; k < active.size();) {
    Id stop = k + 1;
    while (stop < active.size() && key(active[k]) == key(active[stop]))
      ++stop;
    if (stop - k > n) {
      n = stop - k;
      best = k;
      tied = false;
    } else if (stop - k == n) {
      tied = true;
      if (active[k] < active[best])
        best = k;
    }
    k = stop;
  }
  active.erase(active.begin() + best + n, active.end());
  active.erase(active.begin(), active.begin() + best);
  return tied;
}

using Sites = std::span<const Proposal>;
Decision tally(Sites rows, Id rule, bool columns, std::vector<Id> &live) {
  live.resize(rows.size());
  std::iota(live.begin(), live.end(), 0);
  bool tied = false;
  if (columns) {
    for (Id c = 0; c < horizon && live.size() > 1; ++c)
      tied |= retain(live, [&](Id k) { return rows[k].words[rule][c]; });
  } else {
    tied = retain(live,
                  [&](Id k) -> const Reply & { return rows[k].words[rule]; });
  }
  const auto &d = rows[live.front()];
  const auto &chosen = rule == literal ? d.words[literal] : d.words[written];
  bool any = false, all = true, alternate = false;
  for (Id k : live) {
    bool moved = rows[k].marked(rule);
    any |= moved;
    all &= moved;
    alternate |= rule != literal && rows[k].words[written] != chosen;
  }
  Id flags = d.marked(rule) + 2 * any + 4 * tied + 8 * d.a.unchanged() +
             16 * (d.a.h + d.a.w > horizon) +
             32 * (d.words[written] != d.words[literal]) + 64 * alternate +
             128 * all + 256 * d.ambiguity;
  return {d.a.p, Id(live.size()), flags, chosen};
}

Panel panel(Sites rows, bool columns, std::vector<Id> &live) {
  Panel result;
  for (Id k = 0; k < ways; ++k) {
    result.choices[k] = tally(rows, k, columns, live);
    if (k == literal)
      result.late = rows[live.front()].words[written];
  }
  return result;
}

void verify(Sites sites, Id i, const Panel &a, const Expected &e) {
  const auto &r = a.choices[position];
  const auto &b = a.choices[literal];
  Id flags = (r.flags & 1) + 2 * bool(r.flags & 4) + 4 * bool(r.flags & 256);
  if (e.a.number != i || e.n != sites.size() || e.votes != r.n ||
      e.a.p != r.origin || e.flags != flags || e.chosen != r.answer ||
      e.plain != b.answer || e.late != a.late)
    throw std::runtime_error("Parent disagreement on request " +
                             std::to_string(i));
}

struct Ledger {
  Text train, target;
  File<Literal> original;
  File<Id> sites;
  File<Pair> input;
  File<Expected> whole, columns;
  explicit Ledger(Source s)
      : train(s.index()), target(s.target()),
        original(s.table("literal", "one")),
        sites(s.table("literal", "one.witnesses")),
        input(name(s, "one", "pairs")), whole(name(s, "one", "all")),
        columns(name(s, "one", "all_columns")) {
    require(original.size() == target.tokens() &&
                whole.size() == columns.size(),
            "Wrong opening count");
  }

  void run(const Path &dest) const {
    Binary stream(dest);
    std::vector<Proposal> donors;
    std::vector<Id> live;
    Id row = 0;
    size_t offset = 0, z = 0, r = 0, visits = 0;
    for (Id i = 0; i < target.tokens(); ++i) {
      auto d = original[i];
      size_t start = offset;
      offset += d.count();
      if (z == input.size() || input[z].number != i)
        continue;
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Span prefix = target.row(row).first(i + 3 + row - target.starts[row]);
      donors.clear();
      for (size_t j = start; j < offset; ++j) {
        Id p = sites[j];
        size_t a = z;
        while (z < input.size() && input[z].number == i && input[z].p == p)
          ++z;
        donors.push_back(propose(train.words.view(), prefix, i, p,
                                 input.view().subspan(a, z - a)));
      }
      require(!donors.empty(), "Empty voting set");
      Trial t{i, panel(donors, false, live), panel(donors, true, live)};
      verify(donors, i, t.whole, whole[r]);
      verify(donors, i, t.columns, columns[r]);
      require(t.whole.choices[literal].origin == d.whole &&
                  t.columns.choices[literal].origin == d.column,
              "Different literal winners");
      stream.add(t);
      visits += donors.size();
      ++r;
    }
    stream.close();
    require(offset == sites.size() && z == input.size() && r == whole.size(),
            "Inconsistent grouping files");
    std::cout << target.tokens() << " cuts, " << r << " eligible, " << visits
              << " donor votes, " << input.size() << " pairs\n";
  }
};
} // namespace check
int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::runtime_error("Expected base split output");
  check::Ledger({argv[1], argv[2]}).run(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
