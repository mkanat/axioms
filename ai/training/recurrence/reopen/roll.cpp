// Append only the writer's own output, with no access to held-out answers.
// Use the original alignment and election routines. Verify every intermediate
// reply independently by sending its prefix through all three original writers.
#include "../choose.hpp"
#include <iostream>
#include <map>
#include <set>

enum Arm { Whole, Prefer, Column, Step, Raw, Near };
constexpr Id budget = 36;

struct Suffix {
  const Corpus &c;
  Text p;
  std::set<std::tuple<Id, Id, Id>> sorted;
  std::map<std::pair<Id, Id>, Ballot> votes;

  Suffix(const Corpus &c, const std::string &index)
      : c(c), p(read<Id>(index + "/positions")) {}

  bool supported(Id lo, Id hi) const {
    Id a = 0, b = 0, distinct = 0;
    for (Id i = lo; i < hi; ++i) {
      Id r = std::upper_bound(c.starts.begin(), c.starts.end(), p[i]) -
             c.starts.begin();
      if (r == a || r == b)
        continue;
      if (++distinct == 3)
        return true;
      a = b;
      b = r;
    }
    return false;
  }

  Proposal following(Id pos) const {
    Proposal reply{};
    for (Id &x : reply)
      if (!(x = c.text[++pos]))
        break;
    return reply;
  }

  Proposal get(Line prefix, bool one, Id &width) {
    Id x = prefix.back();
    width = 0;
    if (x + 1 >= c.bounds.size())
      return {};
    Id lo = c.bounds[x], hi = c.bounds[x + 1];
    if (!supported(lo, hi))
      return {};
    width = 1;
    while (width < prefix.size()) {
      auto earlier = [&](Id end) { return c.text[end - width]; };
      if (width >= 3 && sorted.emplace(lo, hi, width).second)
        std::ranges::sort(p.begin() + lo, p.begin() + hi, {}, earlier);
      auto match = std::ranges::equal_range(p.begin() + lo, p.begin() + hi,
                                            prefix[prefix.size() - 1 - width],
                                            {}, earlier);
      Id a = match.begin() - p.begin(), b = match.end() - p.begin();
      if (!supported(a, b))
        break;
      lo = a;
      hi = b;
      ++width;
    }
    auto &t = votes[{lo, hi}];
    auto &winner = one ? t.column : t.whole;
    if (!winner.count) {
      std::unordered_map<Proposal, Choice, ProposalHash> counts;
      for (Id i = lo; i < hi; ++i) {
        Id pos = p[i];
        auto &v = counts[one ? Proposal{c.text[pos + 1]} : following(pos)];
        if (!v.count++ || pos < v.first)
          v.first = pos;
      }
      winner = mode(counts);
    }
    return following(winner.first);
  }
};

struct Writer {
  Corpus c;
  Matrix m;
  Suffix suffix;
  std::map<Alignment, Tally> memory;

  Writer(const std::string &index, const std::string &data,
         const std::string &prompts)
      : c(index, data), m(data), suffix(c, index) {
    auto unknown = read<uint8_t>(prompts + ".extra", true);
    c.characters.insert(c.characters.end(), unknown.begin(), unknown.end());
    if (!std::ranges::is_sorted(m.groups, {}, &Group::fixed))
      throw std::runtime_error("Unsorted frames");
  }

  Match align(Line p) const {
    Match best;
    if (!c.letters(p.front()))
      return best;
    bool rare = false;
    Id n = p.size();
    for (Id w = 1; w <= max_width && w + 5 <= n; ++w) {
      Id x = p[w - 1];
      if (!c.letters(x))
        continue;
      rare |= x + 1 >= c.bounds.size() || c.count(x) < 100000;
      if (!rare)
        continue;
      Key k = {p[w], p[w + 1], p[n - 3], p[n - 2], p[n - 1]};
      auto it = std::ranges::lower_bound(m.groups, k, {}, &Group::fixed);
      if (it == m.groups.end() || it->fixed != k)
        continue;
      Match a = extend(c, m, p, w, it - m.groups.begin());
      if (a.strength() > best.strength())
        best = a;
    }
    return best;
  }

  Id nearest(Line p, const Alignment &a, Id width) const {
    auto members = m.members(a.frame);
    Id minimum = UINT32_MAX;
    Text keep;
    for (Id i = 0; i < members.size(); ++i) {
      Line q = members[i].before(c);
      if (!a.admits(q))
        continue;
      Id n = std::min(p.size(), q.size()), b = 0, d = 0;
      while (b < n && p[b] == q[b])
        ++b;
      while (b + d < n && p[p.size() - 1 - d] == q[q.size() - 1 - d])
        ++d;
      Id gap = std::max(p.size(), q.size()) - b - d;
      if (gap < minimum) {
        minimum = gap;
        keep.clear();
      }
      if (gap == minimum)
        keep.push_back(m.groups[a.frame].offset + i);
    }
    return choose(c, m, keep, width).whole.first;
  }

  void write(Id row, Text p, Arm arm, std::ostream &out) {
    bool one = arm == Column || arm == Step;
    auto stop = p.size() + budget;
    while (p.size() < stop) {
      Id width, offset = horizon;
      Proposal reply = suffix.get(p, one, width);
      Match a;
      if (arm != Whole && arm != Column)
        a = align(p);
      if (a.width) {
        Alignment key(a, p);
        Id site = UINT32_MAX;
        if (arm == Near || arm == Raw) {
          site =
              nearest(Line(p).subspan(a.width), key, arm == Raw ? 0 : a.width);
        } else {
          auto [it, fresh] = memory.try_emplace(key);
          if (fresh)
            it->second = decide(c, m, key);
          auto t = it->second.moved;
          if (t.whole.count >= 2 && m.sites[t.whole.first].step < horizon)
            site = one ? t.column.first : t.whole.first;
        }
        if (site != UINT32_MAX) {
          auto s = m.sites.at(site);
          reply = expand(c, s, arm == Raw ? 0 : a.width);
          if (arm != Raw)
            offset = s.step;
        }
      }
      out << row << ' ' << p.size() << ' ' << arm << ' ' << width << ' '
          << offset;
      if (!width && !a.width) {
        out << '\n';
        return;
      }
      for (Id x : reply) {
        if (x >= slot)
          x = p.at(x - slot);
        out << ' ' << x;
        if (!x) {
          out << '\n';
          return;
        }
        p.push_back(x);
        if (one)
          break;
      }
      out << '\n';
    }
  }
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected training index, recurrence and prompts");
  std::string name = argv[3];
  Writer writer(argv[1], argv[2], name);
  std::ifstream in(name + ".prompts");
  std::ofstream out(name + ".trace");
  Id row, q, n = 0;
  while (in >> row >> q) {
    Text p(q);
    for (auto &x : p)
      if (!(in >> x) || !x || x >= writer.c.characters.size())
        throw std::runtime_error("Invalid visible Mass");
    for (auto arm : {Whole, Prefer, Column, Step, Raw, Near})
      writer.write(row, p, arm, out);
    if (++n % 512 == 0)
      std::cerr << n << " prompts\n";
  }
  out.close();
  if (!in.eof() || !out)
    throw std::runtime_error("Incomplete input or output");
}
