// A query-restricted recursive matrix. Input IDs are positive for possible
// origin Masses, negative for other symbols and zero for unseen clues.
// The wide-row reference in reference.py has no machine-word limit.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

using Mask = std::uint64_t;
constexpr int width = std::numeric_limits<Mask>::digits;
constexpr int infinity = std::numeric_limits<int>::max();
using Docs = std::bitset<512>;

struct Seat {
  int word;
  int doc;
  int start;
  int end;
};

struct Choice {
  int word = 0;
  int docs = 0;
  int first = infinity;
  Mask path = 0;

  auto key() const { return std::tuple(-docs, std::popcount(path), first); }
};

// All seats that matched exactly the same subset of this prompt always
// travel together. We only need document IDs for a unanimous group.
struct Group {
  Mask mask;
  Docs docs{};
  int pure = 0;
  int first = infinity;

  void add(int id, const Seat &seat) {
    if (first == infinity)
      pure = seat.word;
    if (pure != seat.word)
      pure = 0;
    first = std::min(first, id);
    if (pure)
      docs.set(seat.doc);
  }
};

struct State {
  Mask common;
  Mask path;
  std::vector<int> groups;
};

struct Findings {
  Choice one, two, full, loose;
  std::unordered_map<int, int> decisive;
  int states = 0;
  int widest = 0;
  int pure_states = 0;

  void visit(const std::vector<Group> &groups, const State &state) {
    int size = std::popcount(state.path);
    ++states;
    widest = std::max(widest, size);
    int word = groups[state.groups.front()].pure;
    if (!word)
      return;
    int first = infinity;
    Docs docs;
    for (int id : state.groups) {
      const auto &g = groups[id];
      if (g.pure != word)
        return;
      first = std::min(first, g.first);
      docs |= g.docs;
    }
    Choice c{word, static_cast<int>(docs.count()), first, state.path};
    if (c.key() < loose.key())
      loose = c;
    if (c.docs < 2)
      return;
    ++pure_states;
    // These visits are in nondecreasing order of minimum path size.
    decisive.emplace(word, size);
    if (size <= 2 && c.key() < one.key())
      one = c;
    if (size <= 4 && c.key() < two.key())
      two = c;
    if (c.key() < full.key())
      full = c;
  }
};

// Each node has a diagonal move (one label) for every possible clue.
// Two diagonal moves give exactly one cell of the full square matrix.
// Breadth first gives a shortest list of individual labels, even when
// different lists collapse to a single set of witnessing occurrences.
Findings examine(const std::vector<Group> &groups, bool misses) {
  State root{misses ? 0 : ~Mask{0}, 0, {}};
  for (int g = 0; g < static_cast<int>(groups.size()); ++g) {
    root.groups.push_back(g);
    root.common &= groups[g].mask;
  }
  std::unordered_set<Mask> seen{root.common};
  std::deque<State> todo;
  Findings result;
  if (root.common) {
    // A nonempty clue can select the whole universe.
    root.path = root.common & -root.common;
    result.visit(groups, root);
    root.path = 0;
  }
  todo.push_back(std::move(root));
  while (!todo.empty()) {
    State current = std::move(todo.front());
    todo.pop_front();
    std::array<State, width> moves{};
    Mask available = 0;
    for (int id : current.groups) {
      Mask mask = groups[id].mask;
      for (Mask rest = mask & ~current.common; rest; rest &= rest - 1) {
        State &m = moves[std::countr_zero(rest)];
        m.common = m.groups.empty() ? mask : m.common & mask;
        m.groups.push_back(id);
      }
      available |= mask & ~current.common;
    }
    for (; available; available &= available - 1) {
      State &child = moves[std::countr_zero(available)];
      if (seen.insert(child.common).second) {
        child.path = current.path | (available & -available);
        result.visit(groups, child);
        todo.push_back(std::move(child));
      }
    }
  }
  return result;
}

struct Vote {
  int count = 0;
  int first = infinity;
};

// Tie order must use the earliest eligible anchor in the original
// corpus, regardless of the order in which the matching clues were read.
int vote(const std::vector<int> &ids, const std::vector<Seat> &seats,
         std::vector<Vote> &scratch) {
  int winner = 0;
  for (int i : ids) {
    int w = seats[i].word;
    auto &v = scratch[w];
    ++v.count;
    v.first = std::min(i, v.first);
    if (v.count > scratch[winner].count ||
        (v.count == scratch[winner].count && v.first < scratch[winner].first))
      winner = w;
  }
  for (int i : ids)
    scratch[seats[i].word] = {};
  return winner;
}

int run(Mask side, Mask matched) {
  Mask gap = side & ~matched;
  return std::popcount(gap ? ((gap & -gap) - 1) & side : side);
}

struct Prompt {
  std::vector<std::pair<int, int>> clues;
  Mask left = 0;
  Mask right = 0;

