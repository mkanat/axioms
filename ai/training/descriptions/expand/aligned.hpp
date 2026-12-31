// Observe a short row D, an opening P, and the continuation at a
// corresponding position in another article's longer row.
#pragma once
#include "../write/table.hpp"
#include <tuple>

namespace expand {
using namespace descriptions;
using prose::horizon;
using prose::Reply;

struct Request {
  Id number;
  Seq description, opening;
};
inline bool read(std::istream &in, Request &q) {
  Id short_n, long_n;
  if (!(in >> q.number)) {
    require(in.eof(), "Missing request number");
    return false;
  }
  require(bool(in >> short_n >> long_n) && short_n && short_n <= 65535 &&
              long_n <= 65535,
          "Invalid input");
  q.description.resize(short_n);
  q.opening.resize(long_n);
  for (auto *v : {&q.description, &q.opening})
    for (auto &w : *v)
      require(bool(in >> w) && w && w != missing, "Missing or invalid Mass");
  return true;
}

inline Reply following(Span line, Id cut) {
  if (!(cut <= line.size()))
    throw std::runtime_error("Cut beyond paragraph");
  Reply a{};
  auto out = line.subspan(cut);
  std::ranges::copy(out.first(std::min(out.size(), size_t(horizon))),
                    a.begin());
  return a;
}

// The two descriptions have the exact same words to the left and right of
// one interval. For an exact match both widths are zero.
struct Change {
  Id page = missing, left = 0, x = 0, y = 0;
  bool exact() const { return !x; }
};

enum Mode : Id { literal, after, before };
struct Plan {
  Change change{};
  Id cut = 0;
  Mode mode = literal;
};
struct ReplyFrom {
  Plan plan{};
  Id suffix = 0, sites = 0, votes = 0, tied = 0;
  bool absent() const { return plan.change.page == missing; }
};
static_assert(sizeof(ReplyFrom) == 10 * sizeof(Id));

// Return the beginning of the first changed placement inside the
// continuation if it exists. A change straddling the cut starts at 0.
struct Transfer {
  Seq words;
  Seq at;
  void replace(Span old, Span y, Span x, Id start) {
    require(!x.empty() && !y.empty() && start <= old.size(),
            "Invalid replacement");
    words.clear();
    at.clear();
    words.insert(words.end(), old.begin(), old.begin() + start);
    for (Id j = start; j < old.size();) {
      if (j + y.size() <= old.size() && old[j] == y[0] &&
          same(y, old.subspan(j, y.size()))) {
        at.push_back(words.size());
        words.insert(words.end(), x.begin(), x.end());
        j += y.size();
      } else
        words.push_back(old[j++]);
    }
  }
  Id first(Id cut, Id width) const {
    for (Id p : at)
      if (p + width > cut && p < cut + horizon)
        return p > cut ? p - cut : 0;
    return missing;
  }
};

struct Texts {
  Positions prose, shorts;
  Articles owners, pairs;
  explicit Texts(Path base)
      : prose(base / "source", limit), shorts(base / "short", missing),
        owners(prose.rows), pairs(shorts.rows) {
    require(prose.rows.rows() == shorts.rows.rows(), "Distinct article orders");
  }
  Span row(Id i) const { return prose.rows.row(i); }
  Span topic(Id i) const { return shorts.rows.row(i); }
  Span apply(const Request &q, const Plan &plan, Transfer &aux) const {
    auto d = plan.change;
    auto p = row(d.page);
    if (d.exact() || plan.mode == literal) {
      aux.at.clear();
      return p;
    }
    auto x = Span(q.description).subspan(d.left, d.x);
    auto y = topic(d.page).subspan(d.left, d.y);
    aux.replace(p, y, x, plan.mode == before ? 0 : plan.cut);
    return aux.words;
  }
};

class Descriptions {
  static constexpr Id widest = 6;
  const Texts &data;
  std::vector<Change> choices;
  // All articles sharing the specified words, with a possible right boundary.
  Span positions(Span q, bool end) const {
    if (q.empty())
      return {};
    auto r = data.shorts.match(q);
    if (r.width != q.size())
      return {};
    return end ? matching(r.hits, data.shorts.text, r.width, 0) : r.hits;
  }
  void exact(Span d) {
    auto t = data.shorts.text;
    for (Id p : positions(d, true)) {
      if (!t[p - 1])
        choices.push_back({data.pairs.at(p)});
    }
  }
  void interval(Span d, Id a, Id x) {
    Span left = d.first(a), right = d.subspan(a + x);
    auto l = positions(left, false), r = positions(right, true);
    if ((a && l.empty()) || (!right.empty() && r.empty()))
      return;
    bool from_right = !a || (!right.empty() && r.size() < l.size());
    auto text = data.shorts.text;
    for (Id p : (from_right ? r : l)) {
      if (!from_right && text[p - 1])
        continue;
      Id page = data.pairs.at(p);
      auto train = data.topic(page);
      Id shared = d.size() - x;
      if (train.size() <= shared || train.size() > shared + widest)
        continue;
      if (!same(left, train.first(a)) || !same(right, train.last(right.size())))
        continue;
      Id y = train.size() - shared;
      if (!same(d.subspan(a, x), train.subspan(a, y)))
        choices.push_back({page, a, x, y});
    }
  }

public:
  explicit Descriptions(const Texts &t) : data(t) {}
  std::span<const Change> find(Span d, bool different = false) {
    require(!d.empty(), "Empty query");
    choices.clear();
    if (!different)
      exact(d);
    for (Id x = 1; choices.empty() && x < d.size() && x <= widest; ++x)
      for (Id a = 0; a + x <= d.size(); ++a)
        interval(d, a, x);
    // One vote per article. A repeated stretch can permit several
    // boundaries at the same total agreement. Prefer support on both sides.
    auto order = [&](Change c) {
      Id right = d.size() - c.left - c.x;
      return std::tuple{c.page, missing - std::min(c.left, right), c.left};
    };
    std::ranges::sort(choices, {}, order);
    auto tail = std::ranges::unique(choices, {}, &Change::page);
    choices.erase(tail.begin(), tail.end());
    return choices;
  }
};
} // namespace expand
