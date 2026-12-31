// Elect the tied column using the article. Keep every witness with that
// Mass for the next vote, including witnesses without the article link.
#include "tie.hpp"
#include "unrelated.hpp"
using namespace history;
using namespace history::ties;

constexpr Id border = horizon - 1;
using Proposed = std::array<Id, border + horizon>;
using Evidence = std::array<Wide, Methods>;
struct Width {
  Id full = 0, left = 0, right = 0, frame = 0;
};

struct Inventory {
  std::unordered_map<Id, Id> totals;
  std::unordered_map<Wide, std::vector<Id>> pairs;
  void clear() {
    totals.clear();
    pairs.clear();
  }
  static Wide key(Id a, Id b) { return (Wide(a) << 32) | b; }
  void add(View text, Id first, Id stop, Id) {
    for (Id p = first; p < stop; ++p) {
      ++totals[text[p]];
      if (text[p - 1])
        pairs[key(text[p - 1], text[p])].push_back(p);
    }
  }
  Id occurrences(Id x) const {
    auto it = totals.find(x);
    return it == totals.end() ? 0 : it->second;
  }
  Width aligned(View text, Marks letters, const Proposed &a, Id i,
                bool extended) const {
    Width best;
    if (!a[i])
      return best;
    Id before = extended ? 0 : border;
    auto consider = [&](Id p, bool left_known) {
      // The second lookup need only supply alignments not already counted.
      if (!left_known && i > before && a[i - 1] && text[p - 1] == a[i - 1])
        return;
      Id l = 0, r = 0;
      while (i > before + l && a[i - l - 1] && a[i - l - 1] == text[p - l - 1])
        ++l;
      while (i + r + 1 < a.size() && a[i + r + 1] && p + r + 1 < text.size() &&
             a[i + r + 1] == text[p + r + 1])
        ++r;
      Id inside = std::min(l, i - border);
      auto eligible = [&](Id b, Id e) {
        return e > b && std::any_of(a.begin() + b, a.begin() + e + 1,
                                    [&](Id x) { return letters[x]; });
      };
      if (eligible(i - inside, i + r)) {
        best.full = std::max(best.full, inside + 1 + r);
        if (eligible(i - inside, i))
          best.left = std::max(best.left, inside + 1);
        if (eligible(i, i + r))
          best.right = std::max(best.right, 1 + r);
      }
      if (extended && eligible(i - l, i + r))
        best.frame = std::max(best.frame, l + 1 + r);
    };
    if (i > before && a[i - 1]) {
      auto it = pairs.find(key(a[i - 1], a[i]));
      if (it != pairs.end())
        for (Id p : it->second)
          consider(p, true);
    }
    if (i + 1 < a.size() && a[i + 1]) {
      auto it = pairs.find(key(a[i], a[i + 1]));
      if (it != pairs.end())
        for (Id p : it->second)
          consider(p - 1, false);
    }
    return best;
  }
};

