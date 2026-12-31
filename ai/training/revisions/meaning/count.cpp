// Retain the page for each independent witness and the positions on both
// sides. Count recurring partners as possible new origins.
#include "rows.hpp"
#include <span>
#include <tuple>

namespace {
using namespace edits;

// String positions are UTF-8 code points as in the Python spelling check.
struct Term {
  Text mass;
  std::array<Text, 3> members;
  Id width = 0;
  std::string letters;
  std::vector<Id> offsets;
  explicit Term(Text s) : mass(s) {
    words(s, [&](Text w) {
      members.at(width++) = w;
      letters.append(w);
    });
    for (Id i = 0; i < letters.size(); ++i) {
      if ((static_cast<unsigned char>(letters[i]) & 192u) != 128u)
        offsets.push_back(i);
    }
    offsets.push_back(letters.size());
  }
  bool distinct(const Term &other) const {
    if (offsets.size() < 5 || other.offsets.size() < 5)
      return false;
    Text a = letters, b = other.letters;
    for (Id i = 3; i < offsets.size(); ++i)
      if (b.find(a.substr(offsets[i - 3], offsets[i] - offsets[i - 3])) !=
          Text::npos)
        return false;
    return true;
  }
  Id pair(const Term &other) const {
    for (Id i = 0; i < width; ++i)
      for (Id j = 0; j < other.width; ++j)
        if (members[i] == other.members[j])
          return 0;
    return 1u + several * (width > 1 || other.width > 1) +
           unequal * (width != other.width) + strict * distinct(other);
  }
};

bool separated(const Edit &x, const Edit &y) {
  if (x.page == y.page || x.x == y.x)
    return false;
  for (Id a : x.sides)
    if (std::find(y.sides.begin(), y.sides.end(), a) != y.sides.end())
      return false;
  return true;
}

struct Trace {
  // If each arm has at least two pages, a union of four permits two
  // independent pages per arm. Four retained IDs suffice for that test.
  std::array<Id, 4> ids{};
  std::array<std::array<Id, 4>, 2> first{};
  void add(const Arc &e, const Edit &a) {
    if (e.pages <= ids.size())
      ids[e.pages - 1] = a.page;
    Id n = e.from(a.x);
    if (n <= 4)
      first[e.x != a.x][n - 1] = a.page;
  }
  // Any four IDs in a direction suffice. At most three can be
  // occupied by the remaining directions.
  bool reciprocal(const Trace &other) const {
    for (Id a : first[0])
      if (a)
        for (Id b : first[1])
          if (b && b != a)
            for (Id c : other.first[0])
              if (c && c != a && c != b)
                for (Id d : other.first[1])
                  if (d && d != a && d != b && d != c)
                    return true;
    return false;
  }
  bool separate(const Trace &other) const {
    if (ids.back() || other.ids.back())
      return true;
    Id total = ids[2] ? 3 : 2;
    for (auto p : other.ids)
      if (p && std::find(ids.begin(), ids.end(), p) == ids.end())
        ++total;
    return total >= 4;
  }
};

struct Counts {
  std::vector<Arc> arcs;
  std::vector<Trace> traces;
  std::vector<std::vector<Id>> uses;
  std::vector<Term> terms;

