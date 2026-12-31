// All-prefix search by column intersections over completion/index.py.
// Compile with g++ -std=c++20 -O3. No reference text enters this program.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <unordered_map>
#include <utility>
#include <vector>

using Id = std::uint32_t;
using Row = std::vector<Id>;
constexpr Id missing = std::numeric_limits<Id>::max();
constexpr Id stop = 0;
constexpr Id block = 32;

struct Table {
  size_t size;
  const Id *data;
  explicit Table(const std::string &path) {
    int fd = open(path.c_str(), O_RDONLY);
    struct stat st{};
    if (fd < 0 || fstat(fd, &st) || !st.st_size || st.st_size % sizeof(Id))
      throw std::runtime_error("Missing or invalid table " + path);
    void *p = mmap(nullptr, st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (p == MAP_FAILED)
      throw std::runtime_error("Cannot map " + path);
    size = st.st_size / sizeof(Id);
    data = static_cast<const Id *>(p);
    if (size >= missing)
      throw std::runtime_error("Table too long");
  }
  Table(const Table &) = delete;
  ~Table() { munmap(const_cast<Id *>(data), size * sizeof(Id)); }
  Id operator[](Id i) const { return data[i]; }
};

// Locate a rare projection of up to three consecutive clues. A list
// contains positions of the nearest clue in the projection. The missing
// position therefore lies 'distance' to the right of each list entry.
struct Slice {
  Id start = 0, size = missing, distance = 0;
};

struct Tally {
  Id epoch = 0;
  Id document = 0;
  Id count = 0;
  Id first = missing;
  bool confirmed = false;
};

struct Selection {
  Id word = missing;
  Id count = 0;
  Id first = missing;
};

struct Vote {
  Selection literal, confirmed;
  bool allows_local = false;
};

// A Matrix holds the positions still possible under every chosen column.
// When the projection has few entries, store its matching targets. Otherwise
// keep just its address and test all constraints on demand.
constexpr Id store_limit = 16384;
struct Matrix {
  Row columns;
  Slice best;
  Row targets;
  bool explicit_ids() const { return !targets.empty(); }
};

struct Answer {
  Id word = missing;
  Row columns;
  bool allows_local = false;
};

using Key = std::vector<std::pair<Id, Id>>;

struct Corpus {
  Table text, positions, starts, counts;
  Row docs;
  Row blocks;
  std::vector<Tally> score;
  std::map<Key, Vote> saved;
  Id epoch = 0;
  Id mode = missing;

  Corpus(const std::string &folder, const std::string &docfile)
      : text(folder + "/text"), positions(folder + "/positions"),
        starts(folder + "/starts"), counts(folder + "/counts"),
        score(counts.size - 1) {
    if (counts[counts.size - 1] != positions.size ||
        starts[starts.size - 1] != text.size)
      throw std::runtime_error("Mismatched index tables");
    std::ifstream ids(docfile);
    std::unordered_map<std::string, Id> names;
    std::string line;
    docs.reserve(starts.size - 1);
    while (std::getline(ids, line))
      docs.push_back(names.emplace(line, names.size()).first->second);
    if (docs.size() + 1 != starts.size)
      throw std::runtime_error("Document/row mismatch");
    Id r = 0;
    for (size_t p = 0; p < text.size; p += block) {
      while (starts[r + 1] <= p)
        ++r;
      blocks.push_back(r);
    }
    Id largest = 0;
    for (Id w = 1; w + 1 < counts.size; ++w) {
      Id n = counts[w + 1] - counts[w];
      if (n > largest) {
        largest = n;
        mode = w;
      }
    }
  }

  Id row(Id pos) const {
    Id r = blocks[pos / block];
    while (pos >= starts[r + 1])
      ++r;
    return r;
  }

  Slice projection(const Row &x, Id d, Id length) const {
    Id word = x[d];
    if (word == missing)
      return {0, 0, d};
    Id lo = counts[word], hi = counts[word + 1];
    if (length > 1) {
      std::uint64_t stride = counts.size - 1;
      std::uint64_t from = x[d + 1] * stride + (length > 2 ? x[d + 2] : 0);
      std::uint64_t to = from + (length > 2 ? 1 : stride);
      auto boundary = [&](std::uint64_t val) {
        auto it = std::lower_bound(
            positions.data + lo, positions.data + hi, val,
            [&](Id p, std::uint64_t v) {
              return (text[p - 1] ? text[p - 1] * stride + text[p - 2] : 0) < v;
            });
        return static_cast<Id>(it - positions.data);
      };
      hi = boundary(to);
      lo = boundary(from);
    }
    return {lo, hi - lo, d};
  }

