// One live opening. No saved proposals, target texts or outcome tables.
// Input supplies literal widths and the same marked One candidate used
// in the ordinary live trial. Reconstruct both tests from training.
#include "../../overlap/lookup.hpp"
#include "decide.hpp"
#include <iostream>
#include <sstream>

namespace {
using namespace shorter;

struct Live {
  literal::Training train;
  Span t;
  joint::Lookup search;
  Spellings names;
  Earlier earlier;
  Find find;
  fixed::Positions previous;
  explicit Live(Source source)
      : train(source.index(), source.dir() / "train" / "pages"), t(train.text),
        search(t, train.counts, train.positions), names(source),
        earlier(source), find{t, names, earlier},
        previous{train, earlier, names, {}} {}

  fixed::Record outside(const Request &q) const {
    auto &d = q.d;
    Id owner = train.pages.at(d.p), at = d.p + 1 + d.h;
    auto y = t.subspan(d.y, d.v);
    Id seed = previous.seed(y);
    fixed::Record facts{};
    auto count = [&](Span word, bool donor) {
      std::vector<Id> query(t.data() + at - 3, t.data() + at);
      query.insert(query.end(), word.begin(), word.end());
      Id last = missing;
      search.each(query, [&](Id start) {
        Id page = train.pages.at(start);
        if (page != owner) {
          if (page != last)
            ++facts.support[donor ? fixed::Y : fixed::X];
          if (donor && !facts.support[fixed::F] &&
              !previous.before(y, seed, start + 3))
            facts.support[fixed::F] = 1;
          last = page;
        }
        return true;
      });
    };
    count(y, true);
    if (facts.support[fixed::F])
      count(q.x(), false);
    return facts;
  }

  // Recover witnesses in the batch order. A second pass over the successful
  // sites alone is sufficient because all others contributed no recurrence.
  Evidence witnesses(const Request &q, Span sites, Test condition) const {
    auto &d = q.d;
    Anchor anchor(q, t, false);
    Evidence evidence;
    Count count;
    for (Id p : sites) {
      find.recurrent(p, p - 3, [&](Id z, Id v, Id h) {
        if (h != d.h || t[z - 1] != anchor.left() ||
            t[z + v] != anchor.right() ||
            std::ranges::equal(t.subspan(z, v), q.x()) ||
            std::ranges::equal(t.subspan(z, v), t.subspan(d.y, d.v)))
          return;
        Pair other = d;
        other.p = p;
        other.v = v;
        bool distance = p + 1 + h - z - v == anchor.distance();
        if ((condition == frame && moved(t, other) != moved(t, d)) ||
            (condition == gap && !distance) ||
            (condition == fit && (t[p + 1 + h + v] != anchor.after() ||
                                  (!distance && t[p - 3] != t[d.p - 3]))))
          return;
        count.add(t, train.pages.at(p), {p, z, v, h}, evidence);
      });
    }
    require(evidence.pages, "Missing agreement");
    return evidence;
  }

  std::vector<Id> extension(Mark m, Span x, Id n) const {
    auto prefix = t.subspan(m.p + 1, m.h);
    std::vector<Id> out(prefix.begin(), prefix.end());
    out.insert(out.end(), x.begin(), x.end());
    for (Id i = m.second() + m.v; out.size() < n && t[i]; ++i)
      out.push_back(t[i]);
    out.resize(n);
    return out;
  }

  void answer(Id kind, const Pair &d, Span prompt, Id literal, Id mode,
              const Evidence &proof, Id a, Id b, Id c) const {
    auto words = spell(moved(t, d), prompt);
    std::vector<Id> expanded;
    if (mode) {
      Id n = mode == 3 ? std::max<Id>(horizon, d.h + d.w + 3) : 12;
      auto x = prompt.subspan(d.x, d.w);
      expanded = extension({d.p, d.y, d.v, d.h}, x, n);
      require(std::equal(words.begin(), words.end(), expanded.begin()),
              "Initial placement changed");
      if (words == after(t, literal) ||
          expanded != extension(proof.first, x, n) ||
          (proof.varied() && expanded != extension(proof.second, x, n))) {
        std::cout << "0\n";
        return;
      }
    }
    std::cout << kind << ' ' << d.p << ' ' << d.x << ' ' << +d.w << ' ' << +d.h;
    for (Id w : words)
      std::cout << ' ' << w;
    std::cout << ' ' << a << ' ' << b << ' ' << c;
    for (Id i = horizon; i < expanded.size(); ++i)
      std::cout << ' ' << expanded[i];
    std::cout << '\n';
  }