  explicit Counts(const std::vector<std::string> &names) : uses(names.size()) {
    terms.reserve(names.size());
    for (const auto &name : names)
      terms.emplace_back(name);
  }
  void add(std::span<const Edit> rows) {
    const auto [x, y] = rows[0].pair();
    Arc e{};
    Trace t{};
    e.x = x;
    e.y = y;
    e.first = e.second = no;
    e.flags = terms.at(x).pair(terms.at(y));
    check(e.flags != 0 && x && y, "Ineligible term survived");
    e.changes = rows.size();
    std::vector<Sides> frames;
    Id prior = 0;
    Id seen = 0;
    for (const auto &a : rows) {
      if ((a.flags & (spellings | 1u)) != e.flags)
        throw std::runtime_error("Different spelling flags");
      if (a.page != prior) {
        seen = 0;
        ++e.pages;
        prior = a.page;
      }
      Id direction = a.x == x ? 1u : 2u;
      Id tags = direction | (a.flags & (sole | fixed | lower | capitals)) << 2 |
                (Id(!(a.flags & fixed)) << 10);
      Id added = tags & ~seen;
      seen |= tags;
      e.forward += bool(added & 1);
      e.backward += bool(added & 2);
      e.single += bool(added & (sole << 2));
      e.stable += bool(added & (fixed << 2));
      e.shifted += bool(added & (1 << 10));
      e.lowercase += bool(added & (lower << 2));
      e.uppercase += bool(added & (capitals << 2));
      if (added & 1)
        e.first = std::min(e.first, a.line);
      if (added & 2)
        e.second = std::min(e.second, a.line);
      t.add(e, a);
      frames.push_back(a.sides);
    }
    std::ranges::sort(frames);
    e.outer = std::unique(frames.begin(), frames.end()) - frames.begin();
    frames.resize(e.outer);
    for (auto &s : frames)
      s[0] = s[3] = 0;
    std::ranges::sort(frames);
    e.inner = std::unique(frames.begin(), frames.end()) - frames.begin();
    if (e.pages >= 2 && e.forward && e.backward && e.outer > 1) {
      for (const auto &a : rows) {
        if (a.x != x)
          continue;
        if (std::ranges::any_of(
                rows, [&](const Edit &b) { return separated(a, b); })) {
          e.separated = 1;
          break;
        }
      }
    }
    uses[x].push_back(arcs.size());
    uses[y].push_back(arcs.size());
    arcs.push_back(e);
    traces.push_back(t);
  }
  void observe(const Path &folder) {
    auto rows = read<Edit>(folder / "edits");
    File output(folder / "arcs");
    std::ranges::sort(rows, {}, [](const Edit &a) {
      return std::tuple(a.pair(), a.page, a.line);
    });
    for (Id i = 0, j = 0; i < rows.size(); i = j) {
      while (j < rows.size() && rows[i].pair() == rows[j].pair())
        ++j;
      add(std::span(rows).subspan(i, j - i));
      output.put(arcs.back());
    }
    output.close();
  }

  bool direction(Id aa, Id bb, Id start, Id second) const {
    const auto &a = arcs[aa], &b = arcs[bb];
    Id n = a.from(start), m = b.from(second);
    return n && m &&
           (n >= 2 || m >= 2 ||
            traces[aa].first[start != a.x][0] !=
                traces[bb].first[second != b.x][0]);
  }

  void indirect(const Path &folder) const {
    constexpr Id limit = 64;
    struct Route {
      Id y, z, first, second;
    };
    std::vector<std::vector<Id>> strong(uses.size());
    for (Id i = 0; i < arcs.size(); ++i) {
      const auto &a = arcs[i];
      if (a.pages >= 2) {
        strong[a.x].push_back(i);
        strong[a.y].push_back(i);
      }
    }
    std::vector<Route> paths;
    std::vector<bool> direct(uses.size());
    File out(folder / "pathways");
    Wide total = 0;
    for (Id x = 1; x < uses.size(); ++x) {
      if (strong[x].empty())
        continue;
      paths.clear();
      for (Id k : uses[x])
        direct[arcs[k].other(x)] = true;
      for (Id k : strong[x]) {
        const auto &a = arcs[k];
        Id z = a.other(x);
        if (strong[z].size() > limit)
          continue;
        for (Id j : strong[z]) {
          Id y = arcs[j].other(z);
          if (x < y && !direct[y] && traces[k].separate(traces[j]))
            paths.push_back({y, z, k, j});
        }
      }
      for (Id k : uses[x])
        direct[arcs[k].other(x)] = false;
      std::ranges::sort(paths, {}, [](Route a) { return std::pair(a.y, a.z); });
      for (Id i = 0, j = 0; i < paths.size(); i = j) {
        Id y = paths[i].y;
        while (j < paths.size() && paths[j].y == y)
          ++j;
        Id flags = terms[x].pair(terms[y]);
        if (!flags)
          continue;
        Pathway p{};
        p.x = x;
        p.y = y;
        p.flags = flags;
        p.count = j - i;
        for (Id k = i; k < j; ++k) {
          auto [unused, z, s, t] = paths[k];
          const auto &a = arcs[s], &b = arcs[t];
          Id w = std::min(a.pages, b.pages);
          if (w > p.best) {
            p.best = w;
            p.via = z;
          }
          p.chain += direction(s, t, x, z);
          p.reverse += direction(s, t, z, y);
          p.before += direction(s, t, x, y);
          p.after += direction(s, t, z, z);
          p.strict_arms += bool(a.flags & b.flags & strict);
          p.mutual += traces[s].reciprocal(traces[t]);
        }
        out.put(p);
        ++total;
      }
    }
    out.close();
    std::cout << "through a third spelling " << total << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  check(argc == 2, "Supply one folder");
  Path folder = argv[1];
  auto labels = lines(folder / "centers");
  Counts counts(labels);
  counts.observe(folder);
  std::cout << "direct " << counts.arcs.size() << '\n';
  counts.indirect(folder);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
