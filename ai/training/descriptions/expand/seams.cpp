// Let each possible boundary after a name compete on evidence from distinct
// neighbors. Only training observations are needed.
#include "../write/table.hpp"
#include <iostream>

namespace {
using namespace descriptions;
constexpr Id short_max = 6;
using Phrase = std::array<Id, short_max>;
struct Split {
  Phrase between;
  Id last, prior, row;
  auto operator<=>(const Split &) const = default;
};
using Rank = std::tuple<Id, Id, int>;

Id anchor(Span d, Span line, bool broad) {
  if (line.size() < d.size() + 2)
    return 0;
  // In the broader search, take the first matching occurrence after
  // at least two visible words. The end of D need not close the prose.
  if (broad) {
    for (Id b = 2; b <= 30 && b + d.size() <= line.size(); ++b)
      if (same(d, line.subspan(b, d.size())))
        return b;
    return 0;
  }
  Id b = line.size() - 1 - d.size();
  return b >= 2 && b <= 18 && same(d, line.subspan(b, d.size())) ? b : 0;
}
std::vector<Split> alternatives(const Text &shorter, const Text &longer,
                                Id ending, const File<uint8_t> &held) {
  std::vector<Split> positions;
  Id max_name = ending ? 24 : 12;
  for (Id i = 0; i < shorter.rows(); ++i) {
    if (shorter.starts[i + 1] == shorter.starts[i] + 1)
      continue;
    auto x = shorter.row(i), y = longer.row(i);
    if (held.size() && held[x.front()])
      continue;
    Id b = anchor(x, y, ending);
    for (Id k = 1; k < b && k <= short_max; ++k) {
      if (b - k > max_name)
        continue;
      Split s{{}, ending ? ending : y.back(), y[b - k - 1], i};
      std::ranges::copy(y.subspan(b - k, k), s.between.begin());
      positions.push_back(s);
    }
  }
  std::ranges::sort(positions);
  return positions;
}
struct Decision {
  Id width = 0, different = 0, total = 0;
  Rank rank() const { return {different, total, -int(width)}; }
};
std::vector<Decision> decide(const std::vector<Split> &choices, Id pages) {
  std::vector<Decision> result(pages);
  size_t begin = 0;
  while (begin < choices.size()) {
    size_t end = begin;
    Id count = 0, previous = 0;
    auto &m = choices[begin];
    while (end < choices.size() && choices[end].between == m.between &&
           choices[end].last == m.last) {
      if (previous != choices[end].prior) {
        ++count;
        previous = choices[end].prior;
      }
      ++end;
    }
    Id k = std::ranges::find(m.between, 0) - m.between.begin();
    Decision d{k, count, Id(end - begin)};
    for (Id a = begin; a < end; ++a) {
      auto &before = result[choices[a].row];
      if (d.rank() > before.rank())
        before = d;
    }
    begin = end;
  }
  return result;
}

Id run(Path base, Path file, Id ending, const File<uint8_t> &held) {
  Text shorter(base / "short"), longer(base / "source");
  require(shorter.rows() == longer.rows(), "Different row counts");
  auto options = alternatives(shorter, longer, ending, held);
  std::map<Id, Id> final;
  auto selected = decide(options, shorter.rows());
  Id rows = 0, retained = 0;
  std::ofstream out(file);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  for (Id i = 0; i < shorter.rows(); ++i) {
    auto d = selected[i];
    if (!d.width)
      continue;
    ++rows;
    if (d.different < 2)
      continue;
    ++retained;
    auto a = shorter.row(i), b = longer.row(i);
    Id width = anchor(a, b, ending) - d.width;
    Id last = ending ? ending : b.back();
    ++final[last];
    out << i << ' ' << d.different << ' ' << d.total << ' ' << width << ' '
        << d.width;
    for (Id v : b.subspan(width, d.width))
      out << ' ' << v;
    out << ' ' << last;
    for (Id v : a)
      out << ' ' << v;
    out << '\n';
  }
  out.close();
  std::cout << rows << " placements, " << options.size()
            << " candidate boundaries, " << retained << " supported\n";
  Id common = 0;
  final[0] = 0;
  for (auto [k, n] : final)
    if (n > final[common])
      common = k;
  require(common, "No repeated closing Mass");
  return common;
}
} // namespace
int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::invalid_argument("Expected training index, closed and expanded "
                                "output paths, masked IDs");
  prose::File<uint8_t> held(argv[4]);
  auto last = run(argv[1], argv[2], 0, held);
  run(argv[1], argv[3], last, held);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
