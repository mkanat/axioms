// Collect evidence at origins defined by an unordered, incomplete short row.
#pragma once
#include "../tables.hpp"

namespace omission {
using orders::Id;
using orders::Key;
using orders::Order;
using orders::require;
using orders::Sequence;
using orders::View;

struct Dictionary {
  // Tokens remain in stable nodes. Zero denotes an unavailable proposal.
  std::unordered_map<std::string, Id> ids;
  std::vector<const std::string *> text{nullptr};
  Id id(View token) {
    auto [it, fresh] = ids.try_emplace(std::string(token), text.size());
    if (fresh)
      text.push_back(&it->first);
    return it->second;
  }
  View name(Id token) const { return token ? View(*text.at(token)) : View{}; }
  void parse(Sequence &tokens, View input) {
    tokens.clear();
    orders::words(input, [&](View word) { tokens.push_back(id(word)); });
  }
};

struct Hash {
  size_t operator()(const Order &bag) const {
    size_t h = 0;
    for (Id term : bag)
      h = h * 1000003 + term;
    return h;
  }
};

inline Order remainder(const Sequence &tokens, Id omit) {
  Order out{};
  Id size = 0;
  for (Id i = 0; i < tokens.size(); ++i) {
    if (i == omit)
      continue;
    Id j = size++;
    while (j && tokens[i] < out[j - 1]) {
      out[j] = out[j - 1];
      --j;
    }
    out[j] = tokens[i];
  }
  return out;
}

struct Uses {
  Id n = 0, in_prose = 0;
  void add(bool shown, Id amount) {
    n += amount;
    if (shown)
      in_prose += amount;
  }
  Id agree(bool shown) const { return shown ? in_prose : n - in_prose; }
};

struct Literal {
  Uses article, occurrence;
  void add(bool shown, Id count) {
    article.add(shown, 1);
    occurrence.add(shown, count);
  }
};

struct Cell {
  Id first = 0, total = 0, weighted = 0;
  bool variable = false;
  void vote(Id x, Id count) {
    if (!first)
      first = x;
    variable |= first != x;
    ++total;
    weighted += count;
  }
  Cell merge(const Cell &other) const {
    return Cell{first ? first : other.first, total + other.total,
                weighted + other.weighted,
                variable || other.variable ||
                    (first && other.first && first != other.first)};
  }
};

struct Origins {
  std::unordered_map<Key, Cell> cells;
  static Key code(Id origin, int shift) {
    return (Key(origin) << 32) | Id(shift);
  }
  void add(Id origin, int shift, Id x, Id count) {
    cells[code(origin, shift)].vote(x, count);
  }
  Cell read(Id origin, int shift) const {
    auto got = cells.find(code(origin, shift));
    return got == cells.end() ? Cell{} : got->second;
  }
};
struct Group {
  Id total = 0;
  std::unordered_map<Id, Literal> fills;
  Origins local;
};

struct Question {
  Sequence known, paragraph;
  Id bag = 0;
};

class Memory {
  std::unordered_map<Order, Id, Hash> bags;
  std::vector<bool> anchors;

  bool needed(Id term) const { return term < anchors.size() && anchors[term]; }
  Group *match(const Sequence &row, Id omit) {
    auto it = bags.find(remainder(row, omit));
    return it == bags.end() ? nullptr : &groups[it->second];
  }

public:
  Dictionary vocabulary;
  std::vector<Group> groups;
  Origins any_bag;
  std::vector<Question> requests;
  size_t observations = 0;

  explicit Memory(const std::string &input) {
    auto src = orders::read(input);
    std::string line;
    while (std::getline(src, line)) {
      auto split = line.find('\t');
      require(split != line.npos, "Request needs a bag and paragraph");
      auto &q = requests.emplace_back();
      vocabulary.parse(q.known, View(line).substr(0, split));
      vocabulary.parse(q.paragraph, View(line).substr(split + 1));
      require(!q.known.empty() && q.known.size() < orders::maximum &&
                  !q.paragraph.empty(),
              "Invalid question length");
      for (Id i = 1; i < q.known.size(); ++i)
        require(vocabulary.name(q.known[i - 1]) <= vocabulary.name(q.known[i]),
                "Unordered input required");
      auto [it, fresh] =
          bags.try_emplace(remainder(q.known, q.known.size()), groups.size());
      q.bag = it->second;
      if (fresh)
        groups.emplace_back();
    }
    require(src.eof(), "Incomplete requests");
    anchors.resize(vocabulary.text.size());
    for (const auto &q : requests)
      for (Id term : q.known)
        anchors[term] = true;
  }

  void learn(const Sequence &row, const Sequence &positions) {
    ++observations;
    if (row.size() < 2)
      return;
    Id missing = 0;
    for (Id term : row)
      missing += !needed(term);
    // Removing a single spelling can only help when at most one occurrence
    // is absent from the entire vocabulary of supplied origins.
    bool eligible = row.size() <= orders::maximum && missing <= 1;
    for (Id i = 0; i < row.size(); ++i) {
      Id x = row[i], p = positions[i];
      if (std::find(row.begin(), row.begin() + i, x) != row.begin() + i)
        continue;
      Group *bag =
          eligible && (!missing || !needed(x)) ? match(row, i) : nullptr;
      if (!p && !bag)
        continue;
      Id copies = std::count(row.begin(), row.end(), x);
      if (bag) {
        ++bag->total;
        bag->fills[x].add(p, copies);
        if (p)
          bag->local.add(0, p, x, copies);
      }
      if (!p)
        continue;
      for (Id j = 0; j < row.size(); ++j) {
        Id a = row[j];
        if (!positions[j] || a == x)
          continue;
        if (std::find(row.begin(), row.begin() + j, a) != row.begin() + j)
          continue;
        int delta = int(p) - int(positions[j]);
        // Origin zero in the unrestricted table pools *all* origins,
        // including spellings absent from the current requests.
        any_bag.add(0, delta, x, copies);
        if (!needed(a))
          continue;
        any_bag.add(a, delta, x, copies);
        if (bag)
          bag->local.add(a, delta, x, copies);
      }
    }
  }

  void read(const std::string &path) {
    auto src = orders::read(path);
    Sequence row, positions;
    std::string line;
    while (std::getline(src, line)) {
      auto split = line.find('\t');
      require(split != line.npos, "Incomplete training projection");
      vocabulary.parse(row, View(line).substr(0, split));
      positions.clear();
      auto line_pos = View(line).substr(split + 1);
      auto next = [&]() {
        Id value = 0;
        auto result = std::from_chars(line_pos.begin(), line_pos.end(), value);
        require(result.ec == std::errc{} && value < orders::extent,
                "Malformed position");
        line_pos.remove_prefix(result.ptr - line_pos.begin());
        if (!line_pos.empty()) {
          require(line_pos.front() == ' ', "Trailing position data");
          line_pos.remove_prefix(1);
        }
        return value;
      };
      for (size_t i = 0; i < row.size(); ++i) {
        Id first = next(), last = next();
        require(first <= last && !first == !last, "Inconsistent positions");
        positions.push_back(first);
      }
      require(line_pos.empty() && !row.empty(),
              "Unexpected training positions");
      learn(row, positions);
    }
    require(src.eof(), "Incomplete training table");
  }
};
} // namespace omission
