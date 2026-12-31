// Compare the positions of each supplied X in complete ordinary rows.
// We are never given the other account of a query article.
#include "learn.hpp"
#include <sstream>

namespace positions {
using namespace placement;
constexpr Id limit = 3, columns = limit * 2;
using Context = std::array<Id, columns>;
struct Counts {
  Id x = 0, y = 0, both = 0, neither = 0;
  void add(const Counts &c) {
    x += c.x;
    y += c.y;
    both += c.both;
    neither += c.neither;
  }
  Id size() const { return x + y + both + neither; }
};
Counts outcome(Slice side, const Link &k) {
  bool x = present(side, k.x.span()), y = present(side, k.y.span());
  return {x && !y, y && !x, x && y, !x && !y};
}

struct Vote {
  Id depth = 0;
  Counts counts;
  void try_with(Id rank, const Counts &c) {
    if (rank > depth) {
      counts = {};
      depth = rank;
    }
    if (rank == depth)
      counts.add(c);
  }
};

struct Location {
  Id page, position;
};
struct Record {
  Link pair;
  std::vector<Location> seen, asked;
  Id round, count;
};
using Requests = std::vector<Record>;

struct Vocabulary {
  std::unordered_map<std::string, Id> numbers;
  explicit Vocabulary(const Corpus &data) {
    for (Id i = 3; i < data.word.size(); ++i)
      numbers.emplace(data.word[i], i);
  }
  Line read(const std::string &raw, bool ordinary) const {
    Line out;
    if (ordinary)
      out.push_back(start);
    std::istringstream s(raw);
    for (std::string token; s >> token;) {
      auto it = numbers.find(token);
      if (it != numbers.end())
        out.push_back(it->second);
      else if (ordinary)
        out.push_back(UINT32_MAX);
      else
        throw std::runtime_error("Unknown proposal");
    }
    if (ordinary)
      out.push_back(end);
    else
      require(!out.empty() && out.size() <= width, "Invalid interval");
    return out;
  }
  Requests load(const Path &path) const {
    std::ifstream source(path);
    Requests entries;
    for (std::string line; std::getline(source, line);) {
      std::istringstream fields(line);
      std::string x, y;
      Id r, n;
      std::getline(fields, x, '\t');
      std::getline(fields, y, '\t');
      require(bool(fields >> r >> n) && 1 <= r && r <= 3 && n >= 2,
              "Expected round and support");
      entries.push_back(
          {Link{Mass(read(x, false)), Mass(read(y, false))}, {}, {}, r, n});
    }
    require(source.eof(), "Cannot read proposals");
    return entries;
  }
};

struct Hash {
  size_t operator()(const Context &c) const {
    size_t h = 0;
    for (Id w : c)
      h = (h * 1000003) ^ w;
    return h;
  }
};

using Index = std::unordered_map<Context, Counts, Hash>;

Context flank(Slice s, Id at, Id w) {
  Context c{};
  for (Id k = 0; k < limit; ++k) {
    if (at > k)
      c[k] = s[at - k - 1];
    if (at + w + k < s.size())
      c[k + limit] = s[at + w + k];
  }
  return c;
}

Context reverse(Context c) {
  std::rotate(c.begin(), c.begin() + limit, c.end());
  return c;
}

template <class F> void visit(Context c, Id reach, F f) {
  // Zero means this distance was not asked for. We stop at a
  // boundary and never count the same boundary more than once.
  Context key{};
  for (Id l = 0; l <= reach; ++l) {
    if (l) {
      if (!c[l - 1])
        break;
      key[l - 1] = c[l - 1];
    }
    std::fill(key.begin() + limit, key.end(), 0);
    for (Id r = 0; r <= reach; ++r) {
      if (r) {
        if (!c[r + limit - 1])
          break;
        key[r + limit - 1] = c[r + limit - 1];
      }
      f(key, l, r);
    }
  }
}

enum Metric {
  all,
  joint,
  left,
  right,
  back,
  near,
  wide,
  exact,
  turned,
  anyway,
  away,
  measures
};
struct Claim {
  Id number, page, position;
  std::array<Vote, measures> votes{};
};
static_assert(sizeof(Claim) == (3 + measures * 5) * 4);

inline Id depth(Id l, Id r) { return 10 * std::min(l, r) + l + r; }
struct Columns {
  Index table, remote;
  static Context far(const Context &c) { return Context{c[1], c[1 + limit]}; }
  void add(const Context &c, const Counts &seen) {
    visit(c, limit, [&](Context k, Id, Id) { table[k].add(seen); });
    if (c[1] && c[1 + limit])
      remote[far(c)].add(seen);
  }

