// Compare alternative dictionaries and alternative uses of the same
// dictionary. A ballot is a whole short article, through its End.
#pragma once
#include "catalog.hpp"
#include "tally.hpp"

namespace describe {
enum Rule {
  direct,
  twice,
  main_rule,
  joined,
  anywhere,
  ordered,
  oneway,
  five,
  two,
  unaltered,
  after,
  flexible,
  anywhere_in_prose,
  fixed,
  copy,
  opposite,
  varying,
  substantial,
  repeat,
  decided,
  placing,
  count
};
constexpr std::array<const char *, count> titles{
    "direct",   "twice",   "main",   "joined",   "anywhere", "ordered",
    "oneway",   "five",    "two",    "raw",      "after",    "flexible",
    "unplaced", "fixed",   "copy",   "opposite", "varying",  "substantial",
    "repeat",   "decided", "placing"};
inline Winner donor(const Nomination &n) { return n.reply.original(); }
inline Winner reflected(const Nomination &n, const Reader &r) {
  Winner result = n.reply;
  const auto &e = *result.leading.first;
  Around here(r.paragraph, n.start, width(e.role.x));
  for (Id j = r.known.size(); j < e.n; ++j) {
    if (!((result.leading.changed >> j) & 1u))
      continue;
    Id value = here.at(-e.marks[j]);
    if (value && r.letters[value])
      result.leading.chosen[j] = value;
  }
  return result;
}
struct Opportunities {
  struct Use {
    uint64_t examples = 0, encountered = 0, possible = 0, issued = 0;
  };
  std::map<Link, Use> reports;
  std::array<Id, 4> prompts{};
  explicit Opportunities(const Catalogue &library) {
    for (auto &[x, options] : library.table)
      for (auto &option : options)
        for (auto &e : option.choices)
          if (e.flag & (1u << main_rule))
            reports[e.role].examples = option.donors.size();
  }
  void finish(const Path &dest, const Reader &r) const {
    std::ofstream details(dest / "encounters.trace");
    details << "source\ttarget\texamples\tencountered\tpossible\tissued\n";
    Use sums;
    uint64_t never = 0, unused = 0, unsupported = 0, unreachable = 0;
    for (auto &[pair, k] : reports) {
      details << r.words.show(pair.x) << '\t' << r.words.show(pair.y) << '\t'
              << k.examples << '\t' << k.encountered << '\t' << k.possible
              << '\t' << k.issued << '\n';
      sums.examples += k.examples;
      sums.issued += k.issued;
      never += !k.encountered;
      unused += !k.issued;
      unsupported += !k.examples;
      if (!k.encountered)
        unreachable += k.examples;
    }
    details.close();
    require(!!details && sums.issued == prompts[3] &&
                prompts[0] + prompts[1] + prompts[2] + prompts[3] == r.seen,
            "Inconsistent opportunity counts");
    std::ofstream summary(dest.parent_path() / "coverage.tsv");
    summary
        << "roles\tno_examples\tnever_encountered\tnever_chosen\texamples"
           "\tunreachable\tquestions\tno_role\tno_donor\tno_opening\tissued\n"
        << reports.size() << '\t' << unsupported << '\t' << never << '\t'
        << unused << '\t' << sums.examples << '\t' << unreachable << '\t'
        << r.seen;
    for (Id n : prompts)
      summary << '\t' << n;
    summary << '\n';
    summary.close();
    require(!!summary, "Lost coverage totals");
  }
};
struct Answers {
  std::array<Nomination, count> choices{};
  uint64_t available = 0;
  Id opportunity = 0;
  void nominate(const Candidate &candidate, Id p, const Reader &r,
                Opportunities &audit) {
    Id flag = 0;
    for (const auto &e : candidate.choices)
      flag |= e.flag;
    auto &link = candidate.choices.front().role;
    if (flag & (1u << main_rule)) {
      ++audit.reports.at(link).encountered;
      opportunity = std::max(opportunity, candidate.donors.empty() ? 1u : 2u);
    }
    if (candidate.donors.empty())
      return;
    Vote vote;
    available += candidate.donors.size();
    vote.collect(candidate, Around(r.paragraph, p, width(link.x)), r.known,
                 r.letters, flag & (1u << main_rule));
    auto best = vote.tight.winner();
    for (const auto &entry : candidate.choices) {
      auto add = [&](Id i, const Winner &w) {
        choices.at(i).accept({&candidate, &entry, p, w});
      };
      for (Id bits = entry.flag; bits; bits &= bits - 1)
        add(std::countr_zero(bits), best);
      if (!(entry.flag & (1u << main_rule)))
        continue;
      audit.reports.at(link).possible += best.total != 0;
      add(unaltered, vote.plain.winner());
      add(flexible, vote.flexible.winner());
      add(after, vote.after.winner());
      add(anywhere_in_prose, vote.all.winner());
      if (uint64_t(entry.pages_at_shape) * 32 >= entry.x + entry.y)
        add(substantial, best);
      if (best.leading.votes >= 2)
        add(repeat, best);
      if (!best.tied && best.quality.first > 0)
        add(decided, best);
      if (best.leading.placed(r.known.size()))
        add(placing, best);
    }
  }
  Answers(const Catalogue &library, const Reader &r, Opportunities &audit) {
    library.inspect(r.paragraph, [&](const Candidate &role, Id p) {
      nominate(role, p, r, audit);
    });
    auto &first = choices[main_rule];
    if (first.supplied()) {
      ++audit.reports.at(first.entry->role).issued;
      opportunity = 3;
      for (Rule i : {fixed, copy, opposite, varying})
        choices[i] = first;
      choices[fixed].reply = donor(first);
      choices[opposite].reply = reflected(first, r);
      if (!first.reply.leading.placed(r.known.size()))
        choices[varying].reply = donor(first);
    }
    ++audit.prompts[opportunity];
  }
};
struct Sheet {
  std::ofstream replies, records;
  Id accepted = 0;
  void open(const Path &dest, Rule id, bool trace) {
    std::string name = titles[id];
    replies.open(dest / (name + ".tsv"));
    require(!!replies, "Missing output");
    if (trace) {
      records.open(dest / (name + ".trace"));
      require(!!records, "Missing trace output");
      records << "page\tcut\tx\ty\ti\tp\tq\tdonor\tdonors\tn\ta\tdx\tdy"
                 "\tprose\tbrief\tagree\tboth\ttotal\tvotes\ttie\tedits\tvaried"
                 "\tmarks\tnew\n";
    }
  }
  void record(const Reader &r, const Nomination &n) {
    const auto &e = *n.entry;
    const auto &s = n.reply.leading;
    const auto &first = *s.first;
    r.begin(records);
    records << r.words.show(e.role.x) << '\t' << r.words.show(e.role.y) << '\t'
            << n.start << '\t' << first.p << '\t' << first.q << '\t'
            << first.page << '\t' << n.candidate->donors.size() << '\t' << e.n
            << '\t' << e.pages_at_shape << '\t' << prose(e.shape) << '\t'
            << short_row(e.shape) << '\t' << e.x << '\t' << e.y << '\t'
            << n.reply.quality.first << '\t' << n.reply.quality.second << '\t'
            << n.reply.total << '\t' << s.votes << '\t' << n.reply.tied << '\t'
            << s.changed << '\t' << s.varied << '\t';
    uint32_t fresh = 0;
    for (Id j = 0; j < first.n; ++j) {
      if (j)
        records << ' ';
      records << int(first.marks[j]);
      fresh |= uint32_t(s.chosen[j] >= r.learned) << j;
    }
    records << '\t' << fresh << '\n';
  }
  void write(const Reader &r, const Nomination &n, Rule id) {
    if (!n.supplied())
      return r.pass(replies);
    ++accepted;
    if (records.is_open())
      record(r, n);
    auto &s = n.reply.leading;
    auto &e = *s.first;
    auto reply = Cells(s.chosen).first(e.n);
    if (id == copy && r.known.size() <= e.q) {
      std::vector<Id> answer(reply.begin(), reply.begin() + e.q);
      answer.insert(answer.end(), e.role.x.begin(),
                    e.role.x.begin() + width(e.role.x));
      answer.insert(answer.end(), reply.begin() + e.q + width(e.role.y),
                    reply.end());
      r.answer(replies, answer);
    } else
      r.answer(replies, reply);
  }
  void finish() {
    replies.close();
    if (records.is_open())
      records.close();
    require(!!replies && !!records, "Could not finish answers");
  }
};
} // namespace describe
