// Check the paper's identity M(U,R) = -M(R,U) wherever both lookups are stored.
// Separately count whether the *same ordered* pair occurs in both directions.
#include "../observations/senses/books.hpp"
#include <bit>
#include <limits>
#include <unordered_map>

using Bits = std::uint64_t;
constexpr Id absent = std::numeric_limits<Id>::max();

struct Axis {
  std::vector<Id> ids;
  std::unordered_map<Id, Id> index;
  explicit Axis(const Path &path) {
    std::ifstream input(path);
    Id id;
    while (input >> id) {
      require(id && index.emplace(id, ids.size()).second, "invalid vocabulary");
      ids.push_back(id);
    }
    require(input.eof() && !ids.empty(), "incomplete index");
  }
  std::vector<Id> map_to(const Axis &other) const {
    std::vector<Id> result;
    for (auto id : ids)
      result.push_back(other.index.count(id) ? other.index.at(id) : absent);
    return result;
  }
};

struct Group {
  Count plus = 0, minus = 0, both = 0, checked = 0;
};

int main(int argc, char **argv) {
  require(argc == 2, "expected observation directory");
  const Path root = argv[1];
  const Axis rows(root / "rows.tsv"), origins(root / "origins.tsv");
  const auto as_origin = rows.map_to(origins), as_row = origins.map_to(rows);
  const auto width = (as_row.size() + 63) / 64;
  const auto cells = load<Bits>(root / "matrix.bin");
  require(cells.size() == as_origin.size() * 12 * width,
          "incorrect matrix length");
  std::array<Group, 6> totals{};
  auto field = [&](Id u, int column, std::size_t block) {
    return cells[(12 * std::size_t(u) + column) * width + block];
  };
  for (Id u = 0; u < as_origin.size(); ++u) {
    Id target = as_origin[u];
    for (int k = 1; k <= 6; ++k) {
      auto &result = totals[k - 1];
      int neg = 6 - k, pos = 5 + k;
      for (std::size_t b = 0; b < width; ++b) {
        const auto plus = field(u, pos, b), minus = field(u, neg, b);
        result.plus += std::popcount(plus);
        result.minus += std::popcount(minus);
        result.both += std::popcount(plus & minus);
        auto check = [&](Bits bits, int reverse) {
          while (bits) {
            auto r = b * 64 + std::countr_zero(bits);
            bits &= bits - 1;
            require(r < as_row.size(), "nonzero padding");
            auto source = as_row[r];
            if (target == absent || source == absent)
              continue;
            require((field(source, reverse, target / 64) >> (target % 64)) & 1,
                    "opposite position missing");
            ++result.checked;
          }
        };
        check(plus, neg);
        check(minus, pos);
      }
    }
  }
  std::cout
      << "distance\tpositive\tnegative\tboth\tdirected_positions_verified\n";
  for (int k = 1; k <= 6; ++k) {
    const auto &r = totals[k - 1];
    std::cout << k << '\t' << r.plus << '\t' << r.minus << '\t' << r.both
              << '\t' << r.checked << '\n';
  }
}
