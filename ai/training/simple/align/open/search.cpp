// Count every eligible origin on the complete piles. Match only the active
// questions. Reverse decisions still compare with every Simple candidate.
#include "../align.hpp"
#include <random>

namespace {
using namespace articles;
enum Pool { paired, fixed, scaled, dropout, pools };
using Strength = std::array<Id, pools>;
using Ranks = std::array<Wide, variants>;

// Four unsigned 16-bit fields keep the direct ordering when an English
// document count can exceed 255.
Wide pack(Wide a, Wide b = 0, Wide c = 0, Wide d = 0) {
  return (a << 48) | (b << 32) | (c << 16) | d;
}
Ranks rank(const Features &x, const Displacements &d) {
  auto n = x.origins(), r = x.greatest(), a = d.common;
  return {pack(n, r, d.forward, a),
          pack(a),
          pack(d.leading),
          pack(d.digits),
          pack(d.caps),
          x.words ? pack(x.words, x.word_rarity, a) : 0,
          x.adjacent ? pack(x.adjacent, x.pair_rarity, a) : 0,
          pack(r, n, a),
          pack(n, r, a),
          pack(n, r, d.backward, a),
          pack(d.forward, a),
          pack(d.backward, a),
          pack(n, a),
          x.words ? pack(x.words, x.word_rarity, d.forward, a) : 0};
}

std::vector<Id> read_ids(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  require(bytes && bytes % 4 == 0, "Incomplete array");
  std::vector<Id> ids(bytes / 4);
  std::ifstream stream(path, std::ios::binary);
  require(bool(stream.read(reinterpret_cast<char *>(ids.data()), bytes)),
          "Missing array");
  return ids;
}

struct Pile {
  const Path original, additions;
  const bool hidden;
  const Id first, total;
  const std::vector<Id> &translation;

