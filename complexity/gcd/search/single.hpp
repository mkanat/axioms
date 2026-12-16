#pragma once
#include "screening.hpp"
#include <bit>
#include <map>
#include <tuple>

namespace gcd_search {
// Necessary finite game for a single helper. Follow only drawings
// admitting nearby inputs. A nonpersistent forced tie or a rank drop
// grants free success, and arbitrary strict sides are more favorable
// than committing to a single drawing. See README for the simulation.
class SingleBound {
  using Mask = unsigned;
  struct Split {
    Mask left, right, either;
    auto operator<=>(const Split &) const = default;
  };
  struct Mode {
    int cost;
    Mask valid, exposed;
    vector<Split> reads;
    void add(Mask less, Mask more) {
      reads.push_back({less & ~more, more & ~less, less & more});
      exposed |= valid & ~(less | more);
    }
    void finish() {
      sort(reads.begin(), reads.end());
      reads.erase(unique(reads.begin(), reads.end()), reads.end());
    }
  };
  Control &ctl;
  vector<Input> grid;
  Mask scored, full;
  vector<Mode> modes;
  map<tuple<int, int, int>, vector<signed char>> memo;
  uint64_t calls = 0;

  template <class F> Mask mask(F test) const {
    Mask m = 0;
    for (size_t i = 0; i < grid.size(); i++)
      if (test(grid[i]))
        m |= 1u << i;
    return m;
  }

  void populate() {
    Mode original{0, full, 0, {}};
    for (auto q : questions(3))
      original.add(mask([&](auto x) { return row(q, x).c < 0; }),
                   mask([&](auto x) { return row(q, x).c > 0; }));
    modes.push_back(original);
    Mode open = original;
    open.cost = 1;
    open.add(full, full);
    modes.push_back(open);
    auto &qs = four_reads();
    for (auto u : qs)
      if (u.involves(3)) {
        Mode one{1, full, 0, {}};
        for (auto q : qs) {
          if (persistent(u, u, q, false))
            continue;
          auto strict = [&](int sign) {
            Placement p{3, {{u, 0}, {q, sign}}};
            return mask([&](auto x) { return first_possible(p, x); });
          };
          one.add(strict(-1), strict(1));
        }
        one.finish();
        modes.push_back(std::move(one));
      }
    for (size_t i = 0; i < qs.size(); i++)
      for (size_t j = i + 1; j < qs.size(); j++) {
        auto u = qs[i], v = qs[j];
        if (!u.involves(3) || !v.involves(3))
          continue;
        Placement pair{3, {{u, 0}, {v, 0}}};
        if (!Probe(pair).second)
          continue;
        auto valid = mask([&](auto x) { return first_possible(pair, x); });
        if (!(valid & scored))
          continue;
        Mode two{2, valid, 0, {}};
        for (auto q : qs) {
          if (persistent(u, v, q, true))
            continue;
          auto sign = [&](auto t) {
            auto a = row(u, t), b = row(v, t);
            auto d = a.det(b, row(q, t)), m = a.minor(b);
            return !m || !d ? 0 : (d > 0) == (m > 0) ? 1 : -1;
          };
          two.add(mask([&](auto x) { return sign(x) < 0; }),
                  mask([&](auto x) { return sign(x) > 0; }));
        }
        two.finish();
        modes.push_back(std::move(two));
      }
  }

  bool possible(Mask s, int current, int w, int r) {
    auto need = s & scored;
    if (!need)
      return true;
    if (!w || !r)
      return false;
    if ((++calls & 4095) == 0)
      ctl.poll();
    r = min(w, r);
    const auto &mode = modes[current];
    // With two actions at most, a new placement can only be
    // a single-decision Change and one read on one surface.
    bool read_only = w <= 2 && (!current || popcount(need) > 1 || w == 1);
    if (read_only &&
        ((need & ~mode.exposed) || (mode.cost < 2 && popcount(need) > (1 << r) - 1)))
      return false;
    auto &layer = memo[{current, w, r}];
    if (layer.empty())
      layer.resize(full + 1);
    auto &result = layer[s];
    if (result)
      return result == 1;
    // With no room after the read for both a placement and a read,
    // every remaining position must be exposed in the current mode.
    if ((w > 2 && r > 1) || !(need & ~mode.exposed)) {
      for (auto [a, b, flex] : mode.reads) {
        a &= s;
        b &= s;
        flex &= s;
        if (r == 1 && ((a | b | flex) & need))
          continue;
        for (Mask sub = flex;; sub = (sub - 1) & flex) {
          auto left = a | sub, right = b | (flex ^ sub);
          if (popcount(left & scored) < popcount(right & scored))
            swap(left, right);
          if (left != s && right != s && possible(left, current, w - 1, r - 1) &&
              possible(right, current, w - 1, r - 1)) {
            result = 1;
            return true;
          }
          if (!sub)
            break;
        }
      }
    }
    if (!read_only)
      for (size_t i = 1; i < modes.size(); i++) {
        int price = modes[i].cost + !current;
        if (price >= w || int(i) == current || (s & ~modes[i].valid))
          continue;
        if (possible(s, int(i), w - price, r)) {
          result = 1;
          return true;
        }
      }
    result = -1;
    return false;
  }

public:
  SingleBound(Control &ctl, int n) : ctl(ctl), grid(targets(min(n, 6))) {
    scored = (1u << grid.size()) - 1;
    grid.push_back({1, 100});
    grid.push_back({99, 100});
    full = (1u << grid.size()) - 1;
    populate();
  }
  bool possible(int w, int r) {
    if (w < 0 || r < 0 || w > 8)
      throw invalid_argument("unsupported finite game budget");
    return possible(full, 0, w, r);
  }
};
} // namespace gcd_search
