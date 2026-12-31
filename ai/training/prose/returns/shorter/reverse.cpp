// The first search worked from a recurrence back to an earlier Z.
// Now start from *every possible* earlier Z, including those which
// never recur. Observe the second position independently.
#include "reverse.hpp"
#include "../find.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace shorter;

struct Counter {
  std::array<Id, cells> last;
  Counter() { last.fill(missing); }
  void hit(Cell i, Id article, Amounts &counts) {
    if (last[i] != article) {
      ++counts[i];
      last[i] = article;
    }
  }
};

struct Look {
  Anchor a;
  Amounts *counts;
  Counter counter;

  void enter(Id page, Id p, Id b, Id v) {
    auto t = a.text;
    auto &q = a.q;
    if (q.blocked(page))
      return;
    auto z = t.subspan(b - v, v);
    auto y = t.subspan(q.d.y, q.d.v);
    if (std::ranges::equal(z, y) || std::ranges::equal(z, q.x()))
      return;
    auto hit = [&](Cell key) { counter.hit(key, page, *counts); };
    hit(opportunity);
    for (Id j = 1; j <= a.h; ++j)
      if (t[p + j] != t[a.p + j])
        return;
    hit(ready);
    Id r = p + 1 + a.h;
    auto at = [&](Id j, Span words) {
      for (Id w : words)
        if (t[j++] != w)
          return false;
      return true;
    };
    bool same = at(r, z), fixed = at(r, y);
    if (same)
      hit(back);
    if (fixed)
      hit(left_y);
    if (counter.last[back] == page && counter.last[left_y] == page)
      hit(both_ways);
    if (at(r, q.x()))
      hit(left_x);
    if (r - b == a.distance()) {
      hit(tied_gap);
      if (same)
        hit(tied_back);
      if (fixed)
        hit(tied_y);
    }
    for (Id j = 0; j < horizon && t[p + 1 + j]; ++j)
      if (j != a.h && at(p + 1 + j, z)) {
        hit(elsewhere);
        if (j == a.alternate())
          hit(nearby);
      }
  }
};

struct Task {
  std::array<Id, 3> key;
  Id request, result;
  bool shifted;
  auto operator<=>(const Task &) const = default;
};

struct Run {
  literal::Training train;
  Spellings spell;
  Open input;
  File<Record> facts;
  std::vector<Request> questions;
  std::vector<Task> tasks;
  std::vector<Reverse> answer;
  std::vector<Id> index;
  Wide sites = 0, rows = 0, hits = 0;

  Run(Source s, Path path)
      : train(s.index(), s.dir() / "train" / "pages"), spell(s), input(s),
        facts(path), answer(facts.size()),
        index(spell.alphabet.size(), missing) {
    File<Result> raw(name(s, "one", "all"));
    File<Report> support(output(s) / "support" / (s.split + ".whole"));
    Id k = 0;
    for (auto &a : raw.view()) {
      if (!a.moves())
        continue;
      auto i = k++;
      auto &d = a.pair;
      auto &r = facts[i];
      auto &v = support[i];
      require(r.number == d.number && v.number == d.number,
              "Mismatched request");
      answer[i].number = d.number;
      if (allow(d, v) || (!r.visible.has(lead) && !r.shifted.has(lead)))
        continue;
      Id j = questions.size();
      auto prompt = input.prompt(d.number);
      questions.push_back(
          {d, prompt.prefix, input.exclude(d.number, train.pages)});
      auto add = [&](Id p, bool shifted) {
        auto x = train.text;
        tasks.push_back({{x[p], x[p - 1], x[p - 2]}, j, i, shifted});
      };
      if (r.visible.has(lead))
        add(d.p, false);
      if (r.shifted.has(lead) && d.h)
        add(d.p + d.h, true);
    }
    require(k == facts.size() && k == support.size(),
            "Wrong number of records");
    std::ranges::sort(tasks);
  }

  void group(std::span<const Task> batch) {
    auto key = batch.front().key;
    auto list = train.occurrences(key[0]);
    auto t = train.text;
    for (Id i = 1; i <= 2; ++i)
      list = Span(std::ranges::equal_range(list, key[i], {},
                                           [&](Id p) { return t[p - i]; }));
    sites += list.size();
    std::vector<Look> checks;
    std::vector<std::unordered_map<Id, std::vector<Id>>> left;
    for (auto &task : batch) {
      Anchor a(questions[task.request], t, task.shifted);
      auto &r = answer[task.result];
      Id &k = index.at(a.right());
      if (k == missing) {
        k = left.size();
        left.emplace_back();
      }
      left[k][a.left()].push_back(checks.size());
      checks.push_back({a, task.shifted ? &r.shifted : &r.visible, {}});
    }
    for (Id p : list) {
      for (Id b = p - 3; t[b]; --b) {
        ++rows;
        Id idx = index[t[b]];
        if (idx == missing || !spell.letter(t[b - 1]))
          continue;
        bool rare = false;
        for (Id v = 1; v <= limit && t[b - v]; ++v) {
          Id x = t[b - v];
          rare |= spell.special(x);
          if (!rare || !spell.letter(x))
            continue;
          auto &c = left[idx];
          auto at = c.find(t[b - v - 1]);
          if (at == c.end())
            continue;
          auto article = train.pages.at(p);
          hits += at->second.size();
          for (auto i : at->second)
            checks[i].enter(article, p, b, v);
        }
      }
    }
    for (auto &a : checks)
      index[a.a.right()] = missing;
    for (auto &task : batch) {
      auto &r = answer[task.result];
      auto &count = task.shifted ? r.shifted : r.visible;
      auto &f = facts[task.result];
      auto &a = task.shifted ? f.shifted : f.visible;
      require(
          count[back] == a[lead].pages && count[tied_back] == a[gap].pages &&
              count[back] <= count[ready] && count[ready] <= count[opportunity],
          "Disagreement between the two directions");
      if (!questions[task.request].d.h)
        r.shifted = count;
    }
  }

  void run(Path path) {
    Id groups = 0;
    size_t i = 0;
    while (i < tasks.size()) {
      size_t start = i++;
      while (i < tasks.size() && tasks[i].key == tasks[start].key)
        ++i;
      group(std::span(tasks).subspan(start, i - start));
      if (++groups % 5000 == 0)
        std::cerr << groups << " origins, " << sites << " sites, " << rows
                  << " right edges\n";
    }
    Binary file(path);
    for (auto &r : answer)
      file.add(r);
    file.close();
    std::cout << questions.size() << " exchanges, " << tasks.size()
              << " origins, " << groups << " distinct, " << sites << " sites, "
              << rows << " earlier edges, " << hits << " possible alignments\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, facts and output");
  Run({argv[1], argv[2]}, argv[3]).run(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
