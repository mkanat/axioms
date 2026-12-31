// Score the changed decisions only, after all of their alignments are known.
#include "../position.hpp"
#include "tie_changes.hpp"
#include <iostream>
#include <string_view>

namespace literal::change {
struct Screen {
  Id whole, run;
};

struct Counter {
  Id prev = UINT32_MAX;
  Wide n = 0, gains = 0, losses = 0, pages = 0, up = 0, down = 0;
  Wide first = 0, first_gain = 0, first_loss = 0;
  bool seen = false;
  std::int64_t net = 0;

  void close() {
    pages += seen;
    up += net > 0;
    down += net < 0;
    seen = false;
    net = 0;
  }
  void add(Id page, bool eligible, bool before, bool after) {
    bool changed_page = prev != page;
    if (changed_page) {
      close();
      prev = page;
    }
    if (!eligible)
      return;
    ++n;
    seen = true;
    gains += after;
    losses += before;
    net += int(after) - int(before);
    first += changed_page;
    first_gain += changed_page && after;
    first_loss += changed_page && before;
  }
  void show(std::ostream &f) {
    close();
    for (Wide v :
         {n, gains, losses, pages, up, down, first, first_gain, first_loss})
      f << '\t' << v;
    f << '\n';
  }
};

using Labels = std::vector<std::string_view>;
const Labels sizes{"1", "2", "3", "4+"};
struct Group {
  std::string_view name;
  Labels values;
};
const std::array<Group, 9> names{{
    {"all", {"all"}},
    {"released", sizes},
    {"retained", sizes},
    {"votes", {"1", "2+"}},
    {"equal_additions", {"none", "both"}},
    {"margin", {"1", "2-4", "5+"}},
    {"width_one", {"decisive", "old", "tie", "new"}},
    {"articles", {"1/1", "1/2", "1/3+", "2/2", "2/3+", "3+/3+"}},
    {"end", {"neither", "old", "new", "both"}},
}};

using Categories = std::array<Id, names.size()>;
Categories groups(const Change &c, bool old_end, bool new_end) {
  Id gap = c.width - c.decisive, margin = c.new_count - c.old_count;
  Id broad = c.decisive == 1              ? 0
             : c.old_final > c.new_final  ? 1
             : c.old_final == c.new_final ? 2
                                          : 3;
  Id pages = c.pages == 1 ? c.at_pages - 1 : c.pages == 2 ? c.at_pages + 1 : 5;
  return {0,
          std::min(4u, gap) - 1,
          std::min(4u, c.decisive) - 1,
          c.votes > 1,
          c.prior > c.votes,
          margin == 1   ? 0u
          : margin <= 4 ? 1u
                        : 2u,
          broad,
          pages,
          old_end + 2u * new_end};
}

struct Panel {
  std::array<std::array<Counter, 6>, names.size()> counts{};
  void add(const Categories &keys, Id page, bool eligible, bool old,
           bool next) {
    if (old && next)
      throw std::runtime_error("Both changed replies claimed one answer");
    for (Id i = 0; i < keys.size(); ++i)
      counts[i].at(keys[i]).add(page, eligible, old, next);
  }
  void show(std::ostream &f, bool clear, bool three, Id objective) {
    const char *targets[] = {"next", "six", "full"};
    for (size_t i = 0; i < names.size(); ++i)
      for (size_t j = 0; j < names[i].values.size(); ++j) {
        auto &c = counts[i][j];
        if (!c.n && i)
          continue;
        f << (clear ? "clear" : "all") << '\t' << (three ? "three" : "one")
          << '\t' << targets[objective] << '\t' << names[i].name << '\t'
          << names[i].values[j];
        c.show(f);
      }
  }
};

void run(prose::Source source, const Path &changes, const Path &out) {
  prose::Text target(source.target());
  prose::File<Id> train(source.index() / "text"),
      pages(source.target() / "pages");
  prose::File<Screen> screen(source.table("overlap", "rows"));
  prose::File<Change> data(changes);
  if (target.rows() != pages.size() || target.rows() != screen.size())
    throw std::runtime_error("Unequal paragraph counts");
  Panel panels[2][2][3]{};
  Id row = 0;
  Wide previous = 0;
  for (auto &c : data.view()) {
    Wide key = Wide(c.number) * 4 + c.contrast + 1;
    if (key <= previous || c.number >= target.tokens() || c.contrast > 3 ||
        c.width <= c.decisive || !c.decisive || !c.votes || c.votes > c.prior ||
        c.prior > c.old_count || c.old_count >= c.new_count ||
        c.old_final < c.old_count || c.new_final < c.new_count || !c.pages ||
        c.pages > c.at_pages || c.at_pages > 3)
      throw std::runtime_error("Invalid tie change");
    previous = key;
    while (c.number >= target.starts[row + 1] - row - 3)
      ++row;
    Id pos = c.number + row + 2;
    if (c.width > pos + 1 - target.starts[row])
      throw std::runtime_error("Claim is wider than the prompt");
    auto matches = [&](Id p) {
      return p > c.width && p < train.size() &&
             std::ranges::equal(
                 target.words.view().subspan(pos + 1 - c.width, c.width),
                 train.view().subspan(p + 1 - c.width, c.width));
    };
    if (!matches(c.before) || !matches(c.after))
      throw std::runtime_error("Origin disagrees with the visible ending");
    Id left = target.starts[row + 1] - pos - 2;
    auto truth = prose::after(target.words.view(), pos);
    auto a = prose::after(train.view(), c.before);
    auto b = prose::after(train.view(), c.after);
    bool column = c.contrast % 2 == 0;
    if (column ? a.front() == b.front() : a == b)
      throw std::runtime_error("Unchanged reply");
    Id last = column ? 0 : horizon - 1;
    auto keys = groups(c, !a[last], !b[last]);
    bool clear = !(screen[row].whole || screen[row].run);
    for (Id filtered = 0; filtered <= clear; ++filtered) {
      auto &arm = panels[filtered][c.contrast / 2];
      if (column)
        arm[0].add(keys, pages[row], true, a.front() == truth.front(),
                   b.front() == truth.front());
      else {
        arm[1].add(keys, pages[row], left >= horizon, a == truth, b == truth);
        arm[2].add(keys, pages[row], true, a == truth, b == truth);
      }
    }
  }
  std::ofstream f(out);
  f.exceptions(std::ios::badbit | std::ios::failbit);
  f << "scope\tbase\tobjective\tgroup\tvalue\tchanged\tgains\tlosses\tpages"
       "\tup\tdown\tfirst_changed\tfirst_gains\tfirst_losses\n";
  for (Id scope = 0; scope < 2; ++scope)
    for (Id base = 0; base < 2; ++base)
      for (Id obj = 0; obj < 3; ++obj)
        panels[scope][base][obj].show(f, scope, base, obj);
  f.close();
}
} // namespace literal::change

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error(
        "Give root, split, change records and output file");
  literal::change::run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
