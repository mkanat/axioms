// Count balanced matrix refinements on windows of selected occurrences.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <utility>
#include <vector>

using Count = std::uint64_t;
using Small = std::uint16_t;

struct Paragraph {
  Small article;
  std::vector<Small> anchors;
};

template <int Width> struct Window {
  Count names = 0;
  std::array<Small, Width - 1> details;
  Small article;

  Window(const Paragraph &p, size_t start) : article(p.article) {
    std::array<int, 2 * Width> sums{};
    for (int i = 0; i < Width; ++i) {
      auto code = p.anchors[start + i];
      names = (names << 4) | (code % 16);
      sums[Width + i] = code / 16;
    }
    // Store the tree breadth first. An internal node's children have
    // equal size, so their sum difference scales the midpoint difference.
    for (int i = Width - 1; i > 0; --i) {
      sums[i] = sums[2 * i] + sums[2 * i + 1];
      details[i - 1] = sums[2 * i + 1] - sums[2 * i];
    }
  }

  bool operator<(const Window &w) const {
    return names != w.names ? names < w.names : details < w.details;
  }

  bool matches(const Window &w, int parts) const {
    return names == w.names &&
           std::equal(details.begin(), details.begin() + (parts - 1),
                      w.details.begin());
  }
};

struct Stats {
  Count groups = 0, windows = 0, pairs = 0;
  Count immediate = 0, delayed = 0, delayedPairs = 0;
};

template <int Width> void count(const std::vector<Paragraph> &paragraphs) {
  size_t n = 0;
  for (auto &p : paragraphs)
    if (p.anchors.size() >= Width)
      n += p.anchors.size() - Width + 1;
  std::vector<Window<Width>> data;
  data.reserve(n);
  for (auto &p : paragraphs)
    for (size_t i = 0; i + Width <= p.anchors.size(); ++i)
      data.emplace_back(p, i);
  std::sort(data.begin(), data.end());

  std::vector<Count> occurrences(65536);
  constexpr std::array<int, 3> support{2, 5, 20};
  for (int parts = 1; parts <= Width; parts *= 2) {
    std::array<Stats, support.size()> totals{};
    for (size_t first = 0, end; first < n; first = end) {
      end = first + 1;
      while (end < n && data[first].matches(data[end], parts))
        ++end;
      if (end == first + 1)
        continue;
      Count pairs = 0;
      int documents = 0;
      for (size_t i = first; i < end; ++i) {
        Count &seen = occurrences[data[i].article];
        pairs += i - first - seen;
        documents += seen++ == 0;
      }
      for (size_t i = first; i < end; ++i)
        occurrences[data[i].article] = 0;

      // Equal prefixes are contiguous. Endpoints decide whether there
      // is a split anywhere in the group.
      bool split =
          parts < Width && !data[first].matches(data[end - 1], 2 * parts);
      bool later = !split && data[first].details != data[end - 1].details;
      for (size_t i = 0; i < support.size(); ++i) {
        if (documents < support[i])
          continue;
        auto &s = totals[i];
        ++s.groups;
        s.windows += end - first;
        s.pairs += pairs;
        s.immediate += split;
        s.delayed += later;
        if (later)
          s.delayedPairs += pairs;
      }
    }
    for (size_t i = 0; i < support.size(); ++i) {
      const auto &s = totals[i];
      std::cout << Width << ' ' << n << ' ' << parts << ' ' << support[i] << ' '
                << s.groups << ' ' << s.windows << ' ' << s.pairs << ' '
                << s.immediate << ' ' << s.delayed << ' ' << s.delayedPairs
                << '\n';
    }
  }
  std::cout.flush();
}

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::vector<Paragraph> paragraphs;
  unsigned id, n;
  while (std::cin >> id) {
    if (id > UINT16_MAX || !(std::cin >> n) || n > 4096)
      throw std::runtime_error("Invalid paragraph header");
    Paragraph p{static_cast<Small>(id), {}};
    for (unsigned i = 0; i < n; ++i) {
      unsigned value;
      if (!(std::cin >> value) || value > UINT16_MAX ||
          (i && value / 16 <= p.anchors.back() / 16))
        throw std::runtime_error("Expected increasing positions below 4096");
      p.anchors.push_back(static_cast<Small>(value));
    }
    paragraphs.push_back(std::move(p));
  }
  if (!std::cin.eof())
    throw std::runtime_error("Invalid input");
  std::cout << "width total parts support groups windows pairs immediate "
               "delayed delayed_pairs\n";
  count<4>(paragraphs);
  count<8>(paragraphs);
  count<16>(paragraphs);
}
