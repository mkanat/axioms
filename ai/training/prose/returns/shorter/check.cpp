// Independent search inside the training text. Verify every recorded mark.
// Recount all short posting lists and a fixed sample of the long ones,
// without the Earlier index, the acceleration by neighbors or hypothesis votes.
#include "shorter.hpp"
#include <iostream>

namespace {
using namespace shorter;
using Flags = std::array<bool, tests>;

struct Audit {
  literal::Training train;
  Span text;
  File<uint8_t> letters;
  Open input;
  File<Result> all;
  File<Record> records;
  Wide count = 0, scanned = 0, marks = 0, varied = 0;
  bool pilot;

  Audit(Source s, Path file, bool small)
      : train(s.index(), s.dir() / "train" / "pages"), text(train.text),
        letters(s.target() / "letters"), input(s), all(name(s, "one", "all")),
        records(file), pilot(small) {}

  bool valid(Span z) const {
    if (z.empty() || z.size() > 5 || !letters[z.front()] || !letters[z.back()])
      return false;
    bool rare = false;
    for (Id w : z) {
      if (!w)
        return false;
      Id n = w + 1 < train.counts.size() ? train.counts[w + 1] - train.counts[w]
                                         : 0;
      rare |= letters[w] && Wide(n) * 3100 < train.counts.back();
    }
    return rare;
  }

  Flags assess(const Request &q, Id step, Mark m) const {
    const Pair &d = q.d;
    auto z = text.subspan(m.z, m.v);
    auto y = text.subspan(d.y, d.v);
    auto x = q.prefix.subspan(d.x, d.w);
    Id target = d.h - step;
    Id r = d.p + 1 + d.h, s = m.p + 1 + m.h;
    bool old = std::ranges::equal(z, y);
    bool copy = std::ranges::equal(z, x);
    Id left = d.x == 0 ? 0 : q.prefix[d.x - 1], right = q.prefix[d.x + d.w];
    bool both = left == text[m.z - 1] && right == text[m.z + m.v];
    bool reverse = right == text[m.z - 1] && left == text[m.z + m.v];
    bool same = target == m.h;
    bool prefix = same && std::ranges::equal(text.subspan(r - target, target),
                                             text.subspan(s - m.h, m.h));
    bool next = text[s + m.v] == text[r + d.v];
    Reply a = after(text, r + d.v - 1), b = after(text, s + m.v - 1);
    Id n = d.h + d.w >= int(horizon) ? 0 : horizon - d.h - d.w;
    bool tail = std::equal(a.begin(), a.begin() + n, b.begin());
    bool interval = q.prefix.size() + d.h + m.z + m.v == size_t(s) + d.x + d.w;
    bool fourth = text[m.p - 3] == text[d.p + step - 3];
    bool different = !old && !copy;
    bool main = both && different && prefix;
    Flags flags{};
    flags[place] = both && different && same;
    flags[lead] = main;
    flags[frame] = main && tail;
    flags[gap] = main && interval;
    flags[edge] = main && next;
    flags[longer] = main && fourth;
    flags[fit] = main && next && (interval || fourth);
    flags[original] = both && old && prefix;
    flags[original_frame] = flags[original] && tail;
    flags[recipient] = both && copy && prefix;
    flags[adjacent] =
        both && different && (target ? m.h + 1 == target : m.h == 1);
    flags[reversed] = different && !both && reverse && prefix;
    flags[loose_edge] = different && !both && prefix && next;
    flags[loose_frame] = flags[loose_edge] && tail;
    return flags;
  }

  bool varies(const Mark &a, const Mark &b) const {
    return !std::ranges::equal(text.subspan(a.z, a.v), text.subspan(b.z, b.v));
  }

