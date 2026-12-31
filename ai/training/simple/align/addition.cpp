// Preserve all prior placements. Add a distinct X ↔ Y only once per
// comparison, optionally permitting new proposals at a shared origin.
#include "align.hpp"
#include <unordered_set>
using namespace articles;
namespace {
enum Table { first, again, known, wrong, ntables };
constexpr std::array<std::string_view, ntables> files{"direct", "twice",
                                                      "supplied", "rotate"};
enum Test {
  original,
  local,
  extended,
  paired,
  rotation,
  opposite_side,
  any,
  attested,
  expands,
  permuted,
  tests
};
constexpr std::array<std::string_view, tests> test_names{
    "original",      "local", "extended", "paired",  "rotation",
    "opposite_side", "any",   "attested", "expands", "permuted"};
constexpr Id raw(Id w) { return w & form; }
constexpr Wide frame(Id x, Id a, int d) {
  return (((Wide(x) << word_bits) | a) << 3) | Id(d + 3);
}
struct Lexicon {
  using Entry = std::array<Id, ntables>;
  std::vector<Entry> y, x;
  std::unordered_set<Wide> witness;
  Lexicon(const Path &directory, Id n) : y(n), x(n) {
    for (Id rule = 0; rule < ntables; ++rule) {
      std::ifstream f(directory / files[rule]);
      Id a, b;
      while (f >> a >> b) {
        require(a && b && a < n && b < n && !y[a][rule] && !x[b][rule],
                "Invalid exchange");
        y[a][rule] = b;
        x[b][rule] = a;
      }
      require(f.eof(), "Missing exchange table");
    }
    std::ifstream f(directory / "support");
    Id a, b;
    int d;
    while (f >> a >> b >> d) {
      require(a < n && y[a][first] && b && b < n && d >= -3 && d <= 3 && d,
              "Invalid signed witness");
      witness.insert(frame(a, b, d));
    }
    require(f.eof(), "Missing witness table");
  }
};
struct Side {
  const Rows &all;
  std::vector<std::vector<At>> single;
  Side(const Rows &rows, const std::vector<Lexicon::Entry> &links)
      : all(rows), single(rows.size()) {
    std::vector<Id> count(links.size());
    for (Id i = 0; i < all.size(); ++i) {
      for (auto token : all[i].text)
        ++count[raw(token)];
      for (auto t : all[i].first) {
        Id w = raw(t.value);
        if (count[w] == 1 &&
            std::ranges::any_of(links[w], [](Id v) { return v != 0; }))
          single[i].push_back({w, t.at});
        count[w] = 0;
      }
    }
  }
};
Id anchor(const Row &r, int j) {
  if (j < 0 || j >= int(r.size()) || r.text[j] & numeric)
    return 0;
  return r[j];
}
bool contains(const Row &r, Id w) {
  return std::ranges::any_of(r.first, [w](At u) { return raw(u.value) == w; });
}
struct Request {
  std::vector<Id> position, unique;
  explicit Request(Id n) : position(n, none), unique(n, none) {}
  void update(const Side &s, Id j, bool enable) {
    for (auto item : s.all[j].first)
      position[raw(item.value)] = enable ? item.at : none;
    for (auto item : s.single[j])
      unique[item.value] = enable ? item.at : none;
  }
};
struct Sources {
  // Frame is unique per row because each proposed filler is unique.
  struct Posting {
    Id start, n;
  };
  std::vector<Id> matches;
  std::vector<std::vector<Posting>> rows;
  Sources(const Side &en, const Side &simple, const Lexicon &lex, Id rule)
      : rows(simple.all.size()) {
    constexpr Id packed_limit = 1u << (64 - word_bits - 3 - row_bits);
    std::vector<Id> code(lex.y.size()), partner(1);
    for (Id x = 1; x < code.size(); ++x)
      if (Id y = lex.y[x][rule]) {
        code[x] = partner.size();
        partner.push_back(y);
      }
    require(partner.size() <= packed_limit, "Too many exchanges");
    std::vector<Wide> events;
    auto collect = [&](const Side &side, bool ordinary) {
      for (Id i = 0; i < side.all.size(); ++i) {
        for (auto t : side.single[i]) {
          Id x = ordinary ? t.value : lex.x[t.value][rule];
          if (!code[x])
            continue;
          for (int d = -3; d <= 3; ++d) {
            Id a = anchor(side.all[i], int(t.at) - d);
            if (a && d) {
              auto f = frame(code[x], a, d);
              events.push_back((f << row_bits) |
                               (ordinary ? i : i + en.all.size()));
            }
          }
        }
      }
    };
    collect(en, true);
    collect(simple, false);
    std::ranges::sort(events);
    for (size_t a = 0; a < events.size();) {
      Wide key = events[a] >> row_bits;
      auto b = a + 1;
      while (b < events.size() && (events[b] >> row_bits) == key)
        ++b;
      if (b - a <= 2 * common_limit) {
        auto k = a;
        while (k < b && (events[k] & address) < en.all.size())
          ++k;
        if (a < k && k < b && k - a <= common_limit && b - k <= common_limit) {
          Id y = partner[key >> (word_bits + 3)];
          auto x = lex.x[y][rule];
          Id start = matches.size();
          for (auto i = a; i < k; ++i) {
            Id p = events[i] & address;
            if (!contains(en.all[p], y))
              matches.push_back(p);
          }
          Id n = matches.size() - start;
          if (n)
            for (auto j = k; j < b; ++j) {
              Id p = (events[j] & address) - en.all.size();
              if (!contains(simple.all[p], x))
                rows[p].push_back({start, n});
            }
        }
      }
      a = b;
    }
  }
  template <typename F> void visit(Id j, F add) const {
    for (auto item : rows[j])
      for (Id k = item.start; k < item.start + item.n; ++k)
        add(matches[k]);
  }
};
using Values = std::array<Id, tests>;
Values additional(const Side &source, Id i, const Row &simple,
                  const Request &query, const Lexicon &lex) {
  const auto &ordinary = source.all[i];
  Values count{};
  for (auto t : source.single[i]) {
    Id x = t.value;
    if (query.position[x] != none)
      continue;
    for (Id k = 0; k < ntables; ++k) {
      Id y = lex.y[x][k];
      if (!y || query.unique[y] == none || contains(ordinary, y))
        continue;
      int j = query.unique[y];
      bool aligned = false, back = false, observed = false;
      for (int d = -3; d <= 3; ++d) {
        if (!d)
          continue;
        Id a = anchor(ordinary, int(t.at) - d);
        if (!a)
          continue;
        if (a == anchor(simple, j - d)) {
          aligned = true;
          if (k == first && lex.witness.contains(frame(x, a, d)))
            observed = true;
        }
        if (k == first && a == anchor(simple, j + d))
          back = true;
      }
      count[local + k] += aligned;
      if (k == first) {
        ++count[any];
        count[opposite_side] += back;
        count[attested] += observed;
      }
    }
  }
  count[expands] = count[local];
  count[permuted] = count[rotation];
  return count;
}
struct Results {
  std::array<std::vector<Vote>, tests> votes;
  explicit Results(Id n) {
    for (auto &group : votes)
      group.resize(n);
  }
  void save(const Path &folder, const std::string &mode,
            const std::string &language) {
    for (Id k = 0; k < tests; ++k) {
      const auto &data = votes[k];
      auto path =
          folder / (mode + "." + std::string(test_names[k]) + "." + language);
      std::ofstream out(path, std::ios::binary);
      out.exceptions(std::ios::failbit | std::ios::badbit);
      out.write(reinterpret_cast<const char *>(data.data()),
                data.size() * sizeof(Vote));
      out.close();
    }
  }
};
struct Candidate {
  Features literal;
  bool lift = false, shuffle = false;
  bool fresh() const { return !literal.origins() && !lift && !shuffle; }
};
void search(const Path &folder, const Path &mappings, const Path &out,
            bool hidden) {
  Rows ordinary(folder / "en", hidden), simple(folder / "simple", hidden);
  Id n = 0;
  // Hidden rows may omit a rare spelling that has a learned correspondence.
  std::ifstream f(mappings / "vocabulary");
  require(bool(f >> n) &&
              n > std::max(ordinary.vocabulary, simple.vocabulary) &&
              n <= 1u << word_bits,
          "Bad vocabulary count");
  Lexicon lex(mappings, n);
  Side first_side(ordinary, lex.y), second_side(simple, lex.x);
  Sources added(first_side, second_side, lex, first),
      mixed(first_side, second_side, lex, wrong);
  Origins usual(ordinary, simple);
  Results en(ordinary.size()), s(simple.size());
  Request query(n);
  std::vector<Features> counts(ordinary.size());
  std::vector<Candidate> mask(ordinary.size());
  std::vector<Id> touched;
  std::array<Wide, tests> active{}, extra{};
  Wide comparisons = 0;
  for (Id j = 0; j < simple.size(); ++j) {
    query.update(second_side, j, true);
    touched.clear();
    usual.collect(j, counts, [&](Id i) { touched.push_back(i); });
    for (Id i : touched) {
      mask[i].literal = counts[i];
      counts[i] = {};
    }
    auto visit = [&](Id i, bool unrotated) {
      auto &z = mask[i];
      if (z.fresh())
        touched.push_back(i);
      if (unrotated)
        z.lift = true;
      else
        z.shuffle = true;
    };
    added.visit(j, [&](Id i) { visit(i, true); });
    mixed.visit(j, [&](Id i) { visit(i, false); });
    for (Id i : touched) {
      auto &c = mask[i];
      bool base = c.literal.origins();
      auto plus = additional(first_side, i, simple[j], query, lex);
      auto original_score =
          Displacements(ordinary[i], simple[j], query.position)
              .rank(c.literal)[places];
      comparisons += base;
      for (Id k = 0; k < tests; ++k) {
        if (!base && !(k == expands && c.lift) && !(k == permuted && c.shuffle))
          continue;
        require(base || plus[k], "New candidate lacks qualifying alignment");
        require(plus[k] + c.literal.origins() < 256, "Counter overflow");
        Id rank = original_score + (plus[k] << 24);
        en.votes[k][i].add(rank, j);
        s.votes[k][j].add(rank, i);
        active[k] += bool(plus[k]);
        extra[k] += !base;
      }
      c = {};
    }
    query.update(second_side, j, false);
  }
  std::string mode = hidden ? "hidden" : "visible";
  en.save(out, mode, "en");
  s.save(out, mode, "simple");
  for (Id k = 0; k < tests; ++k)
    std::cout << mode << '\t' << test_names[k] << '\t' << comparisons << '\t'
              << active[k] << '\t' << extra[k] << '\n';
  std::cout << std::flush;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected unpaired public folder, output and map folder");
  for (bool hidden : {true, false})
    search(argv[1], argv[3], argv[2], hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
