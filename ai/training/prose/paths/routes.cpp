// Compare the exact sixes from already issued replies with possible routes.
#include "../combined/prior.hpp"
#include "bounds.hpp"
#include "end.hpp"
#include <iostream>

namespace {
using namespace paths;
constexpr Id modes = 6;
const std::array<std::string, modes> names{"one_whole",      "one_column",
                                           "three_whole",    "three_column",
                                           "combined_whole", "combined_column"};

struct Answers {
  uint8_t first = 0, whole = 0, terminal = 0;
  void add(Id j, Span target, Id p, const Reply &answer) {
    for (Id i = 0; i < horizon; ++i) {
      if (answer[i] != target[p + i + 1])
        return;
      if (!i)
        first |= 1u << j;
      if (!answer[i]) {
        terminal |= 1u << j;
        return;
      }
    }
    whole |= 1u << j;
  }
};

struct Delta {
  File<Written> changes;
  Id next = 0;
  const Reply &read(Id n, const Reply &base) {
    if (next < changes.size() && changes[next].number == n)
      return changes[next++].proposal;
    return base;
  }
};

struct Request {
  Id site, code;
  auto operator<=>(const Request &) const = default;
};

// Sort the training lookups so each part of the large text is needed once.
std::vector<Answers> read(const Source &src, const Text &target,
                          const File<Literal> &one, const File<Literal> &three,
                          std::vector<Ends> &ends) {
  auto words = target.words.view();
  require(words.size() < missing / 2, "Too many openings");
  std::vector<Request> tasks;
  tasks.reserve(2 * target.tokens());
  std::vector<Answers> hits(words.size());
  {
    File<combined::Prior> prior(src.table("combined", "prior"));
    Delta whole{File<Written>(src.table("combined", "six"))};
    Delta column{File<Written>(src.table("combined", "next"))};
    require(prior.size() == target.tokens(), "Wrong One ledger size");
    for (Id r = 0; r < target.rows(); ++r)
      for (Id p = target.starts[r]; p + 1 < target.starts[r + 1]; ++p) {
        Id i = p - r - 2;
        auto &a = prior[i];
        auto &answer = hits[p];
        answer.add(0, words, p, a.one);
        answer.add(1, words, p, a.column);
        answer.add(4, words, p, whole.read(i, a.one));
        answer.add(5, words, p, column.read(i, a.column));
        if (one[i].width == three[i].width) {
          if (one[i].column != three[i].column ||
              one[i].whole != three[i].whole)
            throw std::runtime_error("Equal widths disagree on reply");
          answer.first |= (answer.first & 3) << 2;
          answer.whole |= (answer.whole & 3) << 2;
          answer.terminal |= (answer.terminal & 3) << 2;
        } else if (three[i].width) {
          tasks.push_back({three[i].whole, 2 * p});
          tasks.push_back({three[i].column, 2 * p + 1});
        }
      }
    require(whole.next == whole.changes.size() &&
                column.next == column.changes.size(),
            "Unread replies");
  }
  std::sort(tasks.begin(), tasks.end());
  Terminal terminal(target);
  Text train(src.index());
  File<Id> pages(src.dir() / "train" / "pages");
  auto task = tasks.begin();
  for (Id row = 0; row < train.rows(); ++row) {
    Id stop = train.starts[row + 1];
    while (task != tasks.end() && task->site < stop) {
      auto [site, code] = *task++;
      hits[code / 2].add(2 + code % 2, words, code / 2,
                         after(train.words.view(), site));
    }
    terminal.observe(train.words.view(), stop - 2, pages[row]);
  }
  require(task == tasks.end(), "Unprocessed training sites");
  ends = terminal.finish();
  return hits;
}

struct PathCost {
  Kind kind;
  Id first, events, lost;

  PathCost(Id start, std::span<const Literal> widths)
      : kind(status(start, widths[horizon].width, horizon)),
        first(start ? horizon + 1 : 0), events(start ? 0 : missing), lost(0) {
    Id held = start;
    for (Id j = 1; j <= horizon; ++j) {
      Id w = widths[j].width;
      if (w < start + j)
        first = std::min(first, j);
      if (events == missing)
        continue;
      if (w <= 1) {
        events = missing;
      } else if (w <= held) {
        ++events;
        held = 2;
      } else {
        ++held;
      }
    }
    if (events != missing && start + horizon > widths[horizon].width)
      lost = start + horizon - widths[horizon].width;
  }
};

struct Tally {
  Id n = 0, impossible = 0;
  uint64_t amount = 0;
  std::array<Id, kinds> classes{};
  std::array<Id, 4> remove{};
  std::array<Id, horizon + 2> loss{};
  std::array<Id, horizon + 1> events{};

