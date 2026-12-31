// For a fixed query x and reference outcome y, every placement contributes
// its set of agreeing positions. All subsets of that set also have a witness.
// This checks all 256 questions without materializing 256 copies of the corpus.
#include "reference.hpp"
#include <bit>
#include <map>
#include <unordered_map>

constexpr Id ncols = 2 * depth, masks = 1 << ncols;
using Columns = std::array<Id, ncols>;
using Found = std::array<unsigned char, masks>;

struct General {
  using Code = Columns;
  static Code encode(const Columns &x) { return x; }
  static Id mask(const Code &a, const Code &b) {
    Id m = 0;
    for (Id i = 0; i < ncols; ++i)
      m |= Id(a[i] == b[i]) << i;
    return m;
  }
};
struct Letters {
  using Code = std::uint64_t;
  static Code encode(const Columns &x) {
    Code r = 0;
    for (Id i = 0; i < ncols; ++i) {
      if (x[i] >= 128)
        throw std::logic_error("Expected ASCII");
      r |= Code(x[i]) << (8 * i);
    }
    return r;
  }
  static Id mask(Code a, Code b) {
    // A differing byte lies in 1..127. Adding 127 makes its top bit 1
    // without carrying into another byte. Gather equalities into bits 0..7.
    Code same = ~((a ^ b) + 0x7f7f7f7f7f7f7f7fULL) & 0x8080808080808080ULL;
    return (same * 0x0002040810204081ULL) >> 56;
  }
};
constexpr Id weight(Id mask) { return std::popcount(mask); }

struct Result {
  Id page, gold;
  Columns frame;
  std::array<Id, ncols + 1> possibilities{}, retains{};
  Id minimum = ncols + 1, ways = 0;

