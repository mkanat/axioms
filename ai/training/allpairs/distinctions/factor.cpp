// Which projections are lossless over every possible query, including
// combinations of clues that no test article happens to supply?
#include "reference.hpp"
#include <tuple>
#include <unordered_set>

using Tuple = std::array<Id, 2 * depth>;
struct Record {
  Pair center;
  Id value, page;
  Tuple x;
  auto group() const { return std::tie(center, value); }
  bool operator<(const Record &b) const {
    return std::tie(center, value, page) < std::tie(b.center, b.value, b.page);
  }
};

struct Results {
  Pair groups = 0, uses = 0, varied = 0, varied_uses = 0;
  Pair joint_sides = 0, joint_pool = 0, sides_pool = 0;
  Pair varied_joint_sides = 0, varied_joint_pool = 0, varied_sides_pool = 0;
  void add(Pair n, Pair l, Pair r, Pair j, bool flat) {
    if (!l || !r || j > l * r || j < std::max(l, r))
      throw std::logic_error("Invalid projection");
    bool together = l * r == j;
    ++groups;
    uses += n;
    joint_sides += together;
    sides_pool += flat;
    joint_pool += together && flat;
    if (l > 1 && r > 1) {
      ++varied;
      varied_uses += n;
      varied_joint_sides += together;
      varied_sides_pool += flat;
      varied_joint_pool += together && flat;
    }
  }
  void print() const {
    for (auto x : {groups, uses, joint_sides, joint_pool, sides_pool, varied,
                   varied_uses, varied_joint_sides, varied_joint_pool,
                   varied_sides_pool})
      std::cout << '\t' << x;
    std::cout << '\n';
  }
};

// One sorted pass gives every prefix cardinality. The joint sequence
// interleaves the left and right columns to compare the same depths.
template <size_t N> Wing counts(std::vector<std::array<Id, N>> &v) {
  constexpr size_t stride = N / depth;
  std::sort(v.begin(), v.end());
  Wing out{};
  out.fill(1);
  for (size_t i = 1; i < v.size(); ++i) {
    size_t k = 0;
    while (k < N && v[i - 1][k] == v[i][k])
      ++k;
    for (size_t d = k / stride; d < depth; ++d)
      ++out[d];
  }
  return out;
}

struct Census {
  std::vector<Record> rows;
  std::array<Pair, 3> placements{};
  std::array<std::array<Results, depth>, 2> results{};
  std::vector<Wing> left, right;
  std::vector<Tuple> both;
  std::array<std::unordered_set<Id>, 2 * depth> values;

  void note(Id page, const Id *x, Id n, Id i, Id j, Id label, Id s) {
    ++placements[s];
    Record r{pair_key(x[i], i == j ? 0 : x[j]), label, page, {}};
    for (Id k = 0; k < depth; ++k) {
      r.x[k * 2] = i > k ? x[i - 1 - k] : 0;
      r.x[k * 2 + 1] = j + 1 + k < n ? x[j + 1 + k] : 0;
    }
    rows.push_back(r);
  }

  void inspect(size_t a, size_t b, Id interior, Id minimum) {
    auto keep = [&](const Record &r) {
      return !interior || (r.x[depth * 2 - 2] && r.x[depth * 2 - 1]);
    };
    Id last = none, pages = 0;
    for (size_t i = a; i < b && pages < minimum; ++i)
      if (keep(rows[i]) && rows[i].page != last) {
        last = rows[i].page;
        ++pages;
      }
    if (pages < minimum)
      return;
    left.clear();
    right.clear();
    both.clear();
    // Fresh buckets prevent one large group making later clears expensive.
    for (auto &col : values)
      std::unordered_set<Id>().swap(col);
    for (size_t i = a; i < b; ++i) {
      if (!keep(rows[i]))
        continue;
      const auto &t = rows[i].x;
      auto &l = left.emplace_back();
      auto &r = right.emplace_back();
      both.push_back(t);
      for (Id k = 0; k < depth; ++k) {
        l[k] = t[k * 2];
        r[k] = t[k * 2 + 1];
        values[k * 2].insert(l[k]);
        values[k * 2 + 1].insert(r[k]);
      }
    }
    Wing l = counts(left), r = counts(right), j = counts(both);
    // If either side lacks a combination, every deeper prefix lacks one.
    // Stop multiplying then. While equal each factor fits the row count.
    bool flat = true;
    Pair lp = 1, rp = 1;
    for (Id k = 0; k < depth; ++k) {
      if (flat) {
        lp *= values[k * 2].size();
        rp *= values[k * 2 + 1].size();
        flat = lp == l[k] && rp == r[k];
      }
      results[interior][k].add(both.size(), l[k], r[k], j[k], flat);
    }
  }

  void report(const std::string &task, Id levels, Id minimum) {
    if (rows.size() >= none)
      throw std::runtime_error("Use wider counts");
    std::sort(rows.begin(), rows.end());
    for (size_t i = 0; i < rows.size();) {
      size_t j = i + 1;
      while (j < rows.size() && rows[i].group() == rows[j].group())
        ++j;
      if (j - i >= minimum)
        for (Id only = 0; only < 2; ++only)
          inspect(i, j, only, minimum);
      i = j;
    }
    for (Id s = 0; s < 2; ++s)
      for (Id k = 0; k < depth; ++k) {
        std::cout << task << '\t' << levels - 1 << '\t' << minimum << '\t' << s
                  << '\t' << k + 1;
        results[s][k].print();
      }
  }
};
int main(int argc, char **argv) try {
  if (argc != 5)
    return 2;
  std::ios::sync_with_stdio(false);
  std::string task = argv[1];
  Id levels = std::stoul(argv[2]) + 1, minimum = std::stoul(argv[3]);
  if (!minimum || (levels != 1 && !(task == "meaning" && levels == 3)))
    throw std::runtime_error(
        "Choose scale 0 or full Meaning, minimum positive");
  Training train(argv[4], levels);
  Census census;
  if (train.pages.n > 1000000)
    census.rows.reserve(task == "mass"       ? 170000000
                        : task == "mobility" ? 70000000
                        : levels == 1        ? 500000
                                             : 42000000);
  if (task == "mass")
    train.mass(census, argv[4]);
  else if (task == "mobility")
    train.mobility(census);
  else if (task == "meaning")
    train.meaning(census, argv[4]);
  else
    return 2;
  train.totals(census);
  census.report(task, levels, minimum);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