  template <class F> void visit(bool added, F handle) const {
    const auto path = added ? additions : original;
    std::ifstream stream(path, std::ios::binary);
    require(bool(stream), "Cannot open pile");
    Row row;
    row.text.reserve(width);
    Id end = added ? total : first;
    for (Id i = added ? first : 0; i < end; ++i) {
      Id length;
      require(bool(stream.read(reinterpret_cast<char *>(&length), 4)) &&
                  length <= width,
              "Missing or oversized row");
      row.text.resize(length);
      if (length)
        require(bool(stream.read(reinterpret_cast<char *>(row.text.data()),
                                 4 * length)),
                "Incomplete row");
      for (auto &t : row.text) {
        if (added) {
          constexpr Id spelling = (1u << 29) - 1;
          Id code = t & spelling;
          require(code < translation.size(), "Extra spelling out of range");
          Id number = translation[code];
          t = number ? number | ((t & ~spelling) >> 7) : 0;
        }
        if (hidden && !(t & lower))
          t = 0;
      }
      handle(i, row);
    }
    require(stream.peek() == std::ifstream::traits_type::eof() && stream.eof(),
            "Unexpected extra paragraphs");
  }
};

// Shuffle all English tickets uniformly with a fixed generator. Preserve
// the existing independent order among the first pile's assigned tickets.
std::vector<Id> draw(Id first, Id total) {
  std::vector<Id> tickets(total);
  for (Id i = 0; i < total; ++i)
    tickets[i] = i;
  std::mt19937_64 rng(873021);
  for (Wide i = total; i > 1; --i) {
    Wide value;
    do {
      value = rng();
    } while (value < (-i) % i);
    std::swap(tickets[i - 1], tickets[value % i]);
  }
  std::sort(tickets.begin(), tickets.begin() + first);
  return tickets;
}

struct Site {
  Id start, count, active;
  Id seen = none;
  Id base = 0, full = 0, partial = 0;
  Strength strength{};
  bool adjacent;
  Site(Id start, Id count, Id active, bool adjacent)
      : start(start), count(count), active(active), adjacent(adjacent) {}
  void observe(Id i, Id first) {
    base += i < first;
    ++full;
    partial += i >= first || !(i % 2);
  }
  void finish(const Strength &limits) {
    Strength uses{base, full, full, partial};
    for (Id p = 0; p < pools; ++p)
      if (uses[p] && uses[p] <= limits[p])
        strength[p] = 1 + common_limit + limits[p] - count - uses[p];
  }
};

// Exact comparisons on the packed spelling IDs. Zero is neither an origin
// nor a valid pair, so it marks an empty bucket.
struct Lookup {
  struct Cell {
    Wide key = 0;
    Id slot = 0;
  };
  std::vector<Id> words;
  std::vector<Cell> pairs;
  Id shift;
  Lookup(Id vocabulary, Id size)
      : words(vocabulary + 1, none),
        pairs(std::bit_ceil(std::max(2u, 2 * size))),
        shift(64 - std::countr_zero(pairs.size())) {}
  Id bucket(Wide key) const {
    Id i = (key * 11400714819323198485ull) >> shift;
    while (pairs[i].key && pairs[i].key != key)
      i = (i + 1) & (pairs.size() - 1);
    return i;
  }
  void put(Wide key, Id slot) {
    if (key <= form)
      words[key] = slot;
    else
      pairs[bucket(key)] = {key, slot};
  }
  template <class F> void visit(const Row &row, F handle) const {
    Id previous = 0;
    for (Id t : row.text) {
      Id w = t & form;
      if (w && w < words.size()) {
        if (words[w] != none)
          handle(words[w]);
        if (previous) {
          Wide key = (Wide(previous) << word_bits) | w;
          auto cell = pairs[bucket(key)];
          if (cell.key)
            handle(cell.slot);
        }
        previous = w;
      } else
        previous = 0;
    }
  }
};

struct Directory {
  // Reuse the direct index's spelling and row layout on the Simple side only.
  std::vector<Wide> events;
  std::vector<Site> sites;
  const Rows &simple;
  std::vector<Id> address_of;
  Directory(const Rows &rows, const std::vector<Id> &active)
      : simple(rows), address_of(rows.size(), none) {
    require(simple.size() <= address, "Too many Simple paragraphs");
    for (Id j = 0; j < active.size(); ++j) {
      require(active[j] < simple.size() && address_of[active[j]] == none,
              "Invalid query addresses");
      address_of[active[j]] = j;
    }
    fill();
    for (Id a = 0; a < events.size();) {
      auto key = events[a] >> row_bits;
      Id b = a + 1;
      while (b < events.size() && (events[b] >> row_bits) == key)
        ++b;
      if (b - a <= common_limit) {
        auto middle =
            std::partition(events.begin() + a, events.begin() + b, [&](Wide x) {
              return address_of[x & address] != none;
            });
        sites.emplace_back(a, b - a, middle - (events.begin() + a), key > form);
      }
      a = b;
    }
  }
  void fill() {
    events.reserve(Wide(simple.tokens) * 2);
    for (Id j = 0; j < simple.size(); ++j) {
      Id previous = 0;
      for (Id t : simple[j].text) {
        Id w = t & form;
        if (w) {
          Wide word = (Wide(w) << row_bits) | j;
          events.push_back(word);
          if (previous)
            events.push_back((Wide(previous) << (row_bits + word_bits)) | word);
        }
        previous = w;
      }
    }
    require(events.size() < none, "Too many Simple positions");
    std::sort(events.begin(), events.end());
    events.erase(std::unique(events.begin(), events.end()), events.end());
  }
  Wide origin(const Site &s) const { return events[s.start] >> row_bits; }
  Id row(Id i) const { return events[i] & address; }
  Lookup index(bool questions) const {
    auto keep = [&](const Site &s) {
      return !questions || (s.active && std::ranges::max(s.strength) > 0);
    };
    Lookup table(simple.vocabulary,
                 std::count_if(sites.begin(), sites.end(), keep));
    for (Id j = 0; j < sites.size(); ++j)
      if (keep(sites[j]))
        table.put(origin(sites[j]), j);
    return table;
  }
  void count(const Pile &en, const Lookup &all, const Path &file) {
    for (bool added : {false, true})
      en.visit(added, [&](Id i, const Row &r) {
        all.visit(r, [&](Id j) {
          auto &s = sites[j];
          if (s.seen != i) {
            s.seen = i;
            s.observe(i, en.first);
          }
        });
      });
    auto scaled_limit = [&](Wide n) -> Id {
      return common_limit * n / simple.size();
    };
    Strength limits{common_limit, common_limit, scaled_limit(en.total),
                    scaled_limit(en.total - en.first / 2)};
    require(limits[scaled] + common_limit < (1u << 16), "Rarity overflow");
    std::ofstream out(file, std::ios::binary);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    for (auto &s : sites) {
      s.finish(limits);
      s.seen = none;
      if (s.active && std::ranges::max(s.strength)) {
        Wide key = origin(s);
        out.write(reinterpret_cast<const char *>(&key), sizeof(key));
        out.write(reinterpret_cast<const char *>(&s.strength),
                  sizeof(Strength));
      }
    }
    out.close();
    std::cout << sites.size() << " Simple origins, expanded caps "
              << limits[scaled] << " and " << limits[dropout] << '\n'
              << std::flush;
  }
};

struct Choice {
  Wide best = 0;
  Id row = none, ties = 0;
  void add(Wide score, Id i, const std::vector<Id> &tickets) {
    if (!score || score < best)
      return;
    if (score > best) {
      best = score;
      row = i;
      ties = 1;
    } else {
      ++ties;
      if (tickets[i] < tickets[row])
        row = i;
    }
  }
};

struct Slate {
  std::array<Choice, variants> votes;
  Id candidates = 0, mutual = 0;
};
static_assert(sizeof(Slate) == 16 * variants + 8 && sizeof(Strength) == 16);

struct Election {
  std::vector<Slate> results;
  std::vector<Row> leaders;
  void reserve(Id size) {
    results.resize(size);
    leaders.resize(size);
  }
  void add(const std::vector<Id> &tickets, Id q, Id i, const Row &row,
           const Ranks &values) {
    auto &result = results[q];
    ++result.candidates;
    Id before = result.votes[places].row;
    for (Id k = 0; k < variants; ++k)
      result.votes[k].add(values[k], i, tickets);
    if (before != result.votes[places].row)
      leaders[q].text = row.text;
  }
};

struct Search {
  const Pile &en;
  Directory &book;
  const std::vector<Id> &questions, &tickets;
  const Lookup &all, active;
  std::array<Election, pools> elections;
  struct Pending {
    bool touched = false;
    std::array<Features, pools> features{};
  };
  std::vector<Pending> pending;
  std::vector<Features> reverse;
  std::vector<Id> pos, touched;
  Id reverse_visit = none;
  Search(const Pile &en, Directory &book, const std::vector<Id> &questions,
         const std::vector<Id> &tickets, const Lookup &all)
      : en(en), book(book), questions(questions), tickets(tickets), all(all),
        active(book.index(true)), pending(questions.size()),
        reverse(book.simple.size()), pos(1u << word_bits, none) {
    require(Wide(en.total) + 6 * questions.size() < none,
            "Row number overflow");
    for (auto &e : elections)
      e.reserve(questions.size());
  }
  void set_positions(const Row &row) {
    for (Id j = 0; j < row.size(); ++j)
      if (row[j] && pos[row[j]] == none)
        pos[row[j]] = j;
  }
  void clear_positions(const Row &row) {
    for (Id t : row.text)
      pos[t & form] = none;
  }
  void compare(Id i, const Row &row) {
    touched.clear();
    bool original = i < en.first;
    bool retained = !original || i % 2 == 0;
    active.visit(row, [&](Id slot) {
      auto &s = book.sites[slot];
      if (s.seen == i)
        return;
      s.seen = i;
      auto &weight = s.strength;
      if (!(original && weight[paired]) && !weight[scaled] &&
          !(retained && weight[dropout]))
        return;
      for (Id j = s.start; j < s.start + s.active; ++j) {
        Id q = book.address_of[book.row(j)];
        auto &state = pending[q];
        if (!state.touched) {
          touched.push_back(q);
          state.touched = true;
        }
        auto &x = state.features;
        if (original && weight[paired])
          x[paired].observe(weight[paired], s.adjacent);
        if (weight[fixed])
          x[fixed].observe(weight[fixed], s.adjacent);
        if (weight[scaled])
          x[scaled].observe(weight[scaled], s.adjacent);
        if (retained && weight[dropout])
          x[dropout].observe(weight[dropout], s.adjacent);
      }
    });
    if (touched.empty())
      return;
    set_positions(row);
    for (Id q : touched) {
      // Exchanging the rows reverses displacement signs. Their largest
      // multiplicity, common spellings, capitals and leading run are symmetric.
      Displacements d(book.simple[questions[q]], row, pos);
      for (Id p = 0; p < pools; ++p) {
        const auto &x = pending[q].features[p];
        if (x.origins())
          elections[p].add(tickets, q, i, row, rank(x, d));
      }
      pending[q] = {};
    }
    clear_positions(row);
  }
  bool confirm(Id pool, Id question, const Row &row, Wide best) {
    // An equal or higher score from *any* other Simple row vetoes confirmation.
    touched.clear();
    --reverse_visit;
    all.visit(row, [&](Id slot) {
      auto &s = book.sites[slot];
      Id strength = s.strength[pool];
      if (!strength || s.seen == reverse_visit)
        return;
      s.seen = reverse_visit;
      for (Id j = s.start; j < s.start + s.count; ++j) {
        Id r = book.row(j);
        if (!reverse[r].origins())
          touched.push_back(r);
        reverse[r].observe(strength, s.adjacent);
      }
    });
    set_positions(row);
    bool seen = false, unique = true;
    for (Id j : touched) {
      Displacements d(book.simple[j], row, pos);
      Wide value = rank(reverse[j], d)[places];
      if (j == question) {
        require(value == best, "Asymmetric place score");
        seen = true;
      } else if (value >= best)
        unique = false;
      reverse[j] = {};
    }
    clear_positions(row);
    require(seen, "Missing reverse choice");
    return unique;
  }
  void save(Id pool, const Path &file) {
    auto &e = elections[pool];
    Wide proposals = 0;
    for (Id q = 0; q < questions.size(); ++q) {
      auto &result = e.results[q];
      auto choice = result.votes[places];
      proposals += result.candidates;
      result.mutual = choice.ties == 1 &&
                      confirm(pool, questions[q], e.leaders[q], choice.best);
    }
    std::ofstream stream(file, std::ios::binary);
    stream.exceptions(std::ios::badbit | std::ios::failbit);
    stream.write(reinterpret_cast<const char *>(e.results.data()),
                 e.results.size() * sizeof(Slate));
    stream.close();
    std::cout << file.filename() << ' ' << proposals << " proposals\n"
              << std::flush;
  }
};

void match(const Path &original, const Path &additions, const Path &out,
           const std::vector<Id> &queries, const std::vector<Id> &translation,
           Id extra, bool hidden) {
  const std::string prefix = hidden ? "hidden." : "visible.";
  Rows simple(original / "simple", hidden);
  require(extra < none - simple.size(), "Too many English paragraphs");
  Pile en{original / "en",       additions,  hidden, simple.size(),
          simple.size() + extra, translation};
  std::cout << prefix << ' ' << queries.size() << " questions among "
            << simple.size() << " Simple and " << en.total << " English rows\n"
            << std::flush;
  Directory book(simple, queries);
  auto all = book.index(false);
  book.count(en, all, out / (prefix + "origins"));
  auto tickets = draw(en.first, en.total);
  Search search(en, book, queries, tickets, all);
  auto compare = [&](Id i, const Row &r) { search.compare(i, r); };
  en.visit(false, compare);
  search.save(paired, out / (prefix + "paired"));
  search.save(fixed, out / (prefix + "fixed_base"));
  search.save(scaled, out / (prefix + "scaled_base"));
  en.visit(true, compare);
  search.save(fixed, out / (prefix + "fixed"));
  search.save(scaled, out / (prefix + "scaled"));
  search.save(dropout, out / (prefix + "dropout"));
}
} // namespace

int main(int argc, char **argv) try {
  require(
      argc == 7,
      "Expected public folder, extra positions, queries, translation, extra "
      "count and output");
  auto queries = read_ids(argv[3]), translation = read_ids(argv[4]);
  auto extra = std::stoul(argv[5]);
  require(extra < none && translation.front() == 0 &&
              std::ranges::max(translation) <= form,
          "Bad translation or count");
  for (bool hidden : {false, true})
    match(argv[1], argv[2], argv[6], queries, translation, extra, hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
