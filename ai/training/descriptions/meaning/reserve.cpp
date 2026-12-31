// Check proposals on an article group that supplied no discovery witnesses.
// A position is new only with respect to prior alignments of this exact pair.
#include "elect.hpp"
namespace {
using namespace roles;
struct Usages {
  Id aligned = 0, other = 0, offered_x = 0, offered_y = 0, fresh_anchor = 0,
     fresh_shape = 0, fresh_both = 0, match = 0, reflected_x = 0,
     reflected_y = 0, reversed = 0;
  std::array<Id, shapes> distribution{};
};
using Hits = std::span<const Hit>;
Hits extract(Hits &next, const Link &pair) {
  while (!next.empty() && next.front().pair < pair)
    next = next.subspan(1);
  size_t n = 0;
  while (n < next.size() && next[n].pair == pair)
    ++n;
  Hits result = next.first(n);
  next = next.subspan(n);
  return result;
}
Usages contrast(Hits trained, Hits fresh, const Summary &known, Exposure freq) {
  Usages result;
  result.offered_x = freq.x;
  result.offered_y = freq.y;
  if (!fresh.empty()) {
    std::array<bool, shapes> seen{};
    std::set<Id> origins;
    for (auto &h : trained) {
      seen[h.shape] = true;
      origins.insert(h.anchor);
    }
    Id chosen = known.record.shape;
    int x = prose(chosen), y = short_row(chosen);
    while (!fresh.empty()) {
      Id page = fresh.front().page;
      std::array<bool, shapes> present{};
      bool o = false, s = false, b = false, m = false, dx = false, dy = false,
           r = false;
      while (!fresh.empty() && fresh.front().page == page) {
        auto &h = fresh.front();
        present[h.shape] = true;
        bool absent = !origins.contains(h.anchor), changed = !seen[h.shape];
        o |= absent;
        s |= changed;
        b |= absent && changed;
        m |= h.shape == chosen;
        dx |= h.shape == offset(-x, y);
        dy |= h.shape == offset(x, -y);
        r |= h.shape == offset(-x, -y);
        fresh = fresh.subspan(1);
      }
      ++result.aligned;
      for (Id shape = 0; shape < shapes; ++shape)
        result.distribution[shape] += present[shape];
      result.fresh_anchor += o;
      result.fresh_shape += s;
      result.fresh_both += b;
      result.match += m;
      result.reflected_x += dx;
      result.reflected_y += dy;
      result.reversed += r;
    }
  }
  require(result.aligned <= freq.both, "Missing common page");
  result.other = freq.both - result.aligned;
  return result;
}
void compare(Path dir) {
  auto summary = read<Summary>(dir / "p3");
  auto usage = read<Exposure>(dir / "reserve.f");
  require(summary.size() == usage.size(), "Wrong count file");
  Words names(dir);
  std::ofstream ledger(dir / "usage.tsv");
  std::ofstream binary(dir / "usage", std::ios::binary);
  ledger << "source\ttarget\taligned\tunaligned\toffered_x\toffered_y\tfresh_"
            "anchor\tfresh_shape\tfresh_both\tmatch\treflect_x\treflect_"
            "y\treverse\n";
  uint64_t paired = 0, known = 0, observed = 0, seen = 0;
  size_t i = 0;
  for (Id b = 0; b < buckets; ++b) {
    auto h = read<Hit>(file(dir, 4, b));
    std::ranges::sort(h);
    std::vector<Hit> all;
    for (Id phase = 1; phase <= 3; ++phase) {
      auto list = read<Hit>(file(dir, phase, b));
      all.insert(all.end(), list.begin(), list.end());
    }
    std::ranges::sort(all);
    Hits w = all, z = h;
    while (i < summary.size() &&
           Hash()(summary[i].record.pair.x) % buckets == b) {
      auto &s = summary[i];
      auto &p = s.record.pair;
      auto trained = extract(w, p), fresh = extract(z, p);
      require(!trained.empty(), "Missing training placements");
      auto a = contrast(trained, fresh, s, usage[i]);
      ledger << names.show(p.x) << '\t' << names.show(p.y) << '\t' << a.aligned
             << '\t' << a.other << '\t' << a.offered_x << '\t' << a.offered_y
             << '\t' << a.fresh_anchor << '\t' << a.fresh_shape << '\t'
             << a.fresh_both << '\t' << a.match << '\t' << a.reflected_x << '\t'
             << a.reflected_y << '\t' << a.reversed << '\n';
      append(binary, a);
      paired += a.aligned + a.other > 0;
      known += a.aligned > 0;
      observed += a.aligned + a.other;
      seen += a.aligned;
      ++i;
    }
  }
  ledger.close();
  binary.close();
  require(!!ledger && !!binary && i == summary.size(), "Missing rows");
  std::cout << i << " recurring proposals, " << paired << " on " << observed
            << " new pages counted once per pair, " << known << " with " << seen
            << " alignments by page\n";
}
} // namespace
int main(int argc, char **argv) try {
  roles::require(argc == 2, "Need discovery folder");
  compare(argv[1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
