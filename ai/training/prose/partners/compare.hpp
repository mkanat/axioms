// Keep the literal spellings on the two sides in a single occurrence. Counts
// that distinguish comparisons using one row from two independent rows are
// accumulated here. The candidate ending never enters the main alignment.
#pragma once
#include "common.hpp"

namespace partners {
struct Examples {
  std::array<Observation, sample> rows;
  Id n = 0;
};

struct Profiles {
  Map<Id> offsets;
  Map<Observation> evidence;
  Map<std::array<Id, folds>> seen;
  Id limit;
  explicit Profiles(const Layout &data, Id cap = sample)
      : offsets(data.work / "profiles.starts"),
        evidence(data.work / "profiles"), seen(data.work / "profiles.pages"),
        limit(cap) {
    require(offsets.n == seen.n + 1 &&
                Wide(folds) * offsets.data().back() == evidence.n && cap >= 2 &&
                cap <= sample,
            "Bad position sample");
  }

  // A second deterministic draw makes the reduced samples nested. Taking
  // the first k slots directly would privilege the first k article visits.
  static Wide priority(Id position) {
    Wide u = position + 0x243f6a8885a308d3ULL;
    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
    u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;
    return u ^ (u >> 31);
  }
  Examples elsewhere(Id word, Id side, Id excluded, Id also = invalid) const {
    Examples result{};
    if (word >= seen.n)
      return result;
    Wide start = Wide(side) * offsets.data().back() + offsets.data()[word];
    Id n = std::min(seen.data()[word][side], sample);
    Wide cut = 0;
    if (n > limit) {
      std::array<Wide, sample> ranks;
      for (Id j = 0; j < n; ++j)
        ranks[j] = priority(evidence.data()[start + j].position);
      std::nth_element(ranks.begin(), ranks.begin() + limit - 1,
                       ranks.begin() + n);
      cut = ranks[limit - 1];
    }
    for (Id j = 0; j < n; ++j) {
      auto z = evidence.data()[start + j];
      if (n > limit && priority(z.position) > cut)
        continue;
      if (z.left != excluded && z.left != also)
        result.rows[result.n++] = z;
    }
    return result;
  }
};

struct Measure {
  Id sites = 0;
  Id signed_matches = 0, adjacent = 0, joint = 0, cross = 0, both_left = 0,
     both_right = 0, mirror = 0, split = 0, hidden = 0, alphabetic = 0;
  Id shared = 0, moving = 0, repeated = 0;
  Id second = 0, reverse_second = 0, second_other = 0;
  Id first_k = 0, amount_k = 0;
  Id twice_mirror = 0, twice_split = 0, twice_hide = 0;
  Id first_twice = 0, amount_twice = 0;
  Id admitted = 0, follow = 0, follow_mirror = 0;
  Id pair_first = 0, pair_common = 0;
  Id known_first = 0, known_amount = 0;
};

constexpr Id pairs(Id n) { return n * (n - 1) / 2; }

// Distance two is defined only when an intervening position exists. Zero
// itself can agree on a boundary. There is no second boundary beyond it.
inline Id same(Id near_a, Id far_a, Id near_b, Id far_b) {
  return (near_a == near_b) + (near_a && near_b && far_a == far_b);
}

// An alignment can have two disjoint pairs exactly when it uses at least two
// observations on each side. Observations within each spelling already come
// from distinct pages.
struct Witnesses {
  Id x = 0, y = 0;
  void add(Id i, Id j) {
    x |= 1u << i;
    y |= 1u << j;
  }
  bool twice() const { return std::popcount(x) > 1 && std::popcount(y) > 1; }
};

// Record each (origin, signed distance) once, even if it appears many times.
// "Moving" requires a single alphabetic origin to supply at least two
// different distances common to x and y.
struct Columns {
  Id n = 0;
  std::array<Id, 4 * sample> origins, masks;
  void add(Id word, Id at) {
    Id j = 0;
    while (j < n && origins[j] != word)
      ++j;
    if (j == n) {
      origins[n] = word;
      masks[n++] = 0;
    }
    masks[j] |= at;
  }
};

inline Measure compare(const Examples &x, const Examples &y, const Words &words,
                       const Frequencies &freq) {
  Measure score;
  if (x.n < 2 || y.n < 2)
    return score;
  score.sites = x.n * y.n;
  auto letter = freq.letters.data();
  Id f = words[0], g = words[1];
  Columns columns;
  Witnesses aligned, mirror, split, hide;
  for (Id i = 0; i < x.n; ++i) {
    auto a = x.rows[i];
    bool ahead = f && a.right && a.far_right == g;
    score.second += ahead;
    score.reverse_second += f && a.left && a.far_left == g;
    Id equal = 0;
    for (Id j = 0; j < y.n; ++j) {
      auto b = y.rows[j];
      auto c = y.rows[j == y.n - 1 ? 0 : j + 1];
      Id l = same(a.left, a.far_left, b.left, b.far_left);
      Id r = same(a.right, a.far_right, b.right, b.far_right);
      Id u = same(a.left, a.far_left, b.right, b.far_right);
      Id v = same(a.right, a.far_right, b.left, b.far_left);
      Id q = same(a.right, a.far_right, c.right, c.far_right);
      score.signed_matches += l + r;
      score.adjacent += (a.left == b.left && a.right == b.right);
      score.joint += pairs(l + r);
      score.cross += l * r;
      score.both_left += l == 2;
      score.both_right += r == 2;
      score.mirror += u * v;
      score.split += l * q;
      score.hidden += (a.right != f && b.right != f) ? l * r : 0;
      if (l && r) {
        aligned.add(i, j);
        if (a.right != f && b.right != f)
          hide.add(i, j);
        // To lift a missing first word via agreement at +2, the two-sided
        // witness must be independent of that x row and proposed +1.
        score.second_other += !ahead && a.right != f && b.right != f;
      }
      if (u && v)
        mirror.add(i, j);
      if (l && q)
        split.add(i, j);
      equal |= (a.left == b.left) | ((a.right == b.right) << 1) |
               ((a.left && b.left && a.far_left == b.far_left) << 2) |
               ((a.right && b.right && a.far_right == b.far_right) << 3);
      Id al =
          (a.left == b.left && letter[a.left]) +
          (a.left && b.left && a.far_left == b.far_left && letter[a.far_left]);
      Id ar = (a.right == b.right && letter[a.right]) +
              (a.right && b.right && a.far_right == b.far_right &&
               letter[a.far_right]);
      score.alphabetic += al * ar;
    }
    if (equal & 1)
      columns.add(a.left, 1);
    if (equal & 2)
      columns.add(a.right, 2);
    if (equal & 4)
      columns.add(a.far_left, 4);
    if (equal & 8)
      columns.add(a.far_right, 8);
  }
  score.repeated = aligned.twice();
  score.twice_mirror = mirror.twice();
  score.twice_split = split.twice();
  score.twice_hide = hide.twice();
  for (Id i = 0; i < columns.n; ++i) {
    auto n = std::popcount(columns.masks[i]);
    score.shared += n;
    score.moving += n > 1 && letter[columns.origins[i]];
  }
  return score;
}

// The continuation f after y has never followed x. Take another +1, z,
// actually observed after x. Compare f with z by the same two-sided criterion
// used for x and y. Neither f nor z may be supported by a row following x or y.
inline void reciprocal(Measure &score, const Profiles &views, const Examples &x,
                       Id side, Id center, Id partner, Id f) {
  auto after = views.elsewhere(f, side, center, partner);
  if (after.n < 2)
    return;
  std::array<Id, sample> tried;
  Id n = 0;
  for (Id k = 0; k < x.n; ++k) {
    Id z = x.rows[k].right;
    if (!z || z == f ||
        std::find(tried.begin(), tried.begin() + n, z) != tried.begin() + n)
      continue;
    tried[n++] = z;
    auto other = views.elsewhere(z, side, center, partner);
    if (other.n < 2)
      continue;
    score.admitted = 1;
    Witnesses positive, reversed;
    for (Id i = 0; i < after.n; ++i) {
      auto a = after.rows[i];
      for (Id j = 0; j < other.n; ++j) {
        auto b = other.rows[j];
        if (!score.follow && same(a.left, a.far_left, b.left, b.far_left) &&
            same(a.right, a.far_right, b.right, b.far_right))
          positive.add(i, j);
        if (!score.follow_mirror &&
            same(a.left, a.far_left, b.right, b.far_right) &&
            same(a.right, a.far_right, b.left, b.far_left))
          reversed.add(i, j);
      }
      score.follow |= positive.twice();
      score.follow_mirror |= reversed.twice();
      if (score.follow && score.follow_mirror)
        return;
    }
  }
}

struct Evidence {
  Measure measures;
  Id fx = 0, fy = 0, follower = 0, side = 0, preferred = 0;
};

// All rules that compare positions use exactly the same sample. A few other
// rules look at all donors or constrain the usable +1 position directly.
enum Rule {
  Any,
  Pool,
  Signed,
  Joint,
  Across,
  Near,
  Left,
  Right,
  Mirror,
  Split,
  Hide,
  Letters,
  Top,
  Amount,
  Known,
  Popular,
  Raw,
  EvenPool,
  OddPool,
  EvenAcross,
  OddAcross,
  RoleKnown,
  Shared,
  Moving,
  Repeated,
  Second,
  ReverseSecond,
  SecondOther,
  New,
  NewAcross,
  NewSecond,
  FirstK,
  AmountK,
  TwiceMirror,
  TwiceSplit,
  TwiceHide,
  FirstTwice,
  AmountTwice,
  RepeatedKnown,
  NewRepeated,
  Admitted,
  Follow,
  FollowMirror,
  AdmittedTwice,
  Reciprocal,
  ReciprocalMirror,
  PairFirst,
  PairCommon,
  Product,
  ProductRepeated,
  Preferred,
  PreferredRepeated,
  EvenRepeated,
  OddRepeated,
  EvenProduct,
  OddProduct,
  EvenProductRepeated,
  OddProductRepeated,
  EvenAdmittedTwice,
  OddAdmittedTwice,
  EvenReciprocal,
  OddReciprocal,
  ProductMirror,
  ProductSplit,
  ProductHide,
  ProductFirst,
  ProductAmount,
  NRules
};
constexpr std::array<const char *, NRules> labels{"any",
                                                  "pool",
                                                  "signed",
                                                  "joint",
                                                  "across",
                                                  "near",
                                                  "left",
                                                  "right",
                                                  "mirror",
                                                  "split",
                                                  "hide",
                                                  "letters",
                                                  "top",
                                                  "amount",
                                                  "known",
                                                  "popular",
                                                  "raw",
                                                  "even_pool",
                                                  "odd_pool",
                                                  "even_across",
                                                  "odd_across",
                                                  "role_known",
                                                  "shared",
                                                  "moving",
                                                  "repeated",
                                                  "second",
                                                  "reverse_second",
                                                  "second_other",
                                                  "new",
                                                  "new_across",
                                                  "new_second",
                                                  "first_k",
                                                  "amount_k",
                                                  "twice_mirror",
                                                  "twice_split",
                                                  "twice_hide",
                                                  "first_twice",
                                                  "amount_twice",
                                                  "repeated_known",
                                                  "new_repeated",
                                                  "admitted",
                                                  "follow",
                                                  "follow_mirror",
                                                  "admitted_twice",
                                                  "reciprocal",
                                                  "reciprocal_mirror",
                                                  "pair_first",
                                                  "pair_common",
                                                  "product",
                                                  "product_repeated",
                                                  "preferred",
                                                  "preferred_repeated",
                                                  "even_repeated",
                                                  "odd_repeated",
                                                  "even_product",
                                                  "odd_product",
                                                  "even_product_repeated",
                                                  "odd_product_repeated",
                                                  "even_admitted_twice",
                                                  "odd_admitted_twice",
                                                  "even_reciprocal",
                                                  "odd_reciprocal",
                                                  "product_mirror",
                                                  "product_split",
                                                  "product_hide",
                                                  "product_first",
                                                  "product_amount"};
using Membership = std::array<Wide, 2>;
static_assert(NRules <= 128 && labels.back());

inline bool count_pairs(Rule rule) {
  return rule == Product || rule == ProductRepeated || rule == EvenProduct ||
         rule == OddProduct || rule == EvenProductRepeated ||
         rule == OddProductRepeated || rule == ProductMirror ||
         rule == ProductSplit || rule == ProductHide || rule == ProductFirst ||
         rule == ProductAmount;
}

struct Fraction {
  Wide n = 0, d = 1;
  std::strong_ordering operator<=>(const Fraction &b) const {
    return n * b.d <=> b.n * d;
  }
  bool operator==(const Fraction &b) const { return n * b.d == b.n * d; }
};

inline Fraction evaluate(Rule rule, const Donor &d, const Evidence &e) {
  auto &s = e.measures;
  if (rule == Any)
    return {d.y != 0};
  if (!s.sites)
    return {};
  switch (rule) {
  case Pool:
    return {1};
  case Signed:
    return {s.signed_matches, s.sites};
  case Joint:
    return {s.joint != 0};
  case Across:
    return {s.cross != 0};
  case Near:
    return {s.adjacent != 0};
  case Left:
    return {s.both_left != 0};
  case Right:
    return {s.both_right != 0};
  case Mirror:
    return {s.mirror != 0};
  case Split:
    return {s.split != 0};
  case Hide:
    return {s.hidden != 0};
  case Letters:
    return {s.alphabetic != 0};
  case Top:
    return {s.cross, s.sites};
  case Amount:
    return {std::min(e.fx, e.fy), std::max(e.fx, e.fy)};
  case Known:
  case Product:
    return {e.follower != 0};
  case Popular:
    return {e.follower};
  case Raw:
    return {s.cross};
  case EvenPool:
    return {e.side == 0};
  case OddPool:
    return {e.side == 1};
  case EvenAcross:
    return {e.side == 0 && s.cross};
  case OddAcross:
    return {e.side == 1 && s.cross};
  case RoleKnown:
    return {s.cross && e.follower};
  case Shared:
    return {s.shared};
  case Moving:
    return {s.moving != 0};
  case Repeated:
    return {s.repeated};
  case Second:
    return {s.second != 0};
  case ReverseSecond:
    return {s.reverse_second != 0};
  case SecondOther:
    return {s.second && s.second_other};
  case New:
    return {!e.follower};
  case NewAcross:
    return {!e.follower && s.cross};
  case NewSecond:
    return {!e.follower && s.second};
  case FirstK:
    return {s.first_k};
  case AmountK:
    return {s.amount_k};
  case TwiceMirror:
    return {s.twice_mirror};
  case TwiceSplit:
    return {s.twice_split};
  case TwiceHide:
    return {s.twice_hide};
  case FirstTwice:
    return {s.first_twice};
  case AmountTwice:
    return {s.amount_twice};
  case RepeatedKnown:
  case ProductRepeated:
    return {s.repeated && e.follower};
  case NewRepeated:
    return {s.repeated && !e.follower};
  case Admitted:
    return {s.admitted};
  case Follow:
    return {s.follow};
  case FollowMirror:
    return {s.follow_mirror};
  case AdmittedTwice:
    return {s.admitted && s.repeated};
  case Reciprocal:
    return {s.follow && s.repeated};
  case ReciprocalMirror:
    return {s.follow_mirror && s.repeated};
  case PairFirst:
    return {s.pair_first};
  case PairCommon:
    return {s.pair_common};
  case Preferred:
    return {e.preferred};
  case PreferredRepeated:
    return {e.preferred && s.repeated};
  case EvenRepeated:
  case OddRepeated:
    return {e.side == (rule == OddRepeated) && s.repeated};
  case EvenProduct:
  case OddProduct:
    return {e.side == (rule == OddProduct) && e.follower};
  case EvenProductRepeated:
  case OddProductRepeated:
    return {e.side == (rule == OddProductRepeated) && s.repeated && e.follower};
  case EvenAdmittedTwice:
  case OddAdmittedTwice:
    return {e.side == (rule == OddAdmittedTwice) && s.admitted && s.repeated};
  case EvenReciprocal:
  case OddReciprocal:
    return {e.side == (rule == OddReciprocal) && s.follow && s.repeated};
  case ProductMirror:
    return {e.follower && s.twice_mirror};
  case ProductSplit:
    return {e.follower && s.twice_split};
  case ProductHide:
    return {e.follower && s.twice_hide};
  case ProductFirst:
    return {s.known_first};
  case ProductAmount:
    return {s.known_amount};
  default:
    throw std::runtime_error("Unknown comparison");
  }
}
} // namespace partners