  explicit Prompt(std::istringstream &line) {
    int d, w;
    while (line >> d >> w) {
      if (clues.size() == width || d == 0)
        throw std::runtime_error("Unsupported or invalid prompt");
      (d < 0 ? left : right) |= Mask{1} << clues.size();
      clues.emplace_back(d, w);
    }
  }
};

struct Corpus {
  std::vector<Seat> seats;
  std::unordered_map<int, std::vector<int>> index;
  int total = 0;
  int global;
  std::vector<Vote> votes;
  std::vector<Mask> matches;
  std::vector<Mask> pooled;
  std::vector<int> touched;
  std::vector<int> words;

  explicit Corpus(std::istream &file) {
    std::string row;
    int maximum = 0;
    while (std::getline(file, row)) {
      int start = static_cast<int>(seats.size());
      std::istringstream tokens(row);
      int doc, w;
      if (!(tokens >> doc) || doc < 0 || doc >= static_cast<int>(Docs{}.size()))
        throw std::runtime_error("Invalid document ID for measured panel");
      while (tokens >> w) {
        int id = static_cast<int>(seats.size());
        index[w].push_back(id);
        seats.push_back({w, doc, start, 0});
        if (w > 0)
          touched.push_back(id);
        maximum = std::max(maximum, w);
      }
      for (int i = start; i < static_cast<int>(seats.size()); ++i)
        seats[i].end = static_cast<int>(seats.size());
    }
    if (touched.empty())
      throw std::runtime_error("No eligible occurrences");
    votes.resize(maximum + 1);
    pooled.resize(maximum + 1);
    matches.resize(seats.size());
    total = static_cast<int>(touched.size());
    global = vote(touched, seats, votes);
    touched.clear();
  }

  void align(const Prompt &q) {
    Mask bit = 1;
    for (auto [d, w] : q.clues) {
      auto it = index.find(w);
      if (it != index.end()) {
        for (int i : it->second) {
          int origin = i - d;
          if (origin >= seats[i].start && origin < seats[i].end &&
              seats[origin].word > 0) {
            if (!matches[origin])
              touched.push_back(origin);
            matches[origin] |= bit;
          }
        }
      }
      bit <<= 1;
    }
  }

  void study(const Prompt &q) {
    align(q);
    std::unordered_map<Mask, int> ids;
    std::vector<Group> groups;
    std::vector<int> near, many;
    int max_near = 0;
    int max_many = 0;
    for (int i : touched) {
      Mask mask = matches[i];
      auto [entry, fresh] = ids.emplace(mask, static_cast<int>(groups.size()));
      if (fresh)
        groups.push_back(Group{mask});
      groups[entry->second].add(i, seats[i]);
      int word = seats[i].word;
      if (!pooled[word])
        words.push_back(word);
      pooled[word] |= mask;
      int n = run(q.left, mask) + run(q.right, mask);
      int m = std::popcount(mask);
      if (n > max_near) {
        max_near = n;
        near.clear();
      }
      if (n && n == max_near)
        near.push_back(i);
      if (m > max_many) {
        max_many = m;
        many.clear();
      }
      if (m == max_many)
        many.push_back(i);
      matches[i] = 0;
    }
    Findings f = examine(groups, static_cast<int>(touched.size()) < total);
    int admitted = 0;
    for (int w : words) {
      if (f.full.word && (pooled[w] & f.full.path) == f.full.path)
        ++admitted;
      pooled[w] = 0;
    }
    int local = max_near ? vote(near, seats, votes) : global;
    int all = max_many ? vote(many, seats, votes) : global;
    std::cout << ' ' << q.clues.size() << ' ' << touched.size() << ' '
              << groups.size() << ' ' << f.states << ' ' << f.widest << ' '
              << f.pure_states << ' ' << local << ' ' << all << ' '
              << f.one.word << ' ' << f.two.word << ' ' << f.full.word << ' '
              << f.loose.word << ' ' << f.full.docs << ' ' << f.full.path << ' '
              << admitted;
    std::vector<std::pair<int, int>> answers(f.decisive.begin(),
                                             f.decisive.end());
    std::sort(answers.begin(), answers.end());
    for (auto [word, size] : answers)
      std::cout << ' ' << word << '/' << size;
    std::cout << '\n';
    touched.clear();
    words.clear();
  }
};

int main(int argc, char **argv) {
  std::ios_base::sync_with_stdio(false);
  std::cin.tie(nullptr);
  if (argc != 2)
    return 2;
  std::ifstream file(argv[1]);
  Corpus corpus(file);
  int id;
  std::string row;
  while (std::getline(std::cin, row)) {
    std::istringstream in(row);
    if (!(in >> id))
      return 3;
    std::cout << id;
    corpus.study(Prompt(in));
  }
}
