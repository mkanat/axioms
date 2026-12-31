// Standalone replay from two strings and a list of training pairs. Spellings
// stay opaque, with one array element per token, including punctuation.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace {
using Symbol = char32_t;
using Text = std::u32string;
using View = std::u32string_view;
using Pair = std::pair<Text, Text>;
constexpr Symbol finish = 0, start = 1, outside = 2;
constexpr int span = 6;

struct Lexicon {
  std::map<std::string, Symbol> ids;
  std::vector<std::string> names{"[End]", "[Start]", "[Outside]"};

  Text read(std::string line, bool complete) {
    std::istringstream stream(line);
    Text row;
    while (stream >> line) {
      auto [it, fresh] = ids.try_emplace(line, names.size());
      if (fresh)
        names.push_back(line);
      row += it->second;
    }
    if (complete)
      row += finish;
    return row;
  }
  Pair pair(const std::string &line, bool training) {
    auto i = line.find('\t');
    if (i == line.npos || line.find('\t', i + 1) != line.npos)
      throw std::runtime_error("Expected two texts");
    return {read(line.substr(0, i), true), read(line.substr(i + 1), training)};
  }
  std::string show(View s) const {
    std::string out;
    for (auto x : s) {
      if (!out.empty())
        out += ' ';
      out += names.at(x);
    }
    return out;
  }
};

struct Rectangle {
  int a, b, n, m;
};
using Point = std::pair<int, int>;
using List = std::vector<Rectangle>;
using Partners = std::map<Text, std::pair<Text, int>>;

List match(View a, View b, const Partners &known) {
  // Each diagonal through a rectangle gives a sequence of Mass comparisons.
  // Inspect all runs of equal Masses, then try repeated changes only if none
  // matched. Work through pending rectangles in a stack.
  List pending{{0, 0, int(a.size()), int(b.size())}}, selected;
  while (!pending.empty()) {
    auto [i, j, n, m] = pending.back();
    pending.pop_back();
    if (!n || !m)
      continue;
    auto best = std::tuple(0, 0, 0, 0, 0, 0);
    Rectangle win{};
    auto check = [&](int x, int y, int w, int h, int support) {
      auto order = std::tuple(w + h, support, -std::abs(x - y), -x, -y, -w);
      if (order > best) {
        best = order;
        win = {i + x, j + y, w, h};
      }
    };
    for (int d = 1 - m; d < n; ++d) {
      int x = std::max(d, 0), y = x - d;
      while (x < n && y < m) {
        int k = 0;
        while (x + k < n && y + k < m && a[i + x + k] == b[j + y + k])
          ++k;
        if (k)
          check(x, y, k, k, 0);
        x += k + 1;
        y += k + 1;
      }
    }
    if (!win.n && !known.empty()) {
      for (int x = 0; x < n; ++x)
        for (int w = 1; w <= std::min(n - x, span); ++w) {
          auto p = known.find(Text(a.substr(i + x, w)));
          if (p == known.end())
            continue;
          const auto &[form, count] = p->second;
          int h = int(form.size());
          if (w == n && h == m)
            continue;
          for (int y = 0; y <= m - h; ++y)
            if (b.substr(j + y, h) == form)
              check(x, y, w, h, count);
        }
    }
    if (!win.n)
      continue;
    // Insert an internal boundary only for actual Mass agreement.
    if (std::get<1>(best))
      selected.push_back(win);
    else
      for (int z = 0; z < win.n; ++z)
        selected.push_back({win.a + z, win.b + z, 1, 1});
    pending.push_back({i, j, win.a - i, win.b - j});
    int u = win.a + win.n, v = win.b + win.m;
    pending.push_back({u, v, i + n - u, j + m - v});
  }
  std::ranges::sort(selected, {}, &Rectangle::a);
  return selected;
}

Point last_origin(View a, View b, const Partners &known) {
  auto found = match(a.substr(0, a.size() - 1), b, known);
  if (found.empty())
    return {0, 0};
  auto z = found.back();
  return {z.a + z.n, z.b + z.m};
}

