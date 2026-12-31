// Forecast from a prefix and the first vote's own output. Only the training
// paragraphs may be read beyond a cut.
#include "../../literal/votes.hpp"
#include "../ballots.hpp"
#include <map>
#include <set>

namespace following {
using namespace opening;
using Words = std::vector<Id>;

struct Next {
  Id width = 0;
  Reply answer = abstention();
};

// The original One ballot on every occurrence of the longest matching
// suffix. Up to three positions are already ordered in the training index.
class One {
  literal::Training train;
  literal::Voter voter;
  Words best;
  std::map<Words, Next> cache;

public:
  explicit One(Source s)
      : train(s.index(), s.dir() / "train" / "pages"), voter(train) {}
  Next choose(Span prefix) {
    auto at = train.occurrences(prefix.back());
    if (at.empty())
      return {};
    Id width = 1;
    while (width < 3 && width < prefix.size()) {
      auto part =
          std::ranges::equal_range(at, prefix[prefix.size() - 1 - width], {},
                                   [&](Id p) { return train.text[p - width]; });
      if (part.empty())
        break;
      at = Span(part);
      ++width;
    }
    if (width == 3 && width < prefix.size()) {
      best.clear();
      Id n = width;
      for (Id p : at) {
        Id k = width;
        while (k < prefix.size() &&
               train.text[p - k] == prefix[prefix.size() - 1 - k])
          ++k;
        if (k > n) {
          best.clear();
          n = k;
        }
        if (k == n)
          best.push_back(p);
      }
      at = best;
      width = n;
    }
    auto suffix = prefix.last(width);
    Words key(suffix.begin(), suffix.end());
    if (auto it = cache.find(key); it != cache.end())
      return it->second;
    auto r = voter.count(at, width);
    Next choice{width, after(train.text, r.whole)};
    if (at.size() > 16)
      cache.emplace(std::move(key), choice);
    return choice;
  }
};

Reply resume(Span row, Id start) {
  Reply answer{};
  for (Id j = 0; j < horizon && start + j < row.size(); ++j)
    answer[j] = row[start + j];
  return answer;
}

struct Candidates {
  std::unordered_map<Reply, Choice, Hash> ballots;
  std::vector<Reply> replies;
  void add(Reply answer) {
    auto &v = ballots[answer];
    if (!v.count++)
      v.first = replies.size();
    replies.push_back(answer);
  }
  std::pair<Id, Reply> result() const {
    Choice best = winner(ballots);
    return {best.count, replies.at(best.first)};
  }
};

struct Record {
  Id number, row, cut, w, h, site, y, support, tie, same, g, terminal;
  Id literal, placeholder, shortened, votes, fixed_votes, both_full;
  std::array<Id, 10> block;
  Reply fixed, edge, pool_fixed, pool, one, original, shorter;
};
static_assert(sizeof(Record) == 70 * sizeof(Id));

struct Continuation {
  Record d{};
  Words prompt;
};

struct Output {
  Binary data;
  std::ofstream prompts;
  explicit Output(const Path &base, const std::string &name)
      : data(base / (name + ".records")), prompts(base / (name + ".requests")) {
    prompts.exceptions(std::ios::failbit | std::ios::badbit);
  }
  void add(const Continuation &item, std::span<const Byte> alpha) {
    auto &r = item.d;
    data.add(r);
    if (r.terminal)
      return;
    auto &p = item.prompt;
    prompts << r.literal << ' ' << p.size() << ' ';
    for (Id j = 0; j < 5; ++j)
      prompts << Id(alpha[p[j]]);
    for (Id token : p)
      prompts << ' ' << token;
    prompts << '\n';
  }
  void close() {
    data.close();
    prompts.close();
  }
};

// A vote can combine supporters with different Y widths. Check its exact
// pre-surface identities, rather than a coincidence after spelling out X.
std::vector<Site> voters(const Study &s, const Result &d, Span visible) {
  auto x = d.x;
  auto p = visible.subspan(x.w);
  auto vote = d.moving.whole;
  auto elected = s.records[vote.first];
  auto reply = proposal(s.train, elected, x.w);
  require(elected.step < horizon, "Not a return");
  if (vote.count == 1)
    return {elected};
  std::vector<Site> sites;
  auto pool = s.pool(x.frame);
  for (Id i = 0; i < pool.size(); ++i) {
    auto y = pool[i];
    if (y.tier != strict || y.step != elected.step || y.cut - y.w < x.b + x.c)
      continue;
    auto m = y.middle(s.train);
    if (!std::ranges::equal(m.first(x.b), p.first(x.b)) ||
        !std::ranges::equal(m.last(x.c), p.last(x.c)))
      continue;
    auto [exact, n] = fit(p, m, x.b, x.c);
    if (exact != d.exact || n != d.L || proposal(s.train, y, x.w) != reply)
      continue;
    if (sites.empty())
      require(i + s.frames[x.frame].first == vote.first,
              "Wrong first supporter");
    sites.push_back(y);
  }
  require(sites.size() == vote.count, "Lost a winning supporter");
  return sites;
}

void literal(Continuation &item, One &one, Span x, Span y) {
  auto &r = item.d;
  auto actual = one.choose(item.prompt);
  r.literal = actual.width;
  r.one = actual.answer;
  Span p(item.prompt);
  auto shortened = one.choose(p.subspan(r.cut + r.h));
  r.shortened = shortened.width;
  r.shorter = shortened.answer;
  Words changed(p.begin(), p.begin() + r.cut + r.h);
  changed.insert(changed.end(), y.begin(), y.end());
  auto rest = p.subspan(r.cut + r.h + x.size());
  changed.insert(changed.end(), rest.begin(), rest.end());
  auto original = one.choose(changed);
  r.placeholder = original.width;
  r.original = original.answer;
  if (r.same)
    require(r.one == r.original && r.literal == r.placeholder,
            "Identical openings changed the literal answer");
}

Continuation generate(const Study &s, const Result &d, Span visible,
                      const std::vector<Site> &sites, Id g, One &one) {
  auto first = sites.front();
  auto x = visible.first(d.x.w), y = first.start(s.train);
  auto moving = d.moving.whole;
  Continuation item;
  auto &r = item.d;
  r.number = d.x.number;
  r.row = d.x.row;
  r.cut = d.x.cut;
  r.w = d.x.w;
  r.h = first.step;
  r.site = moving.first;
  r.y = first.w;
  r.support = moving.count;
  r.tie = moving.tie;
  r.same = std::ranges::equal(x, y);
  r.g = g;
  auto raw = surface(proposal(s.train, first, r.w), visible);
  for (Id j = 0; j < g; ++j)
    r.block[j] = j < horizon ? raw[j] : x[j - r.h];
  auto block = Span(r.block).first(g);
  if (std::ranges::find(block, 0) != block.end()) {
    r.terminal = 1;
    return item;
  }
  item.prompt.assign(visible.begin(), visible.end());
  item.prompt.insert(item.prompt.end(), block.begin(), block.end());
  Id additional = g - r.h - r.w;
  Candidates fixed, edge;
  for (auto z : sites) {
    auto row = s.train.rows.row(z.row);
    Id next = z.cut + z.step + z.w;
    require(next + additional <= row.size(),
            "Witness ended during the first block");
    for (Id j = 0; j < additional; ++j)
      require(row[next + j] == r.block[r.h + r.w + j],
              "Disagreeing generated block");
    fixed.add(resume(row, z.cut + g));
    edge.add(resume(row, next + additional));
  }
  r.fixed = fixed.replies.front();
  r.edge = edge.replies.front();
  r.both_full = r.fixed.back() && r.edge.back();
  if (r.w == r.y)
    require(r.edge == r.fixed, "Equal widths must align");
  std::tie(r.fixed_votes, r.pool_fixed) = fixed.result();
  std::tie(r.votes, r.pool) = edge.result();
  literal(item, one, x, y);
  return item;
}

void run(const Source &source, const Path &folder, const Path &out) {
  Study study(source, folder, strict);
  One one(source);
  File<Result> results(folder / (source.split + ".votes"));
  File<Written> primary(folder / (source.split + ".primary"));
  Output edge(out, "edge"), beyond(out, "beyond");
  std::set<std::tuple<Id, Id, Id>> used;
  Id current = 0, events = 0, terminal = 0;
  for (auto &d : results.view()) {
    auto x = d.x;
    auto elected = study.records[d.moving.whole.first];
    if (elected.step >= horizon ||
        !used.emplace(x.row, x.cut + elected.step, x.w).second)
      continue;
    Id start = study.target.starts[x.row];
    Span prefix = study.target.words.view().subspan(start, x.cut);
    require(start + x.cut - 3 - x.row == x.number, "Mismatched cut");
    auto sites = voters(study, d, prefix);
    Id n = x.w + elected.step;
    auto first = generate(study, d, prefix, sites, n, one);
    edge.add(first, study.alphabet.view());
    if (n < horizon)
      first = generate(study, d, prefix, sites, horizon, one);
    while (current < primary.size() && primary[current].number < x.number)
      ++current;
    require(current < primary.size() && primary[current].number == x.number &&
                std::ranges::equal(primary[current].proposal,
                                   Span(first.d.block).first(horizon)),
            "Generated positions differ from the original transfer");
    beyond.add(first, study.alphabet.view());
    terminal += first.d.terminal;
    if (++events % 2000 == 0)
      std::cerr << "Events " << events << "\n";
  }
  edge.close();
  beyond.close();
  std::cout << "events " << events << "\nterminal " << terminal << "\n";
}
} // namespace following

int main(int argc, char **argv) try {
  prose::require(argc == 5, "Use replies root split opening_directory output");
  following::run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