  std::map<Id, Found> matches;
  std::array<std::array<Id, 8>, depth + 1> views{};
  // Split the reference text at will. The answers for any one outcome are
  // the union of what was witnessed in each piece, before intersecting.
  template <class Form>
  void absorb(const std::map<Id, std::vector<typename Form::Code>> &by_value) {
    auto q = Form::encode(frame);
    for (auto &[y, lines] : by_value) {
      auto &found = matches[y];
      if (found.back())
        continue;
      if (std::binary_search(lines.begin(), lines.end(), q))
        found.back() = 1;
      else
        for (auto &x : lines)
          found[Form::mask(x, q)] = 1;
    }
  }
  void evaluate() {
    Found other{};
    for (auto &[y, found] : matches) {
      if (found.back())
        found.fill(1);
      else
        for (Id b = 1; b < masks; b *= 2)
          for (Id i = 0; i < masks; i += b * 2)
            for (Id j = i; j < i + b; ++j)
              found[j] |= found[j + b];
      Id limit = ncols + 1;
      for (Id i = 0; i < masks; ++i) {
        if (!found[i])
          limit = std::min(limit, weight(i));
        if (y != gold)
          other[i] |= found[i];
      }
      for (Id k = 0; k < limit; ++k) {
        ++possibilities[k];
        retains[k] += y == gold;
      }
      bool prev = false;
      for (Id k = 0; k <= depth; ++k) {
        Id side = (1 << k) - 1;
        bool pooled = true;
        for (Id i = 0; i < k; ++i)
          pooled = pooled && found[1 << i] && found[1 << (i + depth)];
        bool sides = found[side] && found[side << depth];
        bool joint = found[side | (side << depth)];
        bool match[] = {pooled, sides, joint};
        auto &row = views[k];
        for (Id v = 0; v < 3; ++v) {
          row[2 * v] += match[v];
          row[2 * v + 1] += match[v] && y == gold;
        }
        row[6] += k && pooled && !prev;
        row[7] += prev && !pooled;
        prev = joint;
      }
    }
    if (retains[ncols] && possibilities[ncols] == 1) {
      for (Id i = 0; i < masks; ++i)
        if (!other[i]) {
          Id t = weight(i);
          if (t < minimum) {
            minimum = t;
            ways = 0;
          }
          ways += t == minimum;
        }
      if (!ways || minimum > ncols || possibilities[minimum] != 1)
        throw std::logic_error("Inconsistent distinguishing subset");
    }
  }
  void print(std::ostream &file, Id scale) const {
    for (Id k = 0; k <= depth; ++k) {
      file << page << ' ' << scale << ' ' << k;
      for (auto x : views[k])
        file << ' ' << x;
      file << '\n';
    }
    std::cout << page;
    for (Id i = 0; i <= ncols; ++i)
      std::cout << ' ' << possibilities[i] << ' ' << retains[i];
    std::cout << ' ' << minimum << ' ' << ways << '\n';
  }
};
template <class Form> struct Inventory {
  using Code = typename Form::Code;
  struct Group {
    std::vector<Id> indices;
    std::map<Id, std::vector<Code>> by_value;
    void solve(std::vector<Result> &out) {
      for (auto &[value, list] : by_value) {
        std::sort(list.begin(), list.end());
        list.erase(std::unique(list.begin(), list.end()), list.end());
      }
      for (Id i : indices)
        out[i].template absorb<Form>(by_value);
      by_value.clear();
    }
  };
  std::unordered_map<Pair, Group> groups;
  std::array<Pair, 3> placements{};
  std::vector<Result> queries;

  size_t pending = 0, capacity;
  explicit Inventory(const std::string &path, size_t bytes)
      : capacity(bytes / sizeof(Code)) {
    std::ifstream f(path);
    Id a, b, row, slot;
    Result r{};
    while (f >> r.page) {
      f >> row >> slot >> a >> b;
      for (auto &x : r.frame)
        f >> x;
      if (!(f >> r.gold) || !r.gold)
        throw std::runtime_error("Bad query");
      groups[pair_key(a, b)].indices.push_back(queries.size());
      queries.push_back(r);
    }
    if (!f.eof() || queries.empty())
      throw std::runtime_error("Missing queries");
  }
  void note(Id, const Id *x, Id n, Id i, Id j, Id y, Id s) {
    ++placements[s];
    auto it = groups.find(pair_key(x[i], i == j ? 0 : x[j]));
    if (it == groups.end())
      return;
    Columns t;
    for (Id k = 0; k < depth; ++k) {
      t[k] = i > k ? x[i - k - 1] : 0;
      t[k + depth] = j + 1 + k < n ? x[j + 1 + k] : 0;
    }
    it->second.by_value[y].push_back(Form::encode(t));
    if (++pending >= capacity)
      flush();
  }
  void flush() {
    std::vector<Group *> blocks;
    for (auto &[key, v] : groups)
      blocks.push_back(&v);
#ifdef _OPENMP
#pragma omp parallel for schedule(dynamic)
#endif
    for (size_t i = 0; i < blocks.size(); ++i)
      blocks[i]->solve(queries);
    pending = 0;
  }
  void report(const std::string &path, Id s) {
    flush();
    std::ofstream file(path);
    for (auto &r : queries) {
      r.evaluate();
      r.print(file, s);
    }
    file.close();
    if (!file)
      throw std::runtime_error("Incomplete output");
  }
};
int main(int argc, char **argv) try {
  if (argc != 6 && argc != 7)
    return 2;
  std::ios::sync_with_stdio(false);
  std::string task = argv[1];
  Id s = std::stoul(argv[2]);
  size_t bytes = argc == 7 ? std::stoull(argv[6]) : 5000000000ULL;
  if (s > 2 || !bytes)
    return 2;
  Training train(argv[4], s + 1);
  if (task == "mass") {
    Inventory<Letters> index(argv[3], bytes);
    train.mass(index, argv[4]);
    train.totals(index);
    index.report(argv[5], s);
  } else {
    Inventory<General> index(argv[3], bytes);
    if (task == "mobility")
      train.mobility(index);
    else if (task == "meaning")
      train.meaning(index, argv[4]);
    else
      return 2;
    train.totals(index);
    index.report(argv[5], s);
  }
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
