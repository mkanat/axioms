#pragma once
#include "rules.hpp"
#include <ostream>
namespace force {
struct Row {
  Id id, page;
  Span words;
  bool marker, plain, clear;
};

// Ordinary and changed answers may agree, even on an active request.
struct Observation {
  bool supported, applied, real, right, prior, changed, offered;
  int net() const { return int(right) - int(prior); }
};
struct Counts {
  Id n{}, pages{}, supported{}, applied{}, offered{}, protected_end{};
  Id changed{}, base{}, trial{}, gains{}, losses{}, neither{};
  Id real{}, base_real{}, trial_real{}, real_gains{}, real_losses{};
  Id up{}, down{}, changed_pages{}, first_gain{}, first_loss{},
      first_change_gain{}, first_change_loss{};
  std::array<int, 10> top{};
  int low = 0;
  Id current = missing;
  int balance = 0;
  bool moved = false;

  void close() {
    if (current == missing)
      return;
    up += balance > 0;
    down += balance < 0;
    changed_pages += moved;
    low = std::min(low, balance);
    if (balance > top.back()) {
      top.back() = balance;
      std::ranges::sort(top, std::greater<>{});
    }
  }
  void add(const Row &r, Observation o) {
    int diff = o.net();
    if (r.page != current) {
      close();
      require(current == missing || r.page > current,
              "Non-contiguous articles");
      current = r.page;
      moved = false;
      balance = 0;
      ++pages;
      first_gain += diff > 0;
      first_loss += diff < 0;
    }
    ++n;
    supported += o.supported;
    applied += o.applied;
    offered += o.offered;
    protected_end += o.supported && !o.applied;
    changed += o.changed;
    base += o.prior;
    trial += o.right;
    gains += diff > 0;
    losses += diff < 0;
    neither += o.changed && !o.prior && !o.right;
    if (o.real) {
      ++real;
      base_real += o.prior;
      trial_real += o.right;
      real_gains += diff > 0;
      real_losses += diff < 0;
    }
    if (o.changed && !moved) {
      first_change_gain += diff > 0;
      first_change_loss += diff < 0;
      moved = true;
    }
    balance += diff;
  }
  static void header(std::ostream &out) {
    out << "\tn\tarticles\tsupported\tapplied\toffered_correct\tkept_end"
           "\tchanged\tbase\ttrial\tgains\tlosses\tchanged_neither"
           "\treal\tbase_real\ttrial_real\tgains_real\tlosses_real"
           "\tup\tdown\tchanged_articles\tfirst_gain\tfirst_loss"
           "\tfirst_change_gain\tfirst_change_loss\tmax_gain\ttop_ten_net\tmax_"
           "loss\n";
  }
  void write(std::ostream &out) {
    close();
    require(trial + losses == base + gains &&
                trial_real + real_losses == base_real + real_gains &&
                changed == gains + losses + neither &&
                supported == applied + protected_end && changed <= applied &&
                up + down <= changed_pages,
            "Inconsistent paired counts");
    for (auto x : {n,
                   pages,
                   supported,
                   applied,
                   offered,
                   protected_end,
                   changed,
                   base,
                   trial,
                   gains,
                   losses,
                   neither,
                   real,
                   base_real,
                   trial_real,
                   real_gains,
                   real_losses,
                   up,
                   down,
                   changed_pages,
                   first_gain,
                   first_loss,
                   first_change_gain,
                   first_change_loss})
      out << '\t' << x;
    int total = 0;
    for (int a : top)
      total += a;
    out << '\t' << top[0] << '\t' << total << '\t' << -low << '\n';
  }
};

struct References {
  Text text;
  File<Id> pages;
  File<uint8_t> letters;
  File<Id> flags;
  std::array<Id, 4> markers;

  References(const Source &s, const std::array<Id, 4> &p)
      : text(s.target()), pages(s.target() / "pages"),
        letters(s.target() / "letters"), flags(s.table("overlap", "rows")),
        markers(p) {
    require(pages.size() == text.rows() && flags.size() == 2 * pages.size(),
            "Bad row counts");
  }
  Row row(Id i) const {
    auto words = text.row(i);
    size_t alpha = 0;
    bool marker = false;
    for (Id x : words) {
      alpha += letters[x];
      marker |= std::ranges::find(markers, x) != markers.end();
    }
    return {i,
            pages[i],
            words,
            marker,
            !marker && 2 * alpha >= words.size(),
            !flags[2 * i] && !flags[2 * i + 1]};
  }
  Id r = 0;
  Row current{missing, 0, {}, false, false, false};
  template <class T> auto get(const T &t) {
    while (r < text.rows() && t.n + r + 3 >= text.starts[r + 1])
      ++r;
    require(r < text.rows() && t.n + r + 3 > text.starts[r],
            "Opening outside paragraph");
    if (current.id != r)
      current = row(r);
    Id cut = t.n + r + 3 - text.starts[r];
    require(cut <= current.words.size(), "Invalid cut");
    bool alphabetic =
        std::ranges::all_of(t.g, [&](Id x) { return letters[x] != 0; });
    return std::pair(current.words.subspan(cut), alphabetic);
  }
};
} // namespace force
