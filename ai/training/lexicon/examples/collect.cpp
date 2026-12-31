// M(U,R) with a distinct bit for each admissible R in every observed signed
// position.
#include "../observations/senses/books.hpp"
#include <algorithm>
#include <bit>
#include <limits>

constexpr int radius = 6;
constexpr Id absent = std::numeric_limits<Id>::max();
using Bits = std::uint64_t;

struct Codes {
  std::vector<Id> index;
  Id n = 0;
  Codes(const Path &file, std::size_t size) : index(size, absent) {
    std::ifstream in(file);
    Id i;
    while (in >> i) {
      require(i && i < size && index[i] == absent, "invalid or repeated ID");
      index[i] = n++;
    }
    require(n && in.eof(), "missing or incomplete codes");
  }
};

int main(int argc, char **argv) {
  static_assert(std::endian::native == std::endian::little);
  require(argc == 3 || argc == 4, "expected work folder and PG token stream");
  Count cutoff = argc == 4 ? std::stoull(argv[3]) : 12000;
  require(cutoff > 0, "need earlier books");
  Path work = argv[1];
  const auto size = std::filesystem::file_size(work / "alpha.bin");
  Codes cues(work / "rows.tsv", size), origins(work / "origins.tsv", size);
  const std::size_t width = (origins.n + 63) / 64;
  const std::size_t stride = 2 * radius * width;
  std::vector<Bits> cells(cues.n * stride);
  Count seen = 0, tokens = 0, chosen = 0;
  books(argv[2], work / "books.tsv", size,
        [&](bool keep, bool start, const std::vector<Id> &row) {
          if (!keep)
            return;
          if (start) {
            if (seen == cutoff) {
              dump(work / "early.bin", cells);
              std::fill(cells.begin(), cells.end(), 0);
              std::cout << "early books " << seen << " tokens " << tokens
                        << '\n';
            }
            ++seen;
          }
          tokens += row.size();
          for (int i = 0; i < static_cast<int>(row.size()); ++i) {
            auto u = cues.index[row[i]];
            if (u == absent)
              continue;
            ++chosen;
            auto *base = cells.data() + u * stride;
            int end = std::min(i + radius + 1, static_cast<int>(row.size()));
            for (int j = std::max(0, i - radius); j < end; ++j) {
              if (i == j)
                continue;
              auto r = origins.index[row[j]];
              if (r == absent)
                continue;
              // Increasing signed position, omitting zero. The cue is at i.
              auto d = i - j;
              auto group = static_cast<std::size_t>(d + radius - (d > 0));
              base[group * width + r / 64] |= Bits{1} << (r % 64);
            }
          }
        });
  require(seen > cutoff, "need later books");
  dump(work / "late.bin", cells);
  std::cout << "retained " << seen << " books, " << tokens << " tokens, "
            << chosen << " rows observed\n";
  std::cout << cues.n << " cue words " << origins.n << " origins " << width
            << " 64-bit groups\n";
}
