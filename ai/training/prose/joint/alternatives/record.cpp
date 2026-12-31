// Test written answers against other articles, strictly after filing.
// Equal context keys always require direct comparison of visible Masses.
#include "table.hpp"
#include <iostream>
#include <map>
#include <unordered_map>

namespace {
using namespace alternatives;
using gap_scoring::Adjustments;
constexpr uint64_t scale = 11400714819323198485ULL;
struct Key {
  uint64_t hash;
  Id at, width;
};
struct Index {
  size_t operator()(Key k) const { return k.hash; }
};
struct Equal {
  Span text;
  bool operator()(Key a, Key b) const {
    return a.hash == b.hash && a.width == b.width &&
           std::ranges::equal(text.subspan(a.at - a.width, a.width),
                              text.subspan(b.at - b.width, b.width));
  }
};
struct Witness {
  Id row, at, next = 0;
};
struct Request {
  Id row, at, next;
  Reply old, proposed;
};
struct Group {
  Id requests = 0, first = 0, last = 0;
};

// Witnesses come in article and text order. Even if one article contributes
// several replies, it can contribute at most once to a particular reply.
struct Pages {
  std::vector<Id> pages;
  Id first = 0, second = 0;
  void add(Id p, Id w) {
    if (!pages.empty() && p == pages.back())
      return;
    if (!first)
      first = w;
    else if (!second)
      second = w;
    pages.push_back(p);
  }
  Id outside(Id p) const {
    return pages.size() - std::ranges::binary_search(pages, p);
  }
  Id earliest(Id p) const {
    return pages.empty() || pages.front() != p ? first : second;
  }
};
struct Matches {
  Pages all;
  std::map<Reply, Pages> by_answer;
  std::unordered_map<Id, Id> unique;
  void add(Id page, Id w, Reply reply) {
    all.add(page, w);
    by_answer[reply].add(page, w);
  }
  void finish() {
    for (auto &[_, y] : by_answer)
      if (y.pages.size() == 1)
        ++unique[y.pages.front()];
  }
  Id available(Id page) const {
    auto it = unique.find(page);
    return by_answer.size() - (it == unique.end() ? 0 : it->second);
  }
  const Pages &for_reply(Reply key) const {
    static const Pages empty;
    auto it = by_answer.find(key);
    return it == by_answer.end() ? empty : it->second;
  }
};

class Survey {
  const bool five, whole;
  Text held;
  File<Id> pages, overlap;
  File<uint8_t> alpha;
  Span text;
  std::unordered_map<Key, Id, Index, Equal> directory;
  std::vector<Group> groups;
  std::vector<Request> cuts;
  std::vector<Witness> sites;
  std::vector<Row> reports;

  bool clear(Id r) const { return !overlap[2 * r] && !overlap[2 * r + 1]; }
  bool real(Id end, Id at) const { return !whole || end - at >= 6; }
  Reply trim(Reply r) const {
    if (!whole)
      std::fill(r.begin() + 1, r.end(), 0);
    return r;
  }
  Reply truth(Id at) const {
    return whole ? after(text, at - 1) : Reply{text[at]};
  }
  bool alphabet(Reply r) const {
    return std::ranges::all_of(Span(r).first(whole ? 6 : 1), [&](Id x) {
      return x && x != missing && alpha[x];
    });
  }
  Id number(Id k) const { return k ? sites[k].at - sites[k].row - 2 : 0; }

  template <class Callback> void walk(Callback action) const {
    for (Id r = 0; r < held.rows(); ++r) {
      Id first = held.starts[r], end = held.starts[r + 1] - 1;
      uint64_t hash = 0;
      for (Id at = first + 1; at <= end; ++at) {
        Id cut = at - first;
        if (five) {
          if (cut >= 5) {
            hash = 0;
            for (Id x : text.subspan(at - 5, 5))
              hash = (hash + x) * scale;
          }
        } else
          hash = (hash + text[at - 1]) * scale;
        action(r, Key{hash, at, five ? std::min(cut, 5u) : cut}, real(end, at));
      }
    }
  }
  void ask(Source s, const Path &ledger, const Path &fallback) {
    Adjustments submitted(ledger), strong(fallback);
    File<Id> source(s.index() / "text");
    File<Literal> literal(s.table("literal", "one"));
    require(literal.size() == held.tokens(), "Wrong set of literal decisions");
    Id initial_page = missing, missed = missing;
    walk([&](Id r, Key k, bool ready) {
      Id i = k.at - r - 3;
      Id high = strong.at, start = submitted.at;
      Reply alt = strong.reuse(i, {}), offer = submitted.reuse(i, {});
      if (submitted.at == start || (five && k.width < 5))
        return;
      Reply baseline =
          high == strong.at ? literal[i].answer(source.view(), !whole) : alt;
      baseline = trim(baseline);
      offer = trim(offer);
      if (offer == baseline)
        return;
      Id page = pages[r], flags = 0;
      if (initial_page != page) {
        flags |= initial;
        initial_page = page;
      }
      if (!ready)
        return;
      Reply answer = truth(k.at);
      if (literal[i].width < k.width)
        flags |= novel;
      if (alphabet(baseline) && alphabet(offer) && alphabet(answer))
        flags |= letters;
      if (baseline == answer)
        flags |= old_hit;
      if (offer == answer)
        flags |= new_hit;
      if (clear(r))
        flags |= clean;
      if (!(flags & (old_hit | new_hit)) && missed != page) {
        flags |= first_miss;
        missed = page;
      }
      auto [it, inserted] = directory.try_emplace(k, groups.size());
      if (inserted)
        groups.emplace_back();
      auto &g = groups[it->second];
      if (!five && g.requests) {
        auto &prior = cuts[g.requests];
        require(prior.old == baseline && prior.proposed == offer,
                "Different choices after the identical entire opening");
      }
      cuts.push_back({r, k.at, g.requests, baseline, offer});
      reports.push_back({{i, page, flags}, {}});
      g.requests = cuts.size() - 1;
    });
    submitted.done();
    strong.done();
  }
  void gather() {
    walk([&](Id r, Key k, bool ready) {
      if (!ready || (five && k.width < 5))
        return;
      auto it = directory.find(k);
      if (it == directory.end())
        return;
      auto &g = groups[it->second];
      Id w = sites.size();
      sites.push_back({r, k.at});
      if (g.last)
        sites[g.last].next = w;
      else
        g.first = w;
      g.last = w;
    });
    require(five || sites.size() == cuts.size(),
            "A complete opening did not receive the same change elsewhere");
    directory.clear();
    directory.rehash(0);
  }