struct History {
  Marks letters;
  View counts, visible, shuffled, outside;
  Inventory earlier, same, permuted, unrelated;
  Proposed a{};
  History(Marks flags, View offsets) : letters(flags), counts(offsets) {}
  void prefix(View row) {
    std::fill_n(a.begin(), border, 0);
    Id length = std::min(size_t(border), row.size());
    std::copy_n(row.end() - length, length, a.begin() + border - length);
  }
  Id occurrences(Id x) const {
    return earlier.occurrences(x) + same.occurrences(x);
  }
  Id loose(Id i) const {
    if (!occurrences(a[i]))
      return 0;
    Id lo = i, hi = i;
    while (lo > border && occurrences(a[lo - 1]))
      --lo;
    while (hi + 1 < a.size() && occurrences(a[hi + 1]))
      ++hi;
    if (lo == hi || std::none_of(a.begin() + lo, a.begin() + hi + 1,
                                 [&](Id x) { return letters[x]; }))
      return 0;
    return hi + 1 - lo;
  }
  Evidence evidence(const Tail &words, Id k) {
    Evidence h{};
    if (!words[k])
      return h;
    std::copy(words.begin(), words.end(), a.begin() + border);
    Id i = k + border;
    Width e = earlier.aligned(visible, letters, a, i, true);
    Width p = same.aligned(visible, letters, a, i, true);
    h[Prior] = e.full;
    h[Within] = p.full;
    h[Article] = h[Allow] = h[k ? Later : Initial] = std::max(e.full, p.full);
    h[Left] = std::max(e.left, p.left);
    h[Right] = std::max(e.right, p.right);
    h[Frame] = std::max(e.frame, p.frame);
    Width s = permuted.aligned(shuffled, letters, a, i, true);
    Width u = unrelated.aligned(outside, letters, a, i, true);
    h[Shuffle] = s.full;
    h[Other] = u.full;
    h[Loose] = loose(i);
    h[Frequency] = letters[a[i]] ? occurrences(a[i]) : 0;
    h[Mass] = h[Frequency] != 0;
    for (Id j = k + 1; j < horizon && words[j]; ++j) {
      Id x = words[j];
      if (letters[x] && counts[x + 1] - counts[x] < 4096 &&
          earlier.occurrences(x)) {
        h[Clue] = 1;
        break;
      }
    }
    h[Extra] = h[Article] ? h[Article] : h[Clue];

    h[PriorFrame] = e.frame;
    h[WithinFrame] = p.frame;
    h[ShuffleFrame] = s.frame;
    h[OtherFrame] = u.frame;
    h[TrainAny] = counts[a[i] + 1] - counts[a[i]];
    if (letters[a[i]]) {
      h[PriorCount] = earlier.occurrences(a[i]);
      h[WithinCount] = same.occurrences(a[i]);
      h[OtherCount] = unrelated.occurrences(a[i]);
      h[TrainCount] = h[TrainAny];
    }
    // Lexicographic pairs. Even the full uint32 occurrence count cannot
    // overtake a one-position advantage in the matching Collection.
    auto pair = [&](Method width, Method count) {
      return (h[width] << 32) | h[count];
    };
    h[Backup] = h[Frame] ? h[Frame] << 32 : h[Frequency];
    h[JointCount] = pair(Frame, Frequency);
    h[PriorBoth] = pair(PriorFrame, PriorCount);
    h[WithinBoth] = pair(WithinFrame, WithinCount);
    h[ShuffleBoth] = pair(ShuffleFrame, PriorCount);
    h[OtherBoth] = pair(OtherFrame, OtherCount);
    h[Any] = occurrences(a[i]);
    h[AllLocal] = pair(Frame, Any);
    h[Global] = pair(Frame, TrainAny);
    h[Full] = h[AllLocal];
    h[PriorFull] = (h[PriorFrame] << 32) | earlier.occurrences(a[i]);
    h[WithinFull] = (h[WithinFrame] << 32) | same.occurrences(a[i]);
    h[ShuffleFull] = (h[ShuffleFrame] << 32) | earlier.occurrences(a[i]);
    h[OtherFull] = (h[OtherFrame] << 32) | unrelated.occurrences(a[i]);
    return h;
  }
};

struct Candidate {
  Tail words;
  Id origin;
};

struct Band {
  Id first, stop, earliest;
  Wide methods;
  Id size() const { return stop - first; }
};

struct Support {
  std::pair<Wide, Wide> best{};
  Id count = 0, first = missing;
  void add(std::pair<Wide, Wide> rank, Id p) {
    if (rank < best)
      return;
    if (rank > best) {
      best = rank;
      count = 0;
      first = missing;
    }
    ++count;
    first = std::min(first, p);
  }
  bool beats(const Support &other) const {
    if (best != other.best)
      return best > other.best;
    if (count != other.count)
      return count > other.count;
    return first < other.first;
  }
};

struct Ballots {
  prose::Binary out;
  std::vector<Candidate> rows;
  History history;
  Id number = 0, column = 0;
  Ballots(const Files &f, Marks letters, View offsets)
      : out(f.path("ties")), history(letters, offsets) {}
  void emit(Wide methods, Id p) {
    if (p != column)
      out.add(Pick{number, p, methods});
  }

