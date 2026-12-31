// Compare a projection at each offset, two complete sides, and one shared
// origin. Keep just the projections needed by the test centers. The test
// outcome is read only by report(), after all matching reference occurrences
// are known.
#include "reference.hpp"
#include <unordered_map>

struct Outcomes {
  Id binary[2] = {3, 3};
  std::unordered_map<Id, Id> other;
  void add(Id y, Id s) {
    if (y == 1 || y == 2) {
      binary[y - 1] = std::min(binary[y - 1], s);
      return;
    }
    if (!y)
      throw std::runtime_error("Missing answer");
    auto found = other.emplace(y, s).first;
    found->second = std::min(s, found->second);
  }
  bool has(Id y, Id s) const {
    if (y == 1 || y == 2)
      return binary[y - 1] <= s;
    auto it = other.find(y);
    return it != other.end() && it->second <= s;
  }
};

struct Node {
  Outcomes values;
  std::unordered_map<Pair, Id> children;
};

struct Path {
  Id base;
  std::array<Wing, 2> individual;
  std::array<Wing, 3> prefix;
};

struct Query {
  Id page, row, slot, result;
  Path path;
};

struct Counts {
  Id possible = 0, kept = 0;
  void add(bool hit) {
    ++possible;
    kept += hit;
  }
};

struct Index {
  std::vector<Node> nodes;
  std::vector<Query> questions;
  Id scales;
  explicit Index(const std::string &input, Id levels) : scales(levels) {
    nodes.emplace_back();
    std::ifstream f(input);
    Query q;
    Id a, b;
    Wing left, right;
    while (f >> q.page) {
      f >> q.row >> q.slot >> a >> b;
      for (auto &x : left)
        f >> x;
      for (auto &x : right)
        f >> x;
      if (!(f >> q.result) || !q.result)
        throw std::runtime_error("Incomplete query");
      auto &path = q.path;
      path.base = require(0, pair_key(a, b));
      auto l = path.base, r = l, j = l;
      for (Id i = 0; i < depth; ++i) {
        path.individual[0][i] = require(path.base, pair_key(none - i, left[i]));
        path.individual[1][i] =
            require(path.base, pair_key(none - depth - i, right[i]));
        path.prefix[0][i] = l = require(l, pair_key(none, left[i]));
        path.prefix[1][i] = r = require(r, pair_key(none - depth, right[i]));
        path.prefix[2][i] = j = require(j, pair_key(left[i], right[i]));
      }
      questions.push_back(q);
    }
    if (questions.empty() || !f.eof())
      throw std::runtime_error("No valid queries");
  }
  Id require(Id at, Pair key) {
    auto result = nodes[at].children.emplace(key, nodes.size());
    Id child = result.first->second;
    if (result.second)
      nodes.emplace_back();
    return child;
  }
  Id lookup(Id at, Pair key) const {
    const auto &g = nodes[at].children;
    auto it = g.find(key);
    return it == g.end() ? 0 : it->second;
  }
  Id record(Id at, Pair key, Id label, Id s) {
    Id child = lookup(at, key);
    if (child)
      nodes[child].values.add(label, s);
    return child;
  }
  std::array<Pair, 3> placements{};
  void note(Id, const Id *x, Id n, Id i, Id j, Id label, Id s) {
    ++placements[s];
    Id start = lookup(0, pair_key(x[i], i == j ? 0 : x[j]));
    if (!start)
      return;
    nodes[start].values.add(label, s);
    Id l = start, r = start, c = start;
    for (Id k = 0; k < depth; ++k) {
      Id a = i > k ? x[i - k - 1] : 0, b = j + 1 + k < n ? x[j + 1 + k] : 0;
      if (k) {
        record(start, pair_key(none - k, a), label, s);
        record(start, pair_key(none - depth - k, b), label, s);
      }
      if (l)
        l = record(l, pair_key(none, a), label, s);
      if (r)
        r = record(r, pair_key(none - depth, b), label, s);
      if (c)
        c = record(c, pair_key(a, b), label, s);
    }
  }

  void evaluate(const Query &q, Id s) const {
    const Path &p = q.path;
    std::array<std::array<Counts, 3>, depth + 1> answers{};
    std::array<Id, depth + 1> pooled_only{}, joint_only{};
    auto add = [&](Id y) {
      const bool right = y == q.result;
      for (auto &c : answers[0])
        c.add(right);
      bool pool = true, sides = true, joint = true;
      auto has = [&](Id id) { return nodes[id].values.has(y, s); };
      for (Id k = 0; k < depth; ++k) {
        pool = pool && has(p.individual[0][k]) && has(p.individual[1][k]);
        bool a = has(p.prefix[0][k]) && has(p.prefix[1][k]);
        bool b = has(p.prefix[2][k]);
        if ((b && !a) || (a && !pool) || (b && !joint) || (a && !sides) ||
            (k == 0 && pool != a))
          throw std::logic_error("Set inclusion failed");
        pooled_only[k + 1] += pool && !joint;
        joint_only[k + 1] += joint && !pool;
        sides = a;
        joint = b;
        if (pool)
          answers[k + 1][0].add(right);
        if (sides)
          answers[k + 1][1].add(right);
        if (joint)
          answers[k + 1][2].add(right);
      }
    };
    const auto &base = nodes[p.base].values;
    for (Id v = 1; v <= 2; ++v)
      if (base.has(v, s))
        add(v);
    for (auto [v, first] : base.other)
      if (first <= s)
        add(v);
    for (Id k = 0; k <= depth; ++k) {
      std::cout << q.page << ' ' << s << ' ' << k;
      for (const auto &r : answers[k])
        std::cout << ' ' << r.possible << ' ' << r.kept;
      std::cout << ' ' << pooled_only[k] << ' ' << joint_only[k] << '\n';
    }
  }
  void report() const {
    for (const auto &q : questions)
      for (Id s = 0; s < scales; ++s)
        evaluate(q, s);
  }
};

int main(int argc, char **argv) try {
  if (argc != 4)
    return 2;
  std::ios::sync_with_stdio(false);
  std::string task = argv[1];
  Id levels = task == "meaning" ? 3 : 2;
  Index book(argv[2], levels);
  Training train(argv[3], levels);
  if (task == "mass")
    train.mass(book, argv[3]);
  else if (task == "mobility")
    train.mobility(book);
  else if (task == "meaning")
    train.meaning(book, argv[3]);
  else
    return 2;
  train.totals(book);
  book.report();
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