  void add(const PathCost &cost) {
    ++n;
    ++classes[cost.kind];
    if (cost.kind == shorter) {
      if (!cost.lost || cost.events != 1)
        throw std::runtime_error("Expected one sufficient release");
      ++remove[std::min(cost.lost, 4u) - 1];
    }
    ++loss[cost.first];
    if (cost.events == missing)
      ++impossible;
    else {
      ++events[cost.events];
      amount += cost.lost;
    }
  }
  void write(std::ostream &out) const {
    out << '\t' << n;
    for (Id v : classes)
      out << '\t' << v;
    for (Id v : remove)
      out << '\t' << v;
    for (Id v : loss)
      out << '\t' << v;
    for (Id v : events)
      out << '\t' << v;
    out << '\t' << impossible << '\t' << amount << '\n';
  }
};

constexpr std::array<std::string_view, 3> origins{"1-1", "3-3", "3-1"};
struct Study {
  Tally counts[2][modes * 2 + 1][2][origins.size()]{};
  void score(bool clear, std::span<const Literal> one,
             std::span<const Literal> three, std::span<const Answers> replies) {
    std::array<PathCost, 3> costs{PathCost(one.front().width, one),
                                  PathCost(three.front().width, three),
                                  PathCost(three.front().width, one)};
    Id single = (1 << modes) - 1;
    for (Id i = 0; i < horizon; ++i)
      single &= replies[i].first;
    Id whole = replies.front().whole;
    if ((single ^ whole) & 2)
      throw std::runtime_error("One Column changed under reopening");
    if (((single | whole) & 3) && costs[0].kind != attached)
      throw std::runtime_error("One left the original sites");
    if ((whole & 12) && costs[2].kind != attached)
      throw std::runtime_error("Three left its sites in one block");
    for (Id c = 0; c <= Id(clear); ++c)
      for (Id k = 0; k < costs.size(); ++k)
        counts[c][0][0][k].add(costs[k]);
    Id mask = single | (whole << modes);
    for (Id bits = mask; bits; bits &= bits - 1) {
      Id j = std::countr_zero(bits);
      Id reference = (j / modes) * modes + j % 2;
      bool gain = !(mask & (1u << reference));
      for (Id c = 0; c <= Id(clear); ++c)
        for (Id g = 0; g <= Id(gain); ++g)
          for (Id k = 0; k < costs.size(); ++k)
            counts[c][j + 1][g][k].add(costs[k]);
    }
  }
  void write(std::ostream &out) const {
    out << "clear\twriter\tgain\torigin\tn\tsilent\tattached\tshorter\talone\ta"
           "bsent";
    out << "\tremove1\tremove2\tremove3\tremove4plus";
    for (Id i = 0; i <= horizon + 1; ++i)
      out << "\tlost" << i;
    for (Id i = 0; i <= horizon; ++i)
      out << "\tchanges" << i;
    out << "\timpossible\tamount\n";
    for (Id c = 0; c < 2; ++c)
      for (Id j = 0; j <= 2 * modes; ++j) {
        auto name =
            j ? names[(j - 1) % modes] + (j <= modes ? "_1" : "_6") : "all";
        for (Id g = 0; g < 2; ++g)
          for (Id k = 0; k < origins.size(); ++k) {
            auto &x = counts[c][j][g][k];
            if (!x.n)
              continue;
            out << c << '\t' << name << '\t' << g << '\t' << origins[k];
            x.write(out);
          }
      }
  }
};

struct Finish {
  Id mask;
  bool ordinary, change_one, change_three;
};

struct Finishes {
  Id n = 0, real = 0, one = 0, three = 0;
  std::array<Id, 2> ordinary{}, change_one{}, change_three{};
  std::array<Id, 2 * modes> complete{};
  void add(bool available, bool strict, bool stable, Finish first,
           Finish block) {
    ++n;
    real += available;
    one += strict;
    three += stable;
    Id j = 0;
    for (auto s : {first, block}) {
      ordinary[j] += s.ordinary;
      change_one[j] += s.change_one;
      change_three[j] += s.change_three;
      for (Id i = 0; i < modes; ++i)
        complete[j * modes + i] += (s.mask >> i) & 1;
      ++j;
    }
  }
  void write(std::ostream &out) const {
    out << '\t' << n << '\t' << real << '\t' << one << '\t' << three;
    for (auto x : {ordinary, change_one, change_three})
      out << '\t' << x[0] << '\t' << x[1];
    for (Id x : complete)
      out << '\t' << x;
    out << '\n';
  }
};

struct EndingStudy {
  static constexpr std::array<Id, 11> minimum{0, 1, 2,  3,  4, 5,
                                              6, 7, 12, 24, 60};
  Finishes counts[2][minimum.size()]{};