List intervals(const Pair &row, const Partners &known) {
  auto &[a, b] = row;
  auto previous = Point{0, 0};
  List result;
  auto advance = [&](int x, int y) {
    auto [u, v] = previous;
    if (x > u && y > v) {
      result.push_back({u, v, x - u, y - v});
      previous = {x, y};
    }
  };
  View left(a.data(), a.size() - 1), right(b.data(), b.size() - 1);
  auto points = match(left, right, known);
  points.push_back({int(left.size()), int(right.size()), 1, 1});
  for (auto z : points) {
    advance(z.a, z.b);
    advance(z.a + z.n, z.b + z.m);
  }
  return result;
}

struct Site {
  View a, b;
  Rectangle z;
  int id;
};

struct Evidence {
  Partners known;
  std::map<Symbol, std::vector<Site>> by_first;
  std::array<int, 8> totals{};
  using Associations = std::map<Text, std::vector<std::pair<int, Text>>>;

  static Partners unique(Associations &all) {
    Partners result;
    for (auto &[form, possibilities] : all) {
      std::ranges::sort(possibilities, std::greater<>{});
      auto &[n, alternative] = possibilities.front();
      if (n >= 2 && (possibilities.size() == 1 || possibilities[1].first < n))
        result[form] = {alternative, n};
    }
    return result;
  }

  Partners gather(const std::vector<Pair> &corpus, const Partners &previous) {
    totals[0] = int(known.size());
    for (const auto &[x, entry] : known)
      totals[1] += !previous.contains(x) || previous.at(x).first != entry.first;
    int id = 0;
    std::map<Pair, int> count;
    for (const Pair &row : corpus) {
      std::set<Pair> distinct;
      for (auto r : intervals(row, known)) {
        auto [i, j, n, m] = r;
        View x = View(row.first).substr(i, n);
        View y = View(row.second).substr(j, m);
        ++totals[2];
        totals[5] += n;
        if (x == y) {
          ++totals[3];
          totals[6] += n;
        }
        if (std::max(n, m) > span) {
          ++totals[4];
          totals[7] += n;
          continue;
        }
        by_first[x.front()].push_back({row.first, row.second, r, id++});
        if (x.back() != y.back() && x.back() != finish && y.back() != finish)
          distinct.emplace(x, y);
      }
      for (const auto &change : distinct)
        ++count[change];
    }
    Associations forward, reverse;
    for (const auto &[xy, n] : count) {
      if (n < 2)
        continue;
      forward[xy.first].emplace_back(n, xy.second);
      reverse[xy.second].emplace_back(n, xy.first);
    }
    auto first = unique(forward), second = unique(reverse);
    std::erase_if(first, [&](const auto &link) {
      auto p = second.find(link.second.first);
      return p == second.end() || p->second.first != link.first;
    });
    return first;
  }
};

enum Window { target, source, joint, switch_after_one };
enum Policy { single, direct, strong };
using Offer = std::pair<int, View>;

struct Decision {
  Offer motion;
  int first = -1, support = 0, total = 0, depth = 0;
  bool tied = false;
};

Symbol at(View text, int index) {
  if (index == -1)
    return start;
  if (index < 0 || index >= int(text.size()))
    return outside;
  return text[index];
}

int depth(const Site &s, View a, View b, int x, int y, Window context) {
  int k = 0;
  for (int d = 0; d < span; ++d) {
    if (at(s.a, s.z.a + d) != at(a, x + d))
      return k;
    ++k;
    if (context != source) {
      if (at(s.b, s.z.b - d - 1) != at(b, y - d - 1))
        return k;
      ++k;
    }
    if (context != target) {
      if (at(s.a, s.z.a - d - 1) != at(a, x - d - 1))
        return k;
      ++k;
    }
  }
  return k;
}

