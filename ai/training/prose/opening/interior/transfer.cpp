// Apply the earlier interior comparisons to the 2026 paragraph ballots.
// This pass sees only the prompt, the training texts and signed decisions.
#include "../ballots.hpp"
// Include after the prose definitions. The earlier study has its own Text.
#include "../../../recurrence/interior/compare.hpp"

namespace transport {
using prose::File, prose::Path, prose::Reply, prose::Source, prose::Span,
    prose::Written, prose::require;
using Entry = interior::Site;
using Group = std::vector<Entry>;
constexpr Id methods = 19;
struct Forecast {
  Id number, row, cut, width, a, z, n, top, step, best, left, right;
  std::array<Id, methods> winners;
  std::array<Reply, methods> replies;
};
static_assert(sizeof(Forecast) == 4 * (12 + 7 * methods));

auto restrict_mass(const Group &g) {
  Id largest = 0;
  for (auto &x : g)
    largest = std::max(largest, x.all.masses);
  Group kept;
  for (auto &x : g)
    if (x.all.masses == largest)
      kept.push_back(x);
  return kept;
}

struct Study {
  opening::Study s;
  File<prose::Literal> one;
  File<opening::Result> votes;
  File<Id> ties;
  File<Written> edge;
  Study(Source source, const Path &dir)
      : s(source, dir, opening::strict), one(source.table("literal", "one")),
        votes(dir / (source.split + ".votes")),
        ties(dir / (source.split + ".ties")),
        edge(dir / (source.split + ".primary")) {
    require(one.size() == s.target.tokens(), "Inconsistent suffix ledger");
  }

  interior::Edges trim(const opening::Result &row, Span pool, Id w) const {
    auto q = row.x;
    Span p = s.middle(q);
    interior::Edges anchor{q.b, q.c}, end{q.b, std::max(w, Id(q.c))};
    auto frame = s.frames[q.frame];
    Id previous = prose::missing;
    for (Id index : pool) {
      auto y = s.records[index];
      auto d = y.middle(s.train);
      if (index < frame.first || index >= frame.first + frame.n ||
          (previous != prose::missing && index <= previous) || y.tier ||
          d.size() < Id(q.b) + q.c ||
          !std::ranges::equal(p.first(q.b), d.first(q.b)) ||
          !std::ranges::equal(p.last(q.c), d.last(q.c)))
        throw std::runtime_error("Wrong donor or anchors");
      previous = index;
      auto e = anchor.extend(p, d);
      if (std::min<Id>(e.b + e.c, std::min(p.size(), d.size())) != row.L)
        throw std::runtime_error("Wrong support at the two ends");
      end.b = std::max(end.b, e.b);
      end.c = std::max(end.c, e.c);
    }
    return end;
  }

  Group candidates(opening::Query q, Span pool, interior::Edges e) const {
    Span p = s.middle(q);
    interior::Origins full(e.inside(p)), deep(e.inside(p, 1));
    Group g;
    g.reserve(pool.size());
    for (Id id : pool) {
      auto y = s.records[id];
      auto d = y.middle(s.train);
      Id length = std::max(p.size(), d.size()) - std::min(p.size(), d.size());
      g.push_back({id, length, 0, opening::proposal(s.train, y, q.w),
                   full.compare(e.inside(d)), deep.compare(e.inside(d, 1))});
    }
    return g;
  }

  Forecast decide(const opening::Result &row, Span pool,
                  interior::Edges e) const {
    auto q = row.x;
    auto group = candidates(q, pool, e);
    interior::Votes table;
    auto edge = interior::choose(group, 0, table).voter;
    auto old = row.moving.whole;
    require(edge.tied && edge.count == old.count && edge.first == old.first,
            "Earlier vote changed");
    Group leaders;
    for (auto &x : group)
      if (table.at(x.proposal).count == edge.count)
        leaders.push_back(x);

    std::array<Id, methods> picked{};
    Id n = 0;
    auto add = [&](const Group &v, Id rule) {
      picked.at(n++) = interior::choose(v, rule, table).voter.first;
    };
    picked[n++] = edge.first;
    // Tie, Mass, reverse, length, shifted, fixed ends and stricter trims.
    for (Id k : {8u, 2u, 9u, 1u, 6u, 5u, 15u, 14u, 16u})
      add(leaders, k);
    Group columns = leaders;
    interior::restrict_columns(group, columns, table);
    for (Id k : {0u, 2u, 8u, 9u})
      add(columns, k);
    auto shared = restrict_mass(leaders);
    add(shared, 8);
    add(shared, 9);
    for (Id k : {11u, 12u, 13u})
      add(leaders, k);
    require(n == methods, "Wrong number of choices");
    auto selected =
        std::find_if(leaders.begin(), leaders.end(),
                     [&](const Entry &x) { return x.number == picked[1]; });
    require(selected != leaders.end(),
            "Selected site did not support a co-leader");
    auto evidence = selected->all;
    Forecast out = {q.number,
                    q.row,
                    q.cut,
                    q.w,
                    e.b,
                    e.c,
                    Id(leaders.size()),
                    edge.count,
                    s.records[picked[1]].step,
                    evidence.slide,
                    evidence.left,
                    evidence.right,
                    picked,
                    {}};
    Span prefix = s.prefix(q);
    for (Id i = 0; i < methods; ++i)
      out.replies[i] = opening::surface(
          opening::proposal(s.train, s.records[picked[i]], q.w), prefix);
    return out;
  }

  void run(const Path &stem) const {
    prose::Binary table(stem.string() + ".ballots"),
        output(stem.string() + ".tie");
    size_t pos = 0, prior = 0, n = 0, total = 0;
    for (auto &row : votes.view()) {
      auto x = row.x;
      auto old = row.moving.whole;
      if (!old.tie || row.L >= x.cut - x.w || Id(x.b) + 3 >= x.cut - x.w)
        continue;
      require(ties[pos] == x.number && ties[pos + 1] == row.retained.n,
              "Misaligned tie file");
      pos += 2;
      require(pos + row.retained.n <= ties.size(), "Missing tied votes");
      auto pool = ties.view().subspan(pos, row.retained.n);
      pos += row.retained.n;
      Id w = one[x.number].width;
      require(w >= x.c && w <= x.cut, "Invalid final match");
      if (x.b + w >= x.cut - x.w ||
          (row.L <= w && s.records[old.first].step == 6))
        continue;
      auto e = trim(row, pool, w);
      if (e.b + e.c >= x.cut - x.w)
        continue;
      auto ballot = decide(row, pool, e);
      while (prior < edge.size() && edge[prior].number < x.number)
        output.add(edge[prior++]);
      require(prior < edge.size() && edge[prior].number == x.number &&
                  edge[prior].proposal == ballot.replies[0],
              "Wrong aligned decision");
      ++prior;
      table.add(ballot);
      output.add(Written{x.number, ballot.replies[1]});
      ++n;
      total += pool.size();
    }
    require(pos == ties.size(), "Unused ties");
    while (prior < edge.size())
      output.add(edge[prior++]);
    output.close();
    table.close();
    std::cout << n << " interventions, " << total << " retained sites\n";
  }
};
} // namespace transport

int main(int argc, char **argv) try {
  prose::require(argc == 5,
                 "Expected root, split, training evidence and output prefix");
  transport::Study s({argv[1], argv[2]}, argv[3]);
  s.run(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