  void verify(const Request &q, Id step, const Facts &facts) {
    auto &d = q.d;
    Id t = d.p + step;
    auto wanted = text.subspan(t - 2, 3);
    for (Id i = 0; i < tests; ++i) {
      auto &a = facts.evidence[i];
      require(a.pages <= facts.sites && bool(a.first.p) == bool(a.pages),
              "Inconsistent support");
      if (a.second.p) {
        require(a.pages >= 2 &&
                    train.pages.at(a.first.p) != train.pages.at(a.second.p) &&
                    varies(a.first, a.second),
                "False variation");
        ++varied;
      }
      for (auto &m : {a.first, a.second}) {
        if (!m.p) {
          require(m == Mark{}, "Corrupt empty mark");
          continue;
        }
        ++marks;
        Id r = m.p + 1 + m.h;
        require(m.h < horizon && m.p >= m.z + m.v + 3 && m.z >= 2 &&
                    r + m.v < text.size() &&
                    std::ranges::find(q.excluded, train.pages.at(m.p)) ==
                        q.excluded.end() &&
                    std::ranges::equal(wanted, text.subspan(m.p - 2, 3)) &&
                    valid(text.subspan(m.z, m.v)) &&
                    std::ranges::equal(text.subspan(m.z, m.v),
                                       text.subspan(r, m.v)) &&
                    std::find(text.data() + m.z, text.data() + r, 0u) ==
                        text.data() + r &&
                    assess(q, step, m)[i],
                "Invalid supporting paragraph");
      }
    }
    if (input.one[d.number].width == 3 && step == 0) {
      require(facts == Facts{}, "Unshortened opening");
      return;
    }
    if (!pilot && facts.sites > 16 && d.number % 1009 != 0)
      return;
    ++count;
    std::array<Id, tests> totals{}, last{};
    std::array<Mark, tests> first{};
    Flags different{};
    last.fill(missing);
    Id sites = 0;
    auto inspect = [&](Id p) {
      ++sites;
      Id a = train.pages.at(p);
      if (std::ranges::find(q.excluded, a) != q.excluded.end())
        return;
      Id start = p - 2;
      while (text[start - 1])
        --start;
      for (Id r = p + 1; r <= p + 6 && text[r]; ++r) {
        if (!letters[text[r]])
          continue;
        for (Id j = start; j + 4 <= p; ++j) {
          for (Id v = 1;
               v <= 5 && j + v + 3 <= p && text[j + v - 1] == text[r + v - 1];
               ++v) {
            if (!valid(text.subspan(j, v)))
              continue;
            Mark m{p, j, v, r - p - 1};
            auto flags = assess(q, step, m);
            for (Id i = 0; i < tests; ++i) {
              if (!flags[i])
                continue;
              if (last[i] != a) {
                ++totals[i];
                last[i] = a;
              }
              if (!first[i].p)
                first[i] = m;
              different[i] |= varies(m, first[i]);
            }
          }
        }
      }
    };
    if (pilot) {
      for (Id p = 4; p < text.size(); ++p)
        if (text[p] == wanted[2] && text[p - 2] == wanted[0] &&
            text[p - 1] == wanted[1])
          inspect(p);
    } else {
      // The last Mass supplies all sites, ordered on the two predecessors.
      auto possible = train.occurrences(wanted[2]);
      auto key = [&](Id p) { return std::pair{text[p - 1], text[p - 2]}; };
      auto needle = key(t);
      auto it =
          std::lower_bound(possible.begin(), possible.end(), needle,
                           [&](Id p, const auto &k) { return key(p) < k; });
      for (; it != possible.end() && key(*it) == needle; ++it)
        inspect(*it);
    }
    require(sites == facts.sites, "Missed sites");
    scanned += sites;
    for (Id i = 0; i < tests; ++i) {
      auto &a = facts.evidence[i];
      require(totals[i] == a.pages &&
                  (totals[i] >= 2 && different[i]) == a.varied(),
              "Independent support disagrees at " + std::to_string(d.number) +
                  ", condition " + std::to_string(i));
    }
  }

  void run() {
    Id i = 0;
    for (auto &a : all.view()) {
      if (!a.moves())
        continue;
      auto &d = a.pair;
      auto &f = records[i++];
      auto prompt = input.prompt(d.number);
      Request q{d, prompt.prefix, input.exclude(d.number, train.pages)};
      require(f.number == d.number && valid(q.x()) &&
                  !std::ranges::equal(q.x(), text.subspan(d.y, d.v)) &&
                  d.x + d.w + input.one[d.number].width <= prompt.cut &&
                  std::ranges::equal(
                      prompt.prefix.last(input.one[d.number].width),
                      text.subspan(d.p + 1 - input.one[d.number].width,
                                   input.one[d.number].width)) &&
                  std::ranges::equal(text.subspan(d.y, d.v),
                                     text.subspan(d.p + 1 + d.h, d.v)),
              "Original transfer inconsistent");
      verify(q, 0, f.visible);
      if (d.h)
        verify(q, d.h, f.shifted);
      else
        require(f.visible == f.shifted, "Unshifted origins disagree");
    }
    require(i == records.size(), "Extra records");
    std::cout << i << " exchanges, " << marks << " witnesses, " << varied
              << " varied pairs, " << count << " independent searches, "
              << scanned << " sites\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, facts and pilot|full");
  Audit({argv[1], argv[2]}, argv[3], std::string(argv[4]) == "pilot").run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