using Outcomes = std::array<Decision, 3>;
Outcomes recount(const Evidence &e, View a, View b, int x, int y, Window c) {
  // Each site contributes once at its longest matching depth. Adding
  // successively shorter agreements supplies every eligible population.
  std::array<std::vector<const Site *>, 3 * span + 1> bucket;
  Outcomes answers{};
  auto eligible = e.by_first.find(a[x]);
  if (eligible == e.by_first.end())
    return answers;
  for (const auto &s : eligible->second) {
    auto [i, j, w, h] = s.z;
    if (s.a.substr(i, w) != a.substr(x, w))
      continue;
    int shared = std::min(h, int(b.size()) - y);
    if (b.substr(y, shared) != s.b.substr(j, shared))
      continue;
    bucket[depth(s, a, b, x, y, c)].push_back(&s);
  }
  std::map<Offer, std::pair<int, int>> totals;
  int n = 0;
  for (int d = 3 * span; d >= 1; --d) {
    if (bucket[d].empty())
      continue;
    for (auto p : bucket[d]) {
      Offer o{p->z.n, p->b.substr(p->z.b, p->z.m)};
      auto &[votes, first] = totals[o];
      if (votes == 0 || p->id < first)
        first = p->id;
      ++votes;
      ++n;
    }
    const auto &[motion, winner] =
        *std::ranges::max_element(totals, {}, [](const auto &z) {
          return std::pair(z.second.first, -z.second.second);
        });
    int count = std::ranges::count_if(
        totals, [&](const auto &z) { return z.second.first == winner.first; });
    Decision win{motion, winner.second, winner.first, n, d, count > 1};
    if (!answers[single].support)
      answers[single] = win;
    if (n >= 2 && !answers[direct].support)
      answers[direct] = win;
    if (winner.first >= 2 && count == 1) {
      answers[strong] = win;
      break;
    }
  }
  return answers;
}

#include "baselines.hpp"

struct Path {
  Text output, first_only, one_change;
  int x = -1, changes = 0, steps = 0, ties = 0, partial = 0, same = 0;
  std::string ledger;
};

struct Prompt {
  const std::array<Evidence, 3> &evidence;
  const Text &a, &prefix;
  int cap =
      prefix.empty() || prefix.size() == span ? int(a.size()) * span : span;
  // Share exact calls to recount between controls within this request only.
  std::map<std::tuple<int, Window, int, int, Text>, Outcomes> checked{};

  Path trace(Point anchor, int round, Policy policy, Window use = target) {
    auto [x, y] = anchor;
    Path result;
    Text available = prefix;
    while (int(result.output.size()) < cap && x < int(a.size())) {
      const int seen = int(available.size()) - y;
      if (seen < 0)
        throw std::logic_error("Invented visible positions");
      Window history =
          use == switch_after_one ? (result.steps ? source : target) : use;
      auto [p, fresh] =
          checked.try_emplace(std::tuple(round, history, x, y, available));
      if (fresh)
        p->second = recount(evidence[round], a, available, x, y, history);
      Decision v = p->second[policy];
      if (!v.support) {
        if (seen) {
          ++y;
          x = std::min(x + 1, int(a.size()) - 1);
          continue;
        }
        v.motion = {1, View(a).substr(x, 1)};
      }
      auto [take, proposal] = v.motion;
      int h = int(proposal.size());
      if (take < 1 || h < 1)
        throw std::logic_error("Empty step");
      if (h > seen) {
        if (result.x == -1)
          result.x = x;
        std::ostringstream entry;
        entry << x << ',' << y << ',' << seen << ',' << take << ',' << h << ','
              << v.first << ',' << v.support << ',' << v.total << ','
              << v.depth;
        if (result.steps++)
          result.ledger += ' ';
        result.ledger += entry.str();
        result.ties += v.tied;
        View base = View(a).substr(x, take);
        auto used = proposal.substr(seen, cap - result.output.size());
        if (base != proposal) {
          ++result.changes;
          int end = seen + int(used.size());
          result.partial += (seen != 0 || end < h);
          result.same += end <= take && base.substr(seen, used.size()) == used;
        }
        available += used;
        result.output += used;
        auto tail = [&] {
          return result.output + a.substr(x + take, cap - result.output.size());
        };
        if (result.steps == 1)
          result.first_only = tail();
        if (result.changes && result.one_change.empty())
          result.one_change = tail();
      }
      x += take;
      y += h;
    }
    if (result.one_change.empty())
      result.one_change = result.output;
    auto terminal = result.output.find(finish);
    if ((terminal == Text::npos && int(result.output.size()) < cap) ||
        (terminal != Text::npos && terminal + 1 != result.output.size()))
      throw std::logic_error("Incomplete reply or internal End");
    return result;
  }