  // A matched five and the displaced control must not share any of
  // their visible five and next six positions.
  Id control(const Witness &w) const {
    Id left = held.starts[w.row], right = held.starts[w.row + 1] - 1;
    for (Id d = 11; d <= 32; ++d)
      for (Id at : {w.at - d, w.at + d}) {
        if (at < left + 5 || at > right || !real(right, at) ||
            text[at - 1] != text[w.at - 1])
          continue;
        if (!std::ranges::equal(text.subspan(at - 5, 5),
                                text.subspan(w.at - 5, 5)))
          return at;
      }
    return 0;
  }
  void support(Id j, const Matches &other, bool screen) {
    auto &row = reports[j];
    auto &c = cuts[j];
    Id page = pages[c.row];
    if (screen && !(row.record.flags & clean))
      return;
    Id site = other.all.earliest(page);
    if (!site)
      return;
    auto &s = screen ? row.record.clear : row.record.all;
    auto &e = row.extra[Id(screen)];
    auto actual = truth(c.at);
    auto &a = other.for_reply(c.old);
    auto &b = other.for_reply(c.proposed);
    s.pages = other.all.outside(page);
    s.answers = other.available(page);
    s.author = other.for_reply(actual).outside(page);
    s.before = a.outside(page);
    s.after = b.outside(page);
    s.first = number(site);
    s.first_old = number(a.earliest(page));
    s.first_new = number(b.earliest(page));
    auto &w = sites[site];
    require(s.pages && s.answers && pages[w.row] != page &&
                (!screen || clear(w.row)),
            "Invalid second witness");
    if (!five)
      return;
    if (Id at = control(w)) {
      s.nearby = at - w.row - 2;
      e = {truth(w.at) == actual, truth(at) == actual, truth(at) == c.old,
           truth(at) == c.proposed};
    }
  }
  void measure() {
    for (auto &g : groups) {
      require(g.first && g.last, "No author for recorded changes");
      if (pages[sites[g.first].row] == pages[sites[g.last].row])
        continue;
      for (bool screen : {false, true}) {
        Matches other;
        for (Id w = g.first; w; w = sites[w].next) {
          auto &q = sites[w];
          if (!screen || clear(q.row))
            other.add(pages[q.row], w, truth(q.at));
        }
        if (other.all.pages.size() < 2)
          continue;
        other.finish();
        for (Id j = g.requests; j; j = cuts[j].next)
          support(j, other, screen);
      }
    }
  }

public:
  Survey(Source s, bool last_five, bool six, const Path &ledger,
         const Path &fallback)
      : five(last_five), whole(six), held(s.target()),
        pages(s.target() / "pages"), overlap(s.table("overlap", "rows")),
        alpha(s.target() / "letters"), text(held.words.view()),
        directory(0, Index{}, Equal{text}) {
    require(pages.size() == held.rows() && overlap.size() == 2 * pages.size(),
            "Incompatible articles");
    cuts.emplace_back();
    reports.emplace_back();
    sites.emplace_back();
    ask(s, ledger, fallback);
    gather();
    measure();
  }
  void output(const Path &work) const {
    std::string name =
        (five ? "five." : "whole.") + std::string(whole ? "6" : "1");
    std::cout << name << ' ' << groups.size() << " contexts, "
              << cuts.size() - 1 << " changes, " << sites.size() - 1
              << " occurrences\n"
              << std::flush;
    Binary rows(work / name);
    Table all, screen;
    for (size_t j = 1; j < reports.size(); ++j) {
      auto &v = reports[j];
      auto &r = v.record;
      rows.add(r);
      all.observe(r, r.all, v.extra[0]);
      if (r.flags & clean)
        screen.observe(r, r.clear, v.extra[1]);
    }
    rows.close();
    std::ofstream out(work / (name + ".tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "scope\tgroup\tcomparison\tn\tpages\tbefore\tafter\tgain\tloss\tup\t"
           "down\n";
    all.show(out, "all");
    screen.show(out, "clear");
    out.close();
  }
};
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 5 || argc == 6,
                 "Expected base split ledgers output [blank]");
  prose::Source s{argv[1], argv[2]};
  for (bool whole : {false, true}) {
    auto ledger = prose::Path(argv[3]) / (s.split + (whole ? ".six" : ".next"));
    auto fallback =
        argc == 6 ? prose::Path(argv[5])
                  : s.table("literal", whole ? "strong_six" : "strong_next");
    for (bool five : {true, false})
      Survey(s, five, whole, ledger, fallback).output(argv[4]);
  }
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