  bool confirm(const Request &q, Id literal, Id mode) const {
    auto &d = q.d;
    Anchor a(q, t, false);
    Reverse counts{};
    Record r{};
    auto &m = counts.visible;
    Amounts last;
    last.fill(missing);
    auto y = t.subspan(d.y, d.v);
    std::vector<Id> sites;
    // Match U and the proposed D as one continuous interval. Every
    // possible earlier Z is counted, even on pages with no recurrence.
    search.each(t.subspan(d.p - 2, 3 + d.h), [&](Id start) {
      Id page = train.pages.at(start);
      if (q.blocked(page))
        return true;
      Id p = start + 2, k = p + 1 + d.h;
      auto hit = [&](Cell key) {
        if (last[key] != page) {
          ++m[key];
          last[key] = page;
        }
      };
      for (Id b = start - 1; t[b]; --b) {
        if (t[b] != a.right() || !names.letter(t[b - 1]))
          continue;
        bool rare = false;
        for (Id v = 1; v <= limit && t[b - v]; ++v) {
          rare |= names.special(t[b - v]);
          if (!rare || t[b - v - 1] != a.left() || !names.letter(t[b - v]))
            continue;
          auto z = t.subspan(b - v, v);
          if (std::ranges::equal(z, y) || std::ranges::equal(z, q.x()))
            continue;
          bool equal = k - b == a.distance();
          hit(ready);
          if (equal)
            hit(tied_gap);
          if (previous.found(k, y)) {
            hit(left_y);
            if (equal)
              hit(tied_y);
          }
          if (!previous.found(k, z))
            continue;
          if (mode && (sites.empty() || sites.back() != p))
            sites.push_back(p);
          hit(back);
          if (equal)
            hit(tied_back);
          if (t[k + v] == a.after() && (equal || t[p - 3] == t[d.p - 3]))
            r.visible.evidence[fit].pages = 1;
          Pair variant = d;
          variant.p = p;
          variant.v = v;
          if (moved(t, d) == moved(t, variant))
            r.visible.evidence[frame].pages = 1;
        }
      }
      return true;
    });
    if (!m[back])
      return false;
    auto facts = (r.visible.has(frame) || r.visible.has(fit)) ? outside(q)
                                                              : fixed::Record{};
    if (!Longer(r, facts, counts).take())
      return false;
    Evidence proof;
    if (mode) {
      Test condition = r.visible.has(frame) ? frame
                       : r.visible.has(fit) ? fit
                       : m[tied_back]       ? gap
                                            : lead;
      proof = witnesses(q, sites, condition);
    }
    answer(1, d, q.prefix, literal, mode, proof, m[back], m[ready], m[left_y]);
    return true;
  }

  bool propose(const Request &q, const Literal &one, const Literal &three,
               Id mode) const {
    Openings open;
    open.clear();
    for (Id i = 1; i <= q.prefix.size(); ++i)
      open.add(q.prefix.first(i), names);
    if (open.empty())
      return false;
    Prompt prompt{0, 0, Id(q.prefix.size()), q.prefix};
    std::vector<Ballot> candidates;
    std::vector<Pair> pairs;
    Id n = search.each(q.prefix.last(three.width), [&](Id first) {
      Id p = first + three.width - 1;
      if (q.blocked(train.pages.at(p)))
        return true;
      pairs.clear();
      find.pairs(prompt, open, three.width, p,
                 [&](const Pair &a) { pairs.push_back(a); });
      if (!pairs.empty()) {
        auto b = nomination(t, pairs, Filter::joined).ballot;
        if (b.moves())
          candidates.push_back(b);
      }
      return true;
    });
    require(n == three.n, "Missing Three witnesses");
    Proposal best{};
    for (auto &b : candidates) {
      Evidence support;
      Count count;
      for (auto &a : candidates) {
        auto &d = a.pair;
        if (aligned(b.pair, d) && b.key == a.key)
          count.add(t, train.pages.at(d.p), {d.p, d.y, d.v, d.h}, support);
      }
      if (support.pages > best.whole.pages)
        best = {b.pair, {}, support, 0, 0};
    }
    if (!best.whole.varied())
      return false;
    auto reply = spell(moved(t, best.d), q.prefix);
    if (!Shorter(one, three, best, prompt, after(t, one.whole), reply).take())
      return false;
    answer(2, best.d, q.prefix, one.whole, mode, best.whole, best.whole.pages,
           three.votes, three.n);
    return true;
  }

  void run(std::istream &input) const {
    Literal one{}, three{};
    Pair d{};
    Id w, v, h;
    Id mode = 0;
    if (input.peek() == '>') {
      input.get();
      input >> mode;
      require(mode == 3 || mode == 12, "Invalid requested agreement");
    }
    input >> one.width >> one.whole >> one.n >> three.width >> three.n >>
        three.votes;
    input >> d.p >> d.x >> d.y >> w >> v >> h;
    require(input.good() && one.count() && w <= limit && v <= limit &&
                h < horizon,
            "Malformed decision");
    d.w = w;
    d.v = v;
    d.h = h;
    std::vector<Id> excluded, prompt;
    for (Id i = 0; i < one.n; ++i) {
      Id p;
      input >> p;
      require(input.good() && p < t.size(), "Missing One witnesses");
      excluded.push_back(train.pages.at(p));
    }
    Id id;
    while (input >> id)
      prompt.push_back(id);
    require(
        input.eof() && prompt.size() >= one.width && three.width <= one.width &&
            std::ranges::is_sorted(excluded) &&
            std::ranges::all_of(
                prompt, [&](Id x) { return x && x < names.alphabet.size(); }),
        "Invalid prefix");
    Request q{d, prompt, std::move(excluded)};
    if (d.p) {
      require(d.p >= 4 && d.p + 1 + d.h + d.v < t.size() && d.y + d.v < d.p &&
                  w && v && d.x + w + one.width <= prompt.size(),
              "Invalid transfer");
      if (one.width > 3 && confirm(q, one.whole, mode))
        return;
    }
    if (three.width < one.width && three.count() &&
        propose(q, one, three, mode))
      return;
    std::cout << "0\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training root");
  Live study({argv[1], "live"});
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream input(line);
    study.run(input);
    std::cout << std::flush;
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