  // The rows are sorted by the entire reply and then by training position.
  // A surviving contiguous band always agrees on the preceding columns.
  void elect(Id first, Id stop, Id k, Wide methods) {
    if (first + 1 == stop || k == horizon) {
      emit(methods, rows[first].origin);
      return;
    }
    std::array<Band, 256> tied;
    Id total = 0, original = 0;
    for (Id i = first, j; i < stop; i = j) {
      Id earliest = rows[i].origin;
      for (j = i + 1; j < stop && rows[i].words[k] == rows[j].words[k]; ++j)
        earliest = std::min(earliest, rows[j].origin);
      if (total && j - i < tied[0].size())
        continue;
      if (total && j - i > tied[0].size())
        total = 0;
      if (!total || earliest < tied[original].earliest)
        original = total;
      tied[total++] = {i, j, earliest, 0};
    }
    if (total == 1) {
      auto &r = tied[0];
      elect(r.first, r.stop, k + 1, methods);
      return;
    }
    if (!rows[tied[original].first].words[k]) {
      auto allow = methods & (Wide{1} << Allow);
      if (methods != allow)
        emit(methods ^ allow, tied[original].earliest);
      if (!allow)
        return;
      methods = allow;
    }
    std::array<Support, Methods> top{};
    std::array<Id, Methods> winner{};
    for (Id i = 0; i < total; ++i) {
      auto &r = tied[i];
      std::array<Support, Methods> group{};
      for (Id j = r.first; j < r.stop; ++j) {
        auto e = history.evidence(rows[j].words, k);
        for (Wide m = methods; m; m &= m - 1) {
          Id a = std::countr_zero(m);
          group[a].add({e[a], a >= Full ? e[TrainAny] : 0}, rows[j].origin);
        }
      }
      for (Wide m = methods; m; m &= m - 1) {
        Id a = std::countr_zero(m);
        if (group[a].beats(top[a])) {
          top[a] = group[a];
          winner[a] = i;
        }
      }
    }
    for (Wide m = methods; m; m &= m - 1) {
      Id a = std::countr_zero(m);
      tied[winner[a]].methods |= Wide{1} << a;
    }
    for (Id i = 0; i < total; ++i) {
      auto &r = tied[i];
      if (r.methods)
        elect(r.first, r.stop, k + 1, r.methods);
    }
  }

  void vote(Id n, Reply r, View sites, View train, View prefix) {
    number = n;
    column = r.column;
    history.prefix(prefix);
    rows.clear();
    for (Id p : sites)
      rows.push_back({read(train, p), p});
    std::sort(rows.begin(), rows.end(), [](auto &a, auto &b) {
      if (a.words == b.words)
        return a.origin < b.origin;
      return a.words < b.words;
    });
    elect(0, rows.size(), 0, all);
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Input in(f);
  File<Id> text(f.index() / "text"), offsets(f.index() / "counts"),
      permuted(f.source("permuted")),
      sites(f.table("literal", "one.witnesses"));
  Records<Counterpart> sources(f.source("sources"));
  Records<Reply> one(f.table("literal", "one"));
  Ballots ballots(f, in.letters, offsets.view());
  auto &book = ballots.history;
  auto train = text.view();
  Unrelated foreign(f, train);
  Id n = 0;
  size_t at = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r)) {
      book.earlier.clear();
      book.permuted.clear();
    }
    book.same.clear();
    foreign.start(sources.get(), book.unrelated);
    book.outside = train.first(foreign.next);
    book.shuffled = permuted.view().first(start);
    for (Id p = start; p < in.stop(r); ++p, ++n) {
      book.visible = in.text.first(p + 1);
      book.same.add(book.visible, p, p + 1, r);
      auto t = one.get();
      if (t.count() > 1) {
        require(at + t.n <= sites.size(), "Truncated training panel");
        ballots.vote(n, t, sites.view().subspan(at, t.n), train,
                     book.visible.subspan(start));
      }
      at += t.count();
    }
    book.earlier.add(in.text.first(in.stop(r)), start, in.stop(r), r);
    book.permuted.add(permuted.view().first(in.stop(r)), start, in.stop(r), r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens() && at == sites.size(), "Incomplete ballots");
  sources.close();
  one.close();
  ballots.out.close();
}