  // Visit every eligible target once. An early exit is used only to prove
  // existence. A position at End can answer but cannot be an input clue.
  template <class Function>
  bool scan(const Row &x, const Row &cols, Slice list, Function f) const {
    auto end = list.start + list.size;
    for (Id i = list.start; i < end; ++i) {
      Id a = positions[i], p = a + list.distance;
      if (p >= text.size || p < cols.back())
        continue;
      bool matches = true;
      for (Id d : cols) {
        if (text[p - d] != x[d]) {
          matches = false;
          break;
        }
      }
      if (!matches)
        continue;
      Id r = row(a);
      if (p < starts[r + 1] && p >= starts[r] + cols.back() && f(p, r))
        return true;
    }
    return false;
  }

  bool supported(Id p, Id r) {
    auto &v = score[text[p]];
    if (v.epoch != epoch) {
      v.epoch = epoch;
      v.document = docs[r];
    }
    return v.document != docs[r];
  }

  // Tentatively intersect the current matrix with one farther column.
  // Failure must leave the old matrix intact for testing the next one.
  bool add(Matrix &m, const Row &x, Id d, bool literal = false) {
    if (x[d] == missing)
      return false;
    Id len = 1;
    while (len < 3 && len <= m.columns.size() &&
           m.columns[m.columns.size() - len] == d - len)
      ++len;
    Slice new_list = projection(x, d - len + 1, len);
    if (!new_list.size)
      return false;
    Slice best = new_list.size < m.best.size ? new_list : m.best;
    if (!literal && best.size < 2)
      return false;
    // Once several constraints accumulate, retain a small intersection
    // even when its smallest consecutive projection is very large.
    bool compact =
        m.explicit_ids() || best.size <= store_limit || m.columns.size() >= 3;
    Row targets;
    bool ok = false;
    ++epoch;
    auto visit = [&](Id p, Id r) {
      if (compact && targets.size() >= store_limit) {
        compact = false;
        targets.clear();
      }
      if (compact)
        targets.push_back(p);
      ok = ok || literal || supported(p, r);
      return ok && !compact;
    };
    m.columns.push_back(d);
    if (m.explicit_ids() && m.targets.size() <= new_list.size) {
      for (Id p : m.targets) {
        Id r = row(p);
        if (p >= starts[r] + d && text[p - d] == x[d])
          visit(p, r);
      }
    } else {
      scan(x, m.columns, best, visit);
    }
    if (!ok) {
      m.columns.pop_back();
      return false;
    }
    m.best = best;
    m.targets = std::move(targets);
    return true;
  }

  Vote tally(const Row &x, const Matrix &m, Id local) {
    Key key;
    if (!m.explicit_ids()) {
      key.emplace_back(0, local);
      for (Id d : m.columns)
        key.emplace_back(d, x[d]);
      auto it = saved.find(key);
      if (it != saved.end())
        return it->second;
    }
    ++epoch;
    Vote result;
    auto visit = [&](Id p, Id r) {
      Id w = text[p];
      auto &v = score[w];
      if (v.epoch != epoch)
        v = {epoch, docs[r], 0, p, false};
      ++v.count;
      v.confirmed |= v.document != docs[r];
      v.first = std::min(v.first, p);
      auto choose = [&](Selection &winner) {
        if (v.count > winner.count ||
            (v.count == winner.count && v.first < winner.first))
          winner = {w, v.count, v.first};
      };
      choose(result.literal);
      if (v.confirmed)
        choose(result.confirmed);
      result.allows_local |= w == local;
      return false;
    };
    if (m.explicit_ids()) {
      for (Id p : m.targets)
        visit(p, row(p));
    } else {
      scan(x, m.columns, m.best, visit);
      saved.emplace(std::move(key), result);
    }
    return result;
  }

