// Hold fixed which X was selected for a blank prompt. Test the dictionary's
// additional restriction on Y against equally many examples containing X.
#include "catalog.hpp"
#include "tally.hpp"
#include <deque>
#include <sstream>
namespace {
using namespace describe;

enum Group {
  partner,
  source,
  omissions,
  same_amount,
  omitted_same_amount,
  groups
};
constexpr std::array<const char *, groups> labels{
    "partner", "source", "omissions", "same_amount", "omitted_same_amount"};

struct Observation {
  Example words;
  bool omissions = false, partner = false;
};
struct Pool {
  Link role;
  std::deque<Observation> rows;
  Id n = 0, omitted = 0;
  void add(const Rows &r, Id i) {
    Id width_x = width(role.x);
    auto &row = rows.emplace_back();
    row.omissions = absent(r.y, role.x) && absent(r.x, role.y);
    row.partner = row.omissions && unique(r.y, role.y) != none;
    n += row.partner;
    omitted += row.omissions;
    auto &e = row.words;
    e.page = r.ordinal();
    e.p = i;
    e.n = r.y.size();
    e.sites = Around(r.x, i, width_x);
    std::ranges::copy(r.y, e.words.begin());
    for (Id j = 0; j < r.y.size(); ++j) {
      Id word = r.y[j];
      if (!r.letters[word])
        continue;
      Id pos = unique(r.x, {word, 0, 0});
      if (pos == none || (pos >= i && pos < i + width_x))
        continue;
      int d = int(pos) - int(pos < i ? i : i + width_x - 1);
      if (std::abs(d) <= int(flank))
        e.marks[j] = d;
    }
  }
};
struct Request {
  Pool *pool;
  Id i, expected;
};
struct Held {
  std::map<Id, Request> prompts;
  std::map<Link, Pool> bank;
  Held(const Reader &r, const Path &examples, const Path &trace) {
    std::map<std::pair<std::string, std::string>, Link> keys;
    for (auto &e : read<Entry>(examples / "entries"))
      if (e.flag & 4)
        keys[{r.words.show(e.role.x), r.words.show(e.role.y)}] = e.role;
    std::ifstream f(trace);
    std::string row;
    require(bool(std::getline(f, row)), "Missing issue trace");
    while (std::getline(f, row)) {
      std::istringstream line(row);
      std::array<std::string, 9> fields;
      for (auto &value : fields)
        if (!std::getline(line, value, '\t'))
          throw std::runtime_error("Truncated issue");
      require(fields[1] == "0", "Expected full answers");
      Id ordinal = std::stoul(fields[0]), i = std::stoul(fields[4]);
      Id n = std::stoul(fields[8]);
      auto &role = keys.at({fields[2], fields[3]});
      auto &pool = bank[role];
      pool.role = role;
      require(prompts.emplace(ordinal, Request{&pool, i, n}).second,
              "Extra issue");
    }
  }
  void learn(const Path &dir, bool pilot) {
    Rows rows(dir);
    std::vector<uint8_t> valid(rows.letters.size());
    Dictionary<std::vector<Pool *>> sites;
    for (auto &[role, pool] : bank) {
      valid[role.x[0]] |= 1u << width(role.x);
      sites[role.x].push_back(&pool);
    }
    while (rows.next()) {
      if (group(rows.ordinal()) != 3 || (pilot && rows.ordinal() % 10 != 4) ||
          !rows.paired() || rows.y.size() > ceiling)
        continue;
      for (Id i = 0; i < rows.x.size(); ++i) {
        auto allow = valid[rows.x[i]];
        for (Id n = 1; allow && n <= limit && i + n <= rows.x.size(); ++n) {
          if (!(allow & (1u << n)))
            continue;
          auto x = part(rows.x, i, n);
          auto it = sites.find(x);
          if (it == sites.end() || unique(rows.x, x) != i)
            continue;
          for (auto *pool : it->second)
            pool->add(rows, i);
        }
      }
    }
    uint64_t count = 0;
    for (auto &[role, pool] : bank)
      count += pool.rows.size();
    std::cout << prompts.size() << " fixed alignments on " << bank.size()
              << " roles with " << count << " earlier uses of X\n";
  }
};
struct Match {
  Id total, wanted, used = 0, seen = 0;
  bool next() {
    uint64_t site = uint64_t(2 * used + 1) * total / (2 * wanted);
    bool yes = seen++ == site;
    used += yes;
    return yes;
  }
};
struct Ballots {
  Poll raw, movement;
  Id seen = 0;
  void add(const Example &e, const Transfer &t, Rank rank) {
    ++seen;
    raw.add(rank, e, e.words, e.words, 0);
    movement.add(rank, e, t.shape, t.words, t.changes);
  }
};
struct Trial {
  std::array<Ballots, groups> cases;
  explicit Trial(const Request &source_site, const Reader &r) {
    auto &book = *source_site.pool;
    require(book.n == source_site.expected && book.n, "Different witness pool");
    auto &role = book.role;
    auto p = r.paragraph;
    require(unique(p, role.x) == source_site.i && absent(p, role.y),
            "Invalid nominated interval");
    Around now(p, source_site.i, width(role.x));
    Match all{Id(book.rows.size()), book.n}, clean{book.omitted, book.n};
    for (auto &row : book.rows) {
      auto &e = row.words;
      Rank rank = exact(e, now);
      Transfer t(e, now, r.letters);
      auto offer = [&](Group k) { cases[k].add(e, t, rank); };
      offer(source);
      if (all.next())
        offer(same_amount);
      if (row.omissions) {
        offer(omissions);
        if (clean.next())
          offer(omitted_same_amount);
        if (row.partner)
          offer(partner);
      }
    }
    require(all.used == book.n && clean.used == book.n &&
                cases[partner].seen == book.n,
            "Unequal article counts");
  }
};
struct Report {
  std::ofstream plain, changed;
  void start(const Path &dest, Id i) {
    std::string name = labels[i];
    plain.open(dest / (name + "_raw.tsv"));
    changed.open(dest / (name + ".tsv"));
  }
  void issue(const Reader &r, const Ballots &votes, std::ostream &record) {
    auto old = votes.raw.winner(), current = votes.movement.winner();
    auto send = [&](std::ostream &f, const Winner &w) {
      r.answer(f, Cells(w.leading.chosen).first(w.leading.first->n));
    };
    send(plain, old);
    send(changed, current);
    record << '\t' << votes.seen << '\t' << current.quality.first << '\t'
           << current.quality.second << '\t' << current.total << '\t'
           << current.leading.votes << '\t' << old.leading.votes << '\t'
           << current.leading.first->page << '\t' << old.leading.first->page;
  }
  void finish() {
    plain.close();
    changed.close();
    require(!!plain && !!changed, "Reply write failed");
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace describe;
  require(argc == 6 || (argc == 7 && std::string(argv[6]) == "pilot"),
          "Need observations, examples, requests, trace and destination");
  Reader r(argv[1], argv[3]);
  Held study(r, argv[2], argv[4]);
  study.learn(argv[1], argc == 7);
  Path dest = argv[5];
  std::filesystem::create_directories(dest);
  std::array<Report, groups> sheets;
  std::ofstream details(dest / "groups.trace");
  details << "page";
  for (Id i = 0; i < groups; ++i) {
    sheets[i].start(dest, i);
    for (auto name : {"articles", "agreement", "both", "closest", "support",
                      "raw_support", "moving", "unchanged"})
      details << '\t' << labels[i] << '_' << name;
  }
  details << '\n';
  while (r.next()) {
    require(r.known.empty(), "Expected a blank prompt");
    auto it = study.prompts.find(r.page);
    if (it == study.prompts.end()) {
      for (auto &s : sheets) {
        r.pass(s.plain);
        r.pass(s.changed);
      }
      continue;
    }
    Trial review(it->second, r);
    details << r.page;
    for (Id i = 0; i < groups; ++i)
      sheets[i].issue(r, review.cases[i], details);
    details << '\n';
    study.prompts.erase(it);
  }
  details.close();
  require(!!details && study.prompts.empty(), "Unmatched issue");
  for (auto &s : sheets)
    s.finish();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
