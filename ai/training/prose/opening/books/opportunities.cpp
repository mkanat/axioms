// An evaluation-only census. This program must see the author's positions
// after each cut and the already completed opening ledger.
#include "../ballots.hpp"

namespace opening {
struct Exposure {
  Id whole, run;
};

struct Facts {
  bool room = false, letters = false, legal = false;
  bool possible = false, wider = false, frame = false, chosen = false;
  bool returns = false, complete = false, placed = false, exact = false;
  Id new_positions = 0;
  bool new_proposal = false;
};

struct Totals {
  Count n = 0, room = 0, letters = 0, legal = 0;
  Count possible = 0, wider = 0, frames = 0, supported = 0, chosen = 0;
  Count returns = 0, complete = 0, available = 0, placed = 0, exact = 0;
  Count positions = 0, proposals = 0, right = 0, six = 0;

  void add(const Facts &x) {
    ++n;
    room += x.room;
    letters += x.letters;
    legal += x.legal;
    possible += x.possible;
    wider += x.wider;
    frames += x.frame;
    supported += x.possible && x.frame;
    chosen += x.chosen;
    returns += x.returns;
    complete += x.complete;
    available += x.chosen && x.complete;
    placed += x.placed;
    exact += x.exact;
    positions += x.new_positions;
    proposals += x.new_proposal;
    right += x.new_proposal && x.placed;
    six += x.new_proposal && x.exact;
  }

  void show(const std::string &name) const {
    std::cout << name << ' ' << n << ' ' << room << ' ' << letters << ' '
              << legal << ' ' << possible << ' ' << wider << ' ' << frames
              << ' ' << supported << ' ' << chosen << ' ' << returns << ' '
              << complete << ' ' << available << ' ' << placed << ' ' << exact
              << ' ' << positions << ' ' << proposals << ' ' << right << ' '
              << six << '\n';
  }
};

// Distinct target starts of distinct widths can coincide in one paragraph.
// A bit for each width counts the first such occasion regardless of the cut.
struct Addresses {
  std::vector<Byte> actual, predicted;
  explicit Addresses(Id n) : actual(n), predicted(n) {}

  static bool added(Byte &bits, Id w) {
    Byte mask = 1u << (w - 1);
    bool fresh = !(bits & mask);
    bits |= mask;
    return fresh;
  }
};

struct Opportunities {
  Text target;
  File<Id> pages, counts;
  File<Byte> alphabet;
  File<Exposure> exposure;
  File<Result> votes;
  File<Site> sites;
  File<Written> overrides;
  size_t vote = 0, reply = 0;
  Totals all, first, later, clear;

  Opportunities(Source source, const Path &out)
      : target(source.target()), pages(source.target() / "pages"),
        counts(source.index() / "counts"),
        alphabet(out / (source.split + ".letters")),
        exposure(source.table("overlap", "rows")),
        votes(out / (source.split + ".votes")), sites(out / "sites"),
        overrides(out / (source.split + ".primary")) {
    require(target.rows() == pages.size() && target.rows() == exposure.size(),
            "Inconsistent paragraphs");
  }

  Id legal_widths(Span row) const {
    if (!alphabet[row.front()])
      return 0;
    Id mask = 0;
    bool admissible = false;
    for (Id w = 1; w <= width_limit && w <= row.size(); ++w) {
      Id id = row[w - 1];
      if (!alphabet[id])
        continue;
      bool unknown = id + 1 >= counts.size();
      if (unknown || counts[id + 1] - counts[id] < limit[strict])
        admissible = true;
      if (admissible)
        mask |= 1u << (w - 1);
    }
    return mask;
  }

  void observe(Id r, Span row, Id q, Id mask, Addresses &seen) {
    Id number = target.starts[r] + q - 3 - r;
    while (vote < votes.size() && votes[vote].x.number < number)
      ++vote;
    Facts x;
    x.room = q >= 6;
    x.letters = x.room && alphabet[row.front()];
    x.frame = vote < votes.size() && votes[vote].x.number == number;
    Id width = x.frame ? votes[vote].x.w : 0;
    bool found_width = false;
    for (Id w = 1; w <= width_limit && w + 5 <= q; ++w) {
      if (!(mask & (1u << (w - 1))))
        continue;
      x.legal = true;
      found_width |= width == w;
      for (Id h = 0; h + w <= horizon; ++h) {
        if (!std::ranges::equal(row.first(w), row.subspan(q + h, w)))
          continue;
        x.possible = true;
        x.wider |= w > 1;
        x.chosen |= width == w;
        x.new_positions += Addresses::added(seen.actual[q + h], w);
      }
    }
    if (x.frame) {
      auto d = votes[vote];
      require(found_width && d.x.row == r && d.x.cut == q,
              "Opening width or address disagrees");
      Id h = sites[d.moving.whole.first].step;
      x.returns = h < horizon;
      x.complete = h + width <= horizon;
      if (x.complete) {
        while (reply < overrides.size() && overrides[reply].number < number)
          ++reply;
        auto a = overrides[reply];
        require(a.number == number &&
                    std::ranges::equal(row.first(width),
                                       Span(a.proposal).subspan(h, width)),
                "No complete return in the chosen words");
        x.new_proposal = Addresses::added(seen.predicted[q + h], width);
        x.placed =
            std::ranges::equal(row.first(width), row.subspan(q + h, width));
        x.exact = std::ranges::equal(a.proposal, row.subspan(q, horizon));
      }
    }
    all.add(x);
    (r == 0 || pages[r] != pages[r - 1] ? first : later).add(x);
    if (!exposure[r].whole && !exposure[r].run)
      clear.add(x);
  }

  void run() {
    for (Id r = 0; r < target.rows(); ++r) {
      auto row = target.row(r);
      Addresses seen(row.size());
      Id mask = legal_widths(row);
      for (Id q = 1; q + horizon <= row.size(); ++q)
        observe(r, row, q, mask, seen);
    }
    std::cout << "panel n6 room letters legal possible wider frames supported "
                 "chosen returns complete available placed exact "
                 "positions proposals right six\n";
    all.show("all");
    first.show("first");
    later.show("later");
    clear.show("clear");
  }
};
} // namespace opening

int main(int argc, char **argv) try {
  prose::require(argc == 4, "Use opportunities root split opening_directory");
  opening::Opportunities({argv[1], argv[2]}, argv[3]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
