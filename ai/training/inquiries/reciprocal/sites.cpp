// Count following positions in two arrangements of the same teaching examples.
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <span>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {
using Id = std::int32_t;
using Address = std::uint32_t;
using Visible = std::span<const Id>;

constexpr Id start = 1;
constexpr Id first = 50;
struct Column {
  Id mass, use, spelling;
};
static_assert(sizeof(Column) == 3 * sizeof(Id));

void require(bool ok, const char *why) {
  if (!ok)
    throw std::runtime_error(why);
}

std::vector<Column> read(const std::filesystem::path &file) {
  auto size = std::filesystem::file_size(file);
  require(size && size % sizeof(Column) == 0 &&
              size / sizeof(Column) < std::numeric_limits<Address>::max(),
          "Bad column size");
  std::vector<Column> text(size / sizeof(Column));
  std::ifstream source(file, std::ios::binary);
  require(bool(source.read(reinterpret_cast<char *>(text.data()), size)),
          "Short read");
  bool boundary = true;
  for (auto [m, u, s] : text) {
    require(m == 0 || m == start || m >= first, "Invalid Mass");
    require((m == start) == boundary, "Unpaired Start or End");
    require(m == u || (m >= first && u >= 2 && u < first),
            "Invalid displacement");
    require(m >= first ? s > 0 : s == 0, "Invalid spelling");
    boundary = m == 0;
  }
  require(boundary, "Missing End");
  return text;
}

struct Count {
  Address count = 0, position = 0;
  void add(Address p) {
    if (!count || p < position)
      position = p;
    ++count;
  }
  bool ahead(const Count &other) const {
    return count > other.count ||
           (count == other.count && position < other.position);
  }
};

struct Vote {
  Address width = 0, n = 0;
  Id word = 0, spelling = 0;
  Address mass = 0, origin = 0;
  Id mark = 0;
  Address sites = 0, example = 0;
  void output() const {
    std::cout << ' ' << width << ' ' << n << ' ' << word << ' ' << spelling
              << ' ' << mass << ' ' << origin << ' ' << mark << ' ' << sites
              << ' ' << example;
  }
};

template <Id Column::*key> class Arrangement {
  const std::vector<Column> &text;
  std::vector<Address> sites;
  std::vector<Count> counts;
  std::map<std::pair<Address, Address>, Vote> cache;

  // Address p is the opening just before position p. Look left until
  // the first disagreement or until both records reach Start.
  bool earlier(Address a, Address b) const {
    Address p = a, q = b;
    for (;;) {
      auto x = text[--p].*key, y = text[--q].*key;
      if (x != y)
        return x < y;
      if (x == start)
        return a < b;
    }
  }

  // The width sent to compare never exceeds the length of the opening.
  // A proper suffix search can end before either row reaches Start.
  int compare(Address p, Visible opening, Address width) const {
    for (Address i = 1; i <= width; ++i) {
      auto x = text[--p].*key, y = opening[opening.size() - i];
      if (x != y)
        return x < y ? -1 : 1;
    }
    return 0;
  }
  Address overlap(Address p, Visible opening) const {
    Address i = 0;
    while (i < opening.size() &&
           text[p - 1 - i].*key == opening[opening.size() - 1 - i])
      ++i;
    return i;
  }
  Vote count(Address lo, Address hi, Address width) {
    Vote v;
    v.width = width;
    v.n = hi - lo;
    Count word{}, mark{};
    for (Address i = lo; i < hi; ++i) {
      auto p = sites[i];
      auto [x, u, s] = text[p];
      counts[x].add(p);
      if (counts[x].ahead(word)) {
        word = counts[x];
        v.word = x;
      }
      if (x != u) {
        counts[u].add(p);
        if (counts[u].ahead(mark)) {
          mark = counts[u];
          v.mark = u;
        }
      }
    }
    for (Address i = lo; i < hi; ++i) {
      auto r = text[sites[i]];
      counts[r.mass] = counts[r.use] = {};
    }
    v.spelling = text[word.position].spelling;
    v.mass = word.count;
    v.origin = word.position;
    v.sites = mark.count;
    v.example = mark.position;
    return v;
  }

public:
  explicit Arrangement(const std::vector<Column> &data) : text(data) {
    Id last = first;
    sites.reserve(data.size());
    for (Address p = 0; p < text.size(); ++p) {
      if (text[p].mass != start)
        sites.push_back(p);
      last = std::max(last, text[p].mass);
    }
    counts.resize(last + 1);
    std::sort(sites.begin(), sites.end(),
              [this](Address a, Address b) { return earlier(a, b); });
  }
  Vote ask(Visible opening) {
    auto p = std::lower_bound(
        sites.begin(), sites.end(), opening,
        [this](Address a, Visible q) { return compare(a, q, q.size()) < 0; });
    Address width = 0;
    if (p != sites.end())
      width = overlap(*p, opening);
    if (p != sites.begin())
      width = std::max(width, overlap(p[-1], opening));
    if (!width)
      return {};
    auto a = std::partition_point(sites.begin(), p, [&](Address i) {
      return compare(i, opening, width) < 0;
    });
    auto b = std::partition_point(p, sites.end(), [&](Address i) {
      return compare(i, opening, width) <= 0;
    });
    require(a < b, "No witness");
    Address lo = a - sites.begin(), hi = b - sites.begin();
    if (hi - lo < 12)
      return count(lo, hi, width);
    // One interval can be obtained with different widths of agreement.
    // Cache its counts only and replace width on every use.
    auto [entry, fresh] = cache.try_emplace({lo, hi});
    if (fresh)
      entry->second = count(lo, hi, width);
    entry->second.width = width;
    return entry->second;
  }
};

void serve(const char *file) {
  auto text = read(file);
  Arrangement<&Column::mass> literal(text);
  Arrangement<&Column::use> aligned(text);
  int all;
  Address n;
  while (std::cin >> all >> n) {
    require((all == 1 || all == 0) && n <= 1000000, "Bad query");
    std::vector<Id> mass(n + 1, start), place(n + 1, start);
    for (Address i = 1; i <= n; ++i) {
      require(bool(std::cin >> mass[i] >> place[i]), "Short query");
      require(mass[i] == -1 || mass[i] >= first, "Bad query Mass");
      require(place[i] == mass[i] || (place[i] >= 2 && place[i] < first),
              "Bad query marker");
    }
    for (Address i = all ? 0 : n; i <= n; ++i) {
      literal.ask(Visible(mass).first(i + 1)).output();
      aligned.ask(Visible(place).first(i + 1)).output();
    }
    std::cout << '\n' << std::flush;
  }
  require(std::cin.eof(), "Bad request");
}
} // namespace

int main(int argc, char **argv) {
  try {
    require(argc == 2, "Usage: sites ROWS");
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    serve(argv[1]);
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