  void verify(const Lexicon &v, std::optional<Baselines> &controls) {
    auto literal = last_origin(a, prefix, {});
    auto first = last_origin(a, prefix, evidence[1].known);
    auto final = last_origin(a, prefix, evidence[2].known);
    auto plain = trace(final, 2, direct);
    auto guarded = trace(final, 2, strong);
    int cut = int(prefix.size());
    int projected =
        std::min(int(a.size()) - 1, literal.first + cut - literal.second);
    auto copied = [&](int from) {
      return a.substr(std::min(from, int(a.size()) - 1), cap);
    };
    std::cout << cut << '\t' << projected << '\t' << final.first << '\t'
              << final.second << '\t' << plain.x << '\t' << plain.steps << '\t'
              << plain.changes;
    auto show = [&](View text) { std::cout << '\t' << v.show(text); };
    show(copied(cut));
    show(copied(projected));
    show(copied(plain.x));
    show(trace(literal, 0, direct).output);
    show(trace(first, 1, direct).output);
    show(trace(final, 2, direct, source).output);
    show(trace(final, 2, single).output);
    show(guarded.output);
    show(plain.first_only);
    show(plain.one_change);
    show(plain.output);
    show(copied(guarded.x));
    show(trace(literal, 0, strong).output);
    show(trace(first, 1, strong).output);
    show(trace(final, 0, strong).output);
    show(trace(literal, 2, strong).output);
    show(trace(final, 2, strong, source).output);
    show(trace(final, 2, strong, joint).output);
    show(trace(final, 2, strong, switch_after_one).output);
    show(guarded.first_only);
    show(guarded.one_change);
    std::cout << '\t' << guarded.x << '\t' << guarded.steps << '\t'
              << guarded.changes << '\t' << guarded.ledger << '\t' << plain.ties
              << '\t' << guarded.partial << '\t' << guarded.same;
    if (controls)
      controls->check(v, a, prefix, cap, projected, guarded.x);
    std::cout << '\n';
  }
};

// Diagnostic mode records only training evidence. At the beginning of the
// specified pass drop exactly one verified association, then recount normally.
struct Inspection {
  int pass;
  Text omit, partner, watch;
  std::map<const Symbol *, int> rows;

  Inspection(int argc, char **argv, Lexicon &v, const std::vector<Pair> &data)
      : pass(std::stoi(argv[3])), omit(v.read(argv[4], false)),
        partner(v.read(argv[5], false)) {
    if (pass < 0 || pass > 2)
      throw std::runtime_error(
          "Use 0 to keep all links, or drop on pass 1 or 2");
    for (int i = 6; i < argc; ++i)
      watch += v.read(argv[i], false);
    for (int i = 0; i < int(data.size()); ++i)
      rows[data[i].first.data()] = i;
  }

  void before(const Lexicon &v, int i, Partners &p) const {
    if (pass && i == pass) {
      if (p.at(omit).first != partner)
        throw std::runtime_error("Unexpected partner");
      p.erase(omit);
    }
    for (auto &[source, change] : p)
      std::cerr << "link\t" << i << '\t' << v.show(source) << '\t'
                << v.show(change.first) << '\t' << change.second << '\n';
  }

  void after(const Lexicon &v, int i, const Evidence &e) const {
    for (auto &[_, sites] : e.by_first)
      for (auto &s : sites) {
        auto [a, b, n, m] = s.z;
        auto x = s.a.substr(a, n), y = s.b.substr(b, m);
        if (x.find_first_of(watch) == x.npos &&
            y.find_first_of(watch) == y.npos)
          continue;
        std::cerr << "site\t" << i << '\t' << v.show(x) << '\t' << v.show(y)
                  << '\t' << s.id << '\t' << rows.at(s.a.data()) << '\t' << a
                  << '\t' << b << '\n';
      }
  }
};
} // namespace
