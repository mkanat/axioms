// A held-out spelling cannot match any training Mass. Keep its position
// occupied and require the next signed column on that side instead.
#include "ledger.hpp"
#include <iostream>
#include <map>

using namespace revision;
namespace {
enum Method {
  masked,
  guarded3,
  raw_mask,
  after_mask,
  shifted_mask,
  rotated_mask,
  column_mask,
  current_side,
  both_masked,
  current_raw,
  current_column,
  current_three,
  older_side,
  gap_only,
  methods
};
using Key = std::array<Id, 10>;
using Batch = std::array<Reply, methods>;
struct Decision {
  Id n, mask, gap, anchor;
  Id width = 0, voters = 0, w3 = 0, voters3 = 0, only = 0, both = 0;
  Id winner = 0, count = 0, before = missing, resume = missing;
  Id only3 = 0, old_only = 0;
  Batch replies{};
};
static_assert(sizeof(Decision) == 100 * sizeof(Id));

// Codes 1 and 2 hide the last visible Mass and next old Mass respectively.
// Code 3 hides both. Codes 4 and 5 keep only the current side,
// 6 and 7 only the old side. Code 8 conditions on the gap alone.
bool skip_old(Id code) { return code == 2 || code == 3 || code == 7; }
Id columns_in(Id code) {
  if (code < 4)
    return 10;
  if (code == 8)
    return 0;
  return (code & 1) ? 5 : 6;
}
Key key(Span current, Id p, Span old, Id a, Id variant) {
  Key out{};
  if (variant == 1 || variant == 3 || variant == 5)
    --p;
  if (skip_old(variant))
    ++a;
  for (Id i = 0; i < columns_in(variant); ++i) {
    bool past = variant >= 6 || (variant < 4 && i % 2);
    if (past) {
      out[i] = old[a];
      if (old[a])
        ++a;
    } else {
      out[i] = current[p];
      if (current[p])
        --p;
    }
  }
  return out;
}

struct Site {
  Key words;
  Id p;
  auto operator<=>(const Site &) const = default;
};
using Range = std::span<const Site>;

bool several(const Text &current, Range group) {
  if (group.size() < 3)
    return false;
  Id a = missing, b = missing;
  for (const auto &site : group) {
    Id row = current.row_at(site.p);
    if (row == a || row == b)
      continue;
    if (a == missing)
      a = row;
    else if (b == missing)
      b = row;
    else
      return true;
  }
  return false;
}

struct Seat {
  Range group{};
  Id width{};
};
struct Ranges {
  Seat one{}, three{};
};
Ranges matched_ranges(const Text &current, Range all, const Key &requested,
                      Id variant) {
  Ranges answer{};
  bool one_side = variant >= 4;
  if (variant == 8)
    return {{all, 0}, {}};
  Range candidates = all;
  bool enough = true;
  for (Id i = 0; i < columns_in(variant); ++i) {
    Id amount = candidates.size();
    candidates = Range(
        std::ranges::equal_range(candidates, requested[i], {},
                                 [&](const Site &s) { return s.words[i]; }));
    if (candidates.empty())
      break;
    if (!one_side && !i)
      continue;
    if (!answer.one.width || candidates.size() != amount)
      enough = enough && several(current, candidates);
    answer.one = {candidates, i + 1};
    if (enough)
      answer.three = answer.one;
  }
  return answer;
}

struct Evidence {
  Leads train;
  File<Id> next;
  File<Byte> states;
  std::array<std::vector<Id>, 7> by_gap;
  explicit Evidence(const Path &source)
      : train(source), next(source / "next"), states(source / "states") {
    require(states.size() == train.current.words.size() &&
                states.size() == next.size(),
            "Bad occurrence data");
    for (Id i = 0; i < states.size(); ++i)
      if (states[i] >= 2 && states[i] <= 7)
        by_gap[states[i] - 1].push_back(i);
  }
  void collect(std::vector<Site> &table, Id gap, Id code) const {
    table.clear();
    for (auto p : by_gap.at(gap)) {
      Id q = next[p];
      if (skip_old(code) && !train.old.words[q])
        continue;
      table.push_back(
          {key(train.current.words.view(), p, train.old.words.view(), q, code),
           p});
    }
    if (code != 8)
      std::sort(table.begin(), table.end());
  }
  Reply observe(Id site, const Reply &words) const {
    return recipe(words, train.old.words.view().subspan(next[site]),
                  states[site] - 1);
  }
  Reply raw(Id site) const {
    return prose::after(train.current.words.view(), site);
  }
};

struct Read {
  Poll counts;
  Reply late;
};
struct Counting {
  std::vector<Nominee> votes;
  const Evidence &source;
  std::map<std::pair<Id, Id>, Read> cache;
  Id code;
  Counting(const Evidence &data, Id variant) : source(data), code(variant) {}
  // A cache never crosses to a differently ordered table.
  Read count(Range group) {
    require(!group.empty(), "Empty group");
    auto id = std::pair(group.front().p, Id(group.size()));
    if (auto found = cache.find(id); found != cache.end())
      return found->second;
    votes.clear();
    votes.reserve(group.size());
    for (const auto &site : group)
      votes.push_back({source.raw(site.p), site.p});
    Read out;
    out.counts.raw = tally(votes);
    auto first = out.counts.raw.whole;
    out.late = source.observe(first.p, first.key);
    for (auto &v : votes)
      v.key = source.observe(v.p, v.key);
    out.counts.movable = tally(votes);
    if (code <= 3 && votes.size() > 1) {
      std::ranges::sort(votes, {}, &Nominee::p);
      for (Id i = 0; i < votes.size(); ++i) {
        auto &v = votes[i];
        auto p = votes[(i + 1) % votes.size()].p;
        v.key = source.observe(p, source.raw(v.p));
      }
      out.counts.rotated = tally(votes);
    } else
      out.counts.rotated = out.counts.movable;
    if (group.size() >= 32)
      cache.emplace(id, out);
    return out;
  }
};

struct Query {
  Id last, first;
  Decision d;
  bool use(Id code) const {
    if (code == 3 || code == 8)
      return true;
    if (code >= 6)
      return code == 6 + bool(d.mask & 2);
    if (code >= 4)
      return code == 4 + (d.mask & 1);
    return code == d.mask;
  }
};

std::vector<Query> prepare(const Path &folder, const Leads &questions) {
  // Derive the known boundary from the training spelling file alone.
  std::ifstream spelling(folder.parent_path() / "train" / "words");
  Id known = 0;
  std::string line;
  while (std::getline(spelling, line))
    ++known;
  require(spelling.eof() && known > 1, "Missing training words");
  Issued issued(folder / "written");
  std::vector<Query> queries;
  Id n = 0;
  for (Id row = 0; row < questions.current.rows(); ++row) {
    auto old = questions.old.row(row), now = questions.current.row(row);
    for (Id cut = 1; cut <= now.size(); ++cut, ++n) {
      const auto &r = issued.receipts[n].record;
      if (r.old_width || !r.gap || r.gap > horizon)
        continue;
      Id mask = Id(now[cut - 1] >= known) +
                2 * Id(r.anchor < old.size() && old[r.anchor] >= known);
      if (mask)
        require(!r.n1 && !(r.flags & 1), "Unseen spelling has a donor");
      Decision claim{n, mask, r.gap, r.anchor};
      claim.replies.fill(issued.reply(n, base));
      claim.replies[current_column] = claim.replies[column_mask] =
          issued.reply(n, base_col);
      queries.push_back({questions.current.starts[row] + cut - 1,
                         questions.old.starts[row] + r.anchor, claim});
    }
  }
  return queries;
}

void answer(Query &probe, Id code, const Ranges &sites, Span tail,
            Counting &counter) {
  Decision &d = probe.d;
  auto &result = d.replies;
  if (sites.one.group.empty())
    return;
  auto poll = counter.count(sites.one.group);
  const auto &v = poll.counts.movable.whole;
  auto given = spell(v.key, tail);
  if (code == 8) {
    result[gap_only] = given;
    return;
  }
  if (code >= 6) {
    d.old_only = sites.one.group.size();
    result[older_side] = given;
    return;
  }
  if (code >= 4) {
    d.only = sites.one.group.size();
    result[current_side] = given;
    result[current_raw] = poll.counts.raw.whole.key;
    result[current_column] = spell(poll.counts.movable.column.key, tail);
    if (!sites.three.group.empty()) {
      d.only3 = sites.three.group.size();
      result[current_three] = spell(
          counter.count(sites.three.group).counts.movable.whole.key, tail);
    }
    return;
  }
  if (code == 3) {
    d.both = sites.one.group.size();
    result[both_masked] = given;
  }
  if (code != d.mask)
    return;
  d.width = sites.one.width;
  d.voters = sites.one.group.size();
  d.winner = v.p;
  d.count = v.support;
  d.before = first_return(v.key);
  if (d.before < 6)
    d.resume = v.key[d.before] - marker;
  result[masked] = given;
  result[raw_mask] = poll.counts.raw.whole.key;
  result[after_mask] = spell(poll.late, tail);
  result[shifted_mask] =
      spell(change_offset(v.key, d.resume == missing ? 0 : d.resume + 1), tail);
  result[rotated_mask] = spell(poll.counts.rotated.whole.key, tail);
  result[column_mask] = spell(poll.counts.movable.column.key, tail);
  if (!sites.three.group.empty()) {
    d.w3 = sites.three.width;
    d.voters3 = sites.three.group.size();
    auto valid = counter.count(sites.three.group);
    result[guarded3] = spell(valid.counts.movable.whole.key, tail);
  }
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3, "Expected training and questions");
  Path folder(argv[2]);
  Leads questions(folder);
  auto queries = prepare(folder, questions);
  Evidence data(argv[1]);
  std::vector<Site> table;
  table.reserve(data.by_gap[1].size());
  for (Id gap = 1; gap <= 6; ++gap) {
    for (Id code : {1, 2, 3, 4, 5, 6, 7, 8}) {
      data.collect(table, gap, code);
      Counting counts(data, code);
      for (auto &probe : queries) {
        if (probe.d.gap != gap || !probe.use(code))
          continue;
        Span tail = questions.old.words.view().subspan(probe.first);
        if (skip_old(code) && !tail.front())
          continue;
        auto ask = key(questions.current.words.view(), probe.last,
                       questions.old.words.view(), probe.first, code);
        auto sites = matched_ranges(data.train.current, table, ask, code);
        // Use just the known old row, stopping before the next paragraph.
        auto end = std::ranges::find(tail, Id(0));
        answer(probe, code, sites, tail.first(end - tail.begin()), counts);
      }
    }
    std::cerr << "Completed controls for gap " << gap << '\n';
  }
  Binary out(folder / "written" / "masked");
  for (const auto &q : queries)
    out.add(q.d);
  out.close();
  std::cout << queries.size() << " missing-Mass questions\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