  Claim predict(Id number, Location pos, Context c) const {
    Claim item{number, pos.page, pos.position - 1};
    auto &v = item.votes;
    visit(c, limit, [&](const Context &k, Id l, Id r) {
      auto p = table.find(k);
      if (p == table.end())
        return;
      auto &n = p->second;
      if (!(l + r))
        v[all].try_with(0, n);
      v[joint].try_with(depth(l, r), n);
      v[wide].try_with(10 * (l + r) + std::min(l, r), n);
      if (!r)
        v[left].try_with(l, n);
      if (!l)
        v[right].try_with(r, n);
      if (l <= 1 && r <= 1)
        v[near].try_with(depth(l, r), n);
      if (l == 1 && r == 1)
        v[exact].try_with(1, n);
    });
    visit(reverse(c), limit, [&](const Context &k, Id l, Id r) {
      auto p = table.find(k);
      if (p == table.end())
        return;
      v[back].try_with(depth(l, r), p->second);
      if (l == 1 && r == 1)
        v[turned].try_with(1, p->second);
    });
    v[anyway] = v[exact];
    if (c[0] != c[limit] && v[turned].depth)
      v[anyway].try_with(1, v[turned].counts);
    if (c[1] && c[1 + limit]) {
      auto p = remote.find(far(c));
      if (p != remote.end())
        v[away].try_with(1, p->second);
    }
    for (auto &choice : v) {
      // Two matching contexts at the same maximum disagree on
      // their left width. Their intersection would match the union
      // and improve the rank. Thus a tied vote counts each page once.
      require(choice.counts.size() <= v[all].counts.size(), "Double vote");
    }
    return item;
  }
};

struct Study {
  Corpus data;
  Vocabulary vocabulary;
  Requests cases;
  std::unordered_map<Id, Line> starts;
  std::unordered_map<Id, std::vector<Line>> competing;
  std::vector<Line> queries;
  bool common;

  Study(const Path &base, const Path &lex, bool alternatives)
      : data(base), vocabulary(data), cases(vocabulary.load(lex)),
        common(alternatives) {
    std::map<Mass, Line> groups;
    for (Id i = 0; i < cases.size(); ++i) {
      starts[cases[i].pair.x.tokens[0]].push_back(i);
      groups[cases[i].pair.x].push_back(i);
    }
    for (auto &[x, ids] : groups)
      if (ids.size() >= 2)
        competing[x.tokens[0]].push_back(std::move(ids));
  }

  // Compare alternatives of the same X on identical ordinary subjects.
  // Training must admit every alternative. A query needs any two.
  void rivals(Slice row, Id page, bool query) {
    Line eligible;
    for (Id i = 1; i + 1 < row.size(); ++i) {
      auto it = competing.find(row[i]);
      if (it == competing.end())
        continue;
      for (const auto &group : it->second) {
        auto x = cases[group.front()].pair.x.span();
        if (!fits(row, i, x) || present(row, x, i))
          continue;
        eligible.clear();
        for (Id id : group) {
          if (!present(row, cases[id].pair.y.span()))
            eligible.push_back(id);
          else if (!query)
            break;
        }
        if (query ? eligible.size() < 2 : eligible.size() != group.size())
          continue;
        for (Id id : eligible)
          (query ? cases[id].asked : cases[id].seen).push_back({page, i});
      }
    }
  }

  void note(Slice row, Id page, bool query) {
    if (common)
      return rivals(row, page, query);
    for (Id i = 1; i + 1 < row.size(); ++i) {
      auto it = starts.find(row[i]);
      if (it == starts.end())
        continue;
      for (Id id : it->second) {
        auto &entry = cases[id];
        auto &k = entry.pair;
        if (fits(row, i, k.x.span()) && !present(row, k.x.span(), i) &&
            !present(row, k.y.span()))
          (query ? entry.asked : entry.seen).push_back({page, i});
      }
    }
  }

  void collect(const Path &input) {
    for (Id i = 0; i < data.rows.size(); ++i)
      note(data.rows[i].en, i, false);
    std::ifstream source(input);
    for (std::string line; std::getline(source, line);) {
      queries.push_back(vocabulary.read(line, true));
      note(queries.back(), queries.size() - 1, true);
    }
    require(source.eof(), "Ordinary queries missing");
  }

  void publish(const Path &out) const {
    std::ofstream file;
    file.exceptions(std::ios::failbit | std::ios::badbit);
    file.open(out, std::ios::binary);
    uint64_t hits = 0, train = 0;
    Id n = 0;
    for (Id k = 0; k < cases.size(); ++k) {
      auto &entry = cases[k];
      train += entry.seen.size();
      if (entry.asked.empty())
        continue;
      ++n;
      Id w = entry.pair.x.size();
      Columns columns;
      for (auto loc : entry.seen) {
        auto &r = data.rows[loc.page];
        columns.add(flank(r.en, loc.position, w),
                    outcome(r.simple, entry.pair));
      }
      for (auto loc : entry.asked) {
        auto c = flank(queries[loc.page], loc.position, w);
        auto answer = columns.predict(k, loc, c);
        if (common) {
          constexpr std::array keep{all, joint, left, right, back, near};
          std::array<Id, 3 + 3 * keep.size()> short_record{k, loc.page,
                                                           loc.position - 1};
          unsigned j = 3;
          for (auto m : keep) {
            const auto &votes = answer.votes[m].counts;
            short_record[j++] = votes.y;
            short_record[j++] = votes.y + votes.neither;
            short_record[j++] = votes.size();
          }
          file.write(reinterpret_cast<const char *>(short_record.data()),
                     sizeof short_record);
        } else
          file.write(reinterpret_cast<const char *>(&answer), sizeof answer);
        ++hits;
      }
    }
    file.close();
    std::cout << cases.size() << " exchanges with " << train
              << " ordinary training observations, " << queries.size()
              << " rows, " << hits << " opportunities for " << n
              << " exchanges\n";
  }
};
} // namespace positions
int main(int argc, char **argv) try {
  using namespace positions;
  require(argc == 5 || (argc == 6 && std::string(argv[5]) == "rivals"),
          "Expected training data, proposals, unlabelled ordinary "
          "queries and output");
  Study work(argv[1], argv[2], argc == 6);
  work.collect(argv[3]);
  work.publish(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
