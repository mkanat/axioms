// A selection by a longer ending has already been made. Collect evidence
// from every other article using either of two shorter origins.
#include "../find.hpp"
#include "shorter.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace shorter;

struct Check {
  Anchor anchor;
  Facts *out;
  std::array<Count, tests> history{};
  void consider(const Mark &m, Id page) {
    auto &a = anchor;
    auto &q = a.q;
    auto t = a.text;
    bool at = m.h == a.h;
    bool early = t[m.z - 1] == a.left() && t[m.z + m.v] == a.right();
    bool opposite = t[m.z - 1] == a.right() && t[m.z + m.v] == a.left();
    Id last = m.second() + m.v;
    bool next = t[last] == a.after();
    if ((!at && !(early && m.h == a.alternate())) ||
        (!early && !opposite && !next) || q.blocked(page))
      return;
    auto z = t.subspan(m.z, m.v);
    bool same = std::ranges::equal(z, t.subspan(q.d.y, q.d.v));
    bool actual = std::ranges::equal(z, q.x());
    auto add = [&](Test test) {
      history[test].add(t, page, m, out->evidence[test]);
    };
    if (!at) {
      if (!same && !actual)
        add(adjacent);
      return;
    }
    if (early && !same && !actual)
      add(place);
    for (Id i = 1; i <= a.h; ++i)
      if (t[m.p + i] != t[a.p + i])
        return;
    bool tail = true;
    for (Id i = 0; i + q.d.h + q.d.w < horizon; ++i) {
      if (t[a.end + i] != t[last + i]) {
        tail = false;
        break;
      }
      if (!t[last + i])
        break;
    }
    if (actual || same) {
      if (early) {
        add(same ? original : recipient);
        if (same && tail)
          add(original_frame);
      }
      return;
    }
    if (!early) {
      if (opposite)
        add(reversed);
      if (next) {
        add(loose_edge);
        if (tail)
          add(loose_frame);
      }
      return;
    }
    add(lead);
    if (tail)
      add(frame);
    bool equal_gap = m.second() - (m.z + m.v) == a.distance();
    bool fourth = t[m.p - 3] == t[a.p - 3];
    if (equal_gap)
      add(gap);
    if (fourth)
      add(longer);
    if (next) {
      add(edge);
      if (equal_gap || fourth)
        add(fit);
    }
  }
};

using Triple = std::array<Id, 3>;
struct Task {
  Triple key;
  Id request;
  bool shifted;
  auto operator<=>(const Task &) const = default;
};
struct Run {
  literal::Training train;
  Earlier links;
  Spellings words;
  Find find;
  Open questions;
  std::vector<Request> requests;
  std::vector<Task> tasks;
  Wide visited = 0, recurrences = 0, groups = 0, independent = 0;

  explicit Run(Source s)
      : train(s.index(), s.dir() / "train" / "pages"), links(s), words(s),
        find{train.text, words, links}, questions(s) {}

  void load(Source s) {
    File<Result> records(name(s, "one", "all"));
    for (auto &a : records.view()) {
      if (!a.moves())
        continue;
      auto d = a.pair;
      auto q = questions.prompt(d.number);
      auto &l = questions.one[d.number];
      auto excluded = questions.exclude(d.number, train.pages);
      require(l.n == a.n && d.x + d.w + l.width <= q.cut &&
                  std::ranges::binary_search(questions.full(d.number), d.p) &&
                  spell(moved(train.text, d), q.prefix) == a.chosen,
              "Unmatched transfer");
      Id i = requests.size();
      requests.push_back({d, q.prefix, std::move(excluded)});
      auto push = [&](Id p, bool shifted) {
        auto t = train.text;
        tasks.push_back({{t[p], t[p - 1], t[p - 2]}, i, shifted});
      };
      if (l.width > 3)
        push(d.p, false);
      if (d.h)
        push(d.p + d.h, true);
    }
    std::ranges::sort(tasks);
  }

  Span postings(Triple key) const {
    auto seq = train.occurrences(key[0]);
    for (Id i = 1; i < 3; ++i)
      seq = Span(std::ranges::equal_range(
          seq, key[i], {}, [&](Id p) { return train.text[p - i]; }));
    return seq;
  }

  static Wide pair(Id x, Id y) { return (Wide(x) << 32) | y; }
  void sweep(std::span<const Task> batch, Record *output) {
    auto seq = postings(batch.front().key);
    require(!seq.empty(), "Selected origin missing");
    visited += seq.size();
    independent += seq.size() * batch.size();
    ++groups;
    std::vector<Check> checks;
    checks.reserve(batch.size());
    std::unordered_map<Wide, std::vector<Id>> sides, following;
    for (auto &t : batch) {
      Anchor a(requests[t.request], train.text, t.shifted);
      auto &r = output[t.request];
      Facts &f = t.shifted ? r.shifted : r.visible;
      f.sites = seq.size();
      Id i = checks.size();
      checks.push_back({a, &f});
      if (batch.size() > 3) {
        sides[pair(a.left(), a.right())].push_back(i);
        following[pair(a.h, a.after())].push_back(i);
      }
    }
    for (Id p : seq) {
      // At least one intervening position before p-2, since the
      // original X cannot be touching this shortened origin.
      find.recurrent(p, p - 3, [&](Id z, Id v, Id h) {
        ++recurrences;
        Mark m{p, z, v, h};
        auto page = train.pages.at(p);
        if (checks.size() <= 3) {
          for (auto &c : checks)
            c.consider(m, page);
          return;
        }
        auto left = train.text[z - 1], right = train.text[z + v];
        auto visit = [&](Wide k) {
          auto at = sides.find(k);
          if (at != sides.end())
            for (Id i : at->second)
              checks[i].consider(m, page);
        };
        visit(pair(left, right));
        if (left != right)
          visit(pair(right, left));
        auto at = following.find(pair(h, train.text[p + 1 + h + v]));
        if (at != following.end()) {
          for (Id i : at->second) {
            auto &a = checks[i].anchor;
            if ((a.left() == left && a.right() == right) ||
                (a.left() == right && a.right() == left))
              continue;
            checks[i].consider(m, page);
          }
        }
      });
    }
  }

  void write(Path dest) {
    literal::Map<Record> records(dest, true, requests.size());
    for (Id i = 0; i < requests.size(); ++i)
      records.base[i].number = requests[i].d.number;
    for (size_t i = 0; i < tasks.size();) {
      size_t start = i++;
      while (i < tasks.size() && tasks[i].key == tasks[start].key)
        ++i;
      sweep(std::span(tasks).subspan(start, i - start), records.base);
      if (groups % 50000 == 0)
        std::cerr << groups << " groups, " << visited << " sites\n";
    }
    for (Id i = 0; i < requests.size(); ++i)
      if (!requests[i].d.h)
        records.base[i].shifted = records.base[i].visible;
    records.flush();
    std::cout << requests.size() << " transfers, " << tasks.size()
              << " origins, " << groups << " distinct, " << visited
              << " sites of " << independent << " before sharing, "
              << recurrences << " repeated Collections\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, split and output path");
  Source s{argv[1], argv[2]};
  Run run(s);
  run.load(s);
  run.write(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