  // x is indexed by positive distance into the visible past, with x[0]
  // unused. Every word in the requested interval is eligible, no lookback cap.
  Answer select(const Row &x, const std::string &rule, Id local = missing) {
    bool literal = rule == "literal";
    Matrix m;
    for (Id d = 1; d < x.size(); ++d) {
      if (d > 3) {
        if (rule == "three")
          break;
        if ((rule == "even" && d % 2) || (rule == "odd" && d % 2 == 0))
          continue;
      }
      if (!add(m, x, d, literal) && (literal || rule == "suffix"))
        break;
    }
    if (m.columns.empty())
      return {mode, {}, false};
    Vote v = tally(x, m, local);
    Id answer = (literal ? v.literal : v.confirmed).word;
    if (answer == missing)
      throw std::logic_error("Expected an eligible answer");
    return {answer, std::move(m.columns), v.allows_local};
  }

  bool carries(const Row &x, const Row &old) {
    Matrix m;
    if (!add(m, x, 1))
      return false;
    for (Id d : old) {
      if (!add(m, x, d + 1))
        return false;
    }
    return true;
  }

  bool observed(const Row &words) const {
    if (words.empty())
      return false;
    if (words.size() == 1)
      return words[0] != missing;
    Row x(words.rbegin(), words.rend()), cols;
    Slice list;
    for (Id d = 1; d < x.size(); ++d) {
      if (x[d] == missing || x[d] == stop)
        return false;
      cols.push_back(d);
      Id len = std::min<Id>(3, d);
      auto s = projection(x, d - len + 1, len);
      if (s.size < list.size)
        list = s;
    }
    return scan(x, cols, list, [&](Id p, Id) { return text[p] == x[0]; });
  }
};

const std::array<std::string, 9> methods{"literal", "suffix",  "three",
                                         "all",     "reverse", "even",
                                         "odd",     "both",    "keep"};

// Share work when different rules generate the very same prefix. A forecast
// can affect later questions, never the evidence in the occurrence tables.
struct Decisions {
  Corpus &book;
  Row x;
  std::map<std::string, Answer> cache;

  Decisions(Corpus &corpus, const Row &prefix) : book(corpus), x{missing} {
    x.insert(x.end(), prefix.rbegin(), prefix.rend());
  }

  const Answer &get(const std::string &method) {
    auto it = cache.find(method);
    if (it != cache.end())
      return it->second;
    Answer a;
    if (method == "both") {
      const auto &e = get("even");
      a = e.word == get("odd").word ? e : get("three");
    } else if (method == "keep") {
      const auto &all = get("all");
      a = all.columns.empty() || all.allows_local ? get("three") : all;
    } else if (method == "reverse") {
      Row reversed = x;
      if (reversed.size() > 4)
        std::reverse(reversed.begin() + 4, reversed.end());
      a = book.select(reversed, "all");
    } else if (method == "all") {
      a = book.select(x, method, get("three").word);
    } else {
      a = book.select(x, method);
    }
    return cache.emplace(method, std::move(a)).first->second;
  }
};

void forecast(Corpus &corpus, Id index, const Row &prompt, Id limit) {
  std::map<Row, Decisions> seen;
  bool familiar = corpus.observed(prompt);
  for (const auto &name : methods) {
    Row answers, prefix = prompt, old;
    std::ostringstream trace;
    for (Id step = 0; step < limit; ++step) {
      auto &query = seen.try_emplace(prefix, corpus, prefix).first->second;
      auto &a = query.get(name);
      bool carry = false;
      if (step && name == "all") {
        carry = corpus.carries(query.x, old);
        Row next{1};
        for (Id d : old)
          next.push_back(d + 1);
        if (carry != (a.columns == next))
          throw std::logic_error("Carry differs from fresh decision");
      }
      trace << ' ' << a.word << ':' << carry;
      for (Id d : a.columns)
        trace << ',' << d;
      old = a.columns;
      answers.push_back(a.word);
      if (a.word == stop)
        break;
      prefix.push_back(a.word);
    }
    std::cout << index << ' ' << name << ' ' << familiar << ' '
              << corpus.observed(answers) << trace.str() << '\n';
  }
}

int main(int argc, char **argv) try {
  std::ios_base::sync_with_stdio(false);
  std::cin.tie(nullptr);
  if (argc != 4)
    return 2;
  Corpus corpus(argv[1], argv[2]);
  Id limit = std::stoul(argv[3]);
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    Id id, w;
    if (!(in >> id))
      return 3;
    Row words;
    while (in >> w) {
      if (!w || (w != missing && w >= corpus.score.size()))
        return 4;
      words.push_back(w);
    }
    if (words.empty())
      return 5;
    forecast(corpus, id, words, limit);
  }
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