  void score(bool clear, Ends ends, std::span<const Literal> one,
             std::span<const Literal> three, std::span<const Answers> replies) {
    if (ends.one > one.back().width || ends.three > three.back().width)
      throw std::runtime_error("Terminal width exceeds unrestricted width");
    Finish single{};
    std::array<Finish, horizon> blocks{};
    for (Id i = one.size(); i--;) {
      Id h = one.size() - 1 - i;
      Id w = one[i].width, v = three[i].width;
      auto step = [&](Id stride, Finish prior) -> Finish {
        auto &a = replies[i];
        if (h < stride)
          return {stride == 1 ? a.first : a.terminal, v && ends.one >= v + h,
                  ends.one > h, ends.three > h};
        Id next = one[i + stride].width;
        return {prior.mask & (stride == 1 ? a.first : a.whole),
                prior.ordinary && v && next >= v + stride,
                prior.change_one && next > stride,
                prior.change_three && three[i + stride].width > stride};
      };
      single = step(1, single);
      auto &block = blocks[i % horizon];
      block = step(horizon, block);
      bool real = w && one.back().width == w + h;
      bool strict = w && ends.one == w + h;
      bool stable = v && ends.three == v + h;
      if (((single.mask ^ block.mask) & 2) ||
          (((single.mask | block.mask) & 3) && !strict) ||
          ((single.mask & 12) && !single.ordinary) ||
          ((block.mask & 12) && !block.ordinary) ||
          (strict && !(real && single.change_one && block.change_one)) ||
          (stable && !(single.change_three && block.change_three &&
                       single.ordinary && block.ordinary)))
        throw std::runtime_error("Inconsistent terminal route");
      Id group = std::upper_bound(minimum.begin(), minimum.end(), h) -
                 minimum.begin() - 1;
      for (Id c = 0; c <= Id(clear); ++c)
        counts[c][group].add(real, strict, stable, single, block);
    }
  }

  void write(const Path &p) const {
    std::ofstream out(p);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "clear\tmin_real\tn\tone_real\tone_end\tthree_end\tordinary1"
           "\tordinary6\tchange_one1\tchange_one6\tchange_three1\tchange_"
           "three6";
    for (Id stride : {1, 6})
      for (auto &name : names)
        out << '\t' << name << '_' << stride;
    out << '\n';
    for (Id c = 0; c < 2; ++c)
      for (Id j = 0; j < minimum.size(); ++j) {
        out << c << '\t' << minimum[j];
        counts[c][j].write(out);
      }
    out.close();
  }
};
void run(Source src, const Path &out) {
  Text text(src.target());
  File<Literal> one(src.table("literal", "one")),
      three(src.table("literal", "three"));
  File<Id> rows(src.table("overlap", "rows"));
  require(rows.size() == 2 * text.rows() && one.size() == text.tokens() &&
              three.size() == one.size(),
          "Wrong number of cuts");
  std::vector<Ends> ends;
  auto replies = read(src, text, one, three, ends);
  EndingStudy complete;
  Binary widths(out / "ends");
  Study results;
  for (Id r = 0; r < text.rows(); ++r) {
    bool clear = !rows[2 * r] && !rows[2 * r + 1];
    Id pos = text.starts[r], offset = pos - r - 2, n = text.row(r).size();
    complete.score(clear, ends[r], one.view().subspan(offset, n),
                   three.view().subspan(offset, n),
                   std::span(replies).subspan(pos, n));
    widths.add(ends[r]);
    for (Id p = text.starts[r]; p + horizon + 1 < text.starts[r + 1]; ++p) {
      Id i = p - r - 2;
      results.score(clear, one.view().subspan(i), three.view().subspan(i),
                    std::span(replies).subspan(p));
    }
  }
  widths.close();
  complete.write(out / "end.tsv");
  results.write(std::cout);
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected corpus root, split, output");
  run({argv[1], argv[2]}, argv[3]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
