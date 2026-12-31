// Independent terminal support. A training paragraph contributes exactly
// one site before End and may match many target endings at that site.
#pragma once
#include "../position.hpp"
#include <unordered_map>
#include <vector>

namespace paths {
using namespace prose;
struct Ends {
  Id one, three;
};

class Terminal {
  struct Top {
    struct Site {
      Id page = missing, width = 0;
    };
    std::array<Site, 3> sites{};

    void offer(Id page, Id width) {
      if (width <= sites.back().width)
        return;
      Id i = 0;
      while (i < 2 && sites[i].page != page)
        ++i;
      if (sites[i].page == page && sites[i].width >= width)
        return;
      sites[i] = {page, width};
      while (i && sites[i].width > sites[i - 1].width) {
        std::swap(sites[i], sites[i - 1]);
        --i;
      }
    }
    void extend(const Top &other, Id cap) {
      for (auto x : other.sites)
        offer(x.page, std::min(x.width, cap));
    }
  };

  struct Target {
    Id row, p, left = 0;
    Top best{};
  };
  struct Range {
    Id first, stop;
  };
  Span text;
  std::vector<Target> rows;
  std::unordered_map<uint64_t, Range> pairs;
  std::unordered_map<Id, Id> singles;

  static uint64_t key(Span t, Id p) {
    return (uint64_t(t[p]) << 32) | t[p - 1];
  }

  int64_t compare(Id p, Span train, Id q) const {
    while (text[p] && text[p] == train[q]) {
      --p;
      --q;
    }
    return int64_t(text[p]) - train[q];
  }

  Id length(Id p, Span train, Id q) const {
    Id w = 0;
    while (text[p - w] && text[p - w] == train[q - w])
      ++w;
    return w;
  }

public:
  explicit Terminal(const Text &target) : text(target.words.view()) {
    rows.reserve(target.rows());
    for (Id i = 0; i < target.rows(); ++i)
      rows.push_back({i, target.starts[i + 1] - 2});
    std::sort(rows.begin(), rows.end(), [&](const Target &x, const Target &y) {
      return compare(x.p, text, y.p) < 0;
    });
    for (Id i = 0; i < rows.size(); ++i) {
      auto &x = rows[i];
      if (i)
        x.left = length(x.p, text, rows[i - 1].p);
      singles[text[x.p]] = i;
      pairs.try_emplace(key(text, x.p), Range{i, i}).first->second.stop = i + 1;
    }
  }

  // The last two spellings usually restrict the binary search to a
  // small interval. A missing pair permits at most one shared position.
  void observe(Span train, Id p, Id page) {
    auto it = pairs.find(key(train, p));
    if (it == pairs.end()) {
      auto one = singles.find(train[p]);
      if (one != singles.end())
        rows[one->second].best.offer(page, 1);
      return;
    }
    auto first = rows.begin() + it->second.first;
    auto last = rows.begin() + it->second.stop;
    auto right = std::lower_bound(first, last, p, [&](const Target &x, Id q) {
      return compare(x.p, train, q) < 0;
    });
    auto add = [&](Target &x) { x.best.offer(page, length(x.p, train, p)); };
    if (right != last)
      add(*right);
    if (right != first)
      add(*(right - 1));
  }

  std::vector<Ends> finish() {
    // Every shared suffix of two entries is shared throughout the interval
    // between them in reversed order. Propagate with the adjacent cap.
    for (Id i = 1; i < rows.size(); ++i)
      rows[i].best.extend(rows[i - 1].best, rows[i].left);
    for (Id i = rows.size(); i > 1; --i)
      rows[i - 2].best.extend(rows[i - 1].best, rows[i - 1].left);
    std::vector<Ends> out(rows.size());
    for (auto &x : rows)
      out[x.row] = {x.best.sites[0].width, x.best.sites[2].width};
    return out;
  }
};
} // namespace paths
