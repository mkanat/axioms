// Only examine the original positions and the already generated words.
// Re-use the two earlier projection lists at the new cut.
#include "record.hpp"
#include <iostream>
#include <map>

namespace {
using namespace reapply;
struct Item {
  placement::Placement aligned;
  Id page;
};
using Ledger = std::vector<Item>;
using Key = std::array<uint64_t, horizon>;

struct Entry {
  Id n = 0, first = missing;
  size_t id = 0;
  void add(const Ledger &data, size_t k) {
    ++n;
    if (data[k].aligned.site < first) {
      first = data[k].aligned.site;
      id = k;
    }
  }
};
struct Decision {
  Id offered, d, mask, flags;
};
Decision vote(const Ledger &data, Id length, Span prefix) {
  std::map<Key, Entry> raw, marked;
  for (size_t k = 0; k < data.size(); ++k) {
    const auto &a = data[k].aligned;
    Key key{};
    std::copy_n(a.words.begin(), length, key.begin());
    raw[key].add(data, k);
    for (Id j = 0; j < length; ++j)
      if (a.mask & (1u << j))
        key[j] = uint64_t(missing) + a.d;
    marked[key].add(data, k);
  }
  auto best = [&](const auto &poll) -> const Item & {
    Entry leader{};
    for (auto &[key, e] : poll)
      if (e.n > leader.n || (e.n == leader.n && e.first < leader.first))
        leader = e;
    return data.at(leader.id);
  };
  auto &item = best(marked);
  auto &win = item.aligned;
  Id mask = win.mask & ((1u << length) - 1u);
  placement::Evidence evidence{};
  if (mask)
    for (auto &s : data) {
      auto &a = s.aligned;
      if (a.d == win.d && (a.mask & ((1u << length) - 1u)) == mask)
        evidence.add(a.y != win.y, item.page != s.page);
    }
  Id y = best(raw).aligned.words[0];
  if (evidence.varied())
    y = (mask & 1u) ? prefix[prefix.size() - win.d] : win.words[0];
  return {y, win.d, mask, evidence.differences};
}

void run(Source s, const Path &work) {
  Text train(s.index()), target(s.target());
  File<Id> offsets(s.index() / "counts"), positions(s.index() / "positions"),
      pages(s.dir() / "train" / "pages");
  File<Literal> one(s.table("literal", "one"));
  File<Transcript> replies(work / "replies");
  File<Trace> traces(work / "replies.trace");
  gap::Search search(train.words.view());
  gap::Access index(train.words.view(), offsets.view(), positions.view());
  Id row = 0;
  std::cout << "request\tj\texact\tunknown\tstatus\twidth\tshifted"
               "\twindow\tlater\twitnesses\tx\tsame\tproposed\tconfirmed"
               "\tfree\tsource\tgap\tmask\tflags\n";
  for (size_t i = 0; i < replies.size(); ++i) {
    const auto &result = replies[i];
    if (!(result.groups & 2u) || (result.mask & 1u))
      continue;
    auto &trace = traces[i];
    Id k = result.number, j = std::countr_zero(result.mask);
    while (target.starts[row + 1] - (row + 1) - 2 <= k)
      ++row;
    Id n = k + row + 3 - target.starts[row];
    auto visible = target.row(row).first(n);
    require(trace.number == k && j < horizon && trace.original,
            "Missing transfer");
    gap::Recent recent;
    for (Id p = n - std::min(n, gap::longest); p < n; ++p)
      recent.add(index.ending(visible.first(p + 1)));
    auto plan = gap::plan(recent, one[k].width, n);
    require(plan.lower != 0, "Missing projection");
    plan.lower = trace.original + j;
    plan.projection.near.offset += j;
    plan.projection.far.offset += j;
    std::vector<Id> prompt(visible.begin(), visible.end());
    auto &direct = result.direct[move_whole];
    auto &free = result.again[move_whole];
    prompt.insert(prompt.end(), direct.begin(), direct.begin() + j);
    bool same = std::equal(direct.begin(), direct.begin() + j, free.begin());
    std::array<gap::Election, 2> choices{};
    search.each(prompt, one[k].width + j, plan, [&](gap::Site site) {
      if (site.d <= j)
        throw std::runtime_error("Unexpected longer exact suffix");
      choices[1].consider(site, false);
      if (site.d > j + 1)
        choices[0].consider(site, false);
    });
    for (Id variant = 0; variant < 2; ++variant) {
      Ledger data;
      auto &sites = choices[variant].sites;
      for (auto site : sites)
        data.push_back({placement::Placement(train.words.view(), site),
                        pages[train.row_at(site.p)]});
      if (sites.empty())
        throw std::runtime_error("Original transfer donor is missing");
      Id extent = sites.front().length;
      if ((!variant && extent != plan.lower) ||
          (variant && same && trace.current >= plan.lower &&
           extent != trace.current))
        throw std::runtime_error("Different maximal alignment");
      for (Id h : {horizon, horizon - j}) {
        auto v = vote(data, h, prompt);
        bool retained = v.flags == 3 && v.d == result.d + j && (v.mask & 1u);
        if (variant && h == horizon && same && trace.current >= plan.lower &&
            (v.offered != free[j] ||
             retained != bool(result.same_place & (1u << j))))
          throw std::runtime_error("Shifted search differs");
        std::cout << k << '\t' << j << '\t' << trace.exact << '\t'
                  << trace.unknown << '\t' << descriptions[trace.status] << '\t'
                  << trace.width << '\t' << variant << '\t'
                  << (h == horizon ? "six" : "rest") << '\t'
                  << (extent > plan.lower) << '\t' << data.size() << '\t'
                  << result.x << '\t' << same << '\t' << v.offered << '\t'
                  << retained << '\t' << free[j] << '\t' << result.d << '\t'
                  << v.d << '\t' << v.mask << '\t' << v.flags << '\n';
      }
    }
  }
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected base split work");
  run({argv[1], argv[2]}, argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
