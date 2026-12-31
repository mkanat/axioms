// Independent replay from the case-folded token stream. Use the frame ledger
// only to recover ordinal numbers and check support. Never read its site list.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <set>
#include <span>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {
using Word = uint32_t;
using Words = std::span<const Word>;
using Pair = std::array<Word, 2>;
using Triple = std::array<Word, 3>;
using Spelling = std::array<Word, 5>;
constexpr unsigned missing = UINT32_MAX;

void require(bool condition, const std::string &message) {
  if (!condition)
    throw std::runtime_error(message);
}

template <class T> std::vector<T> file(const std::string &name) {
  std::ifstream in(name, std::ios::binary | std::ios::ate);
  std::streamoff bytes = in.tellg();
  require(bytes > 0 && bytes % sizeof(T) == 0, name);
  std::vector<T> values(bytes / sizeof(T));
  in.seekg(0);
  require(bool(in.read(reinterpret_cast<char *>(values.data()), bytes)), name);
  return values;
}

struct Leads {
  std::vector<Word> tokens, start, freq;
  std::vector<uint8_t> alpha;
  Leads(const std::string &path, const std::string &split)
      : tokens(file<Word>(path)), alpha(file<uint8_t>(split + ".letters")) {
    require(tokens.size() >= 3 && !tokens[0] && !tokens[1] && !tokens.back(),
            "Missing boundaries");
    freq.resize(alpha.size());
    start.push_back(2);
    for (unsigned i = 2; i < tokens.size(); i++) {
      if (auto t = tokens[i])
        freq.at(t)++;
      else
        start.push_back(i + 1);
    }
  }
  Words line(unsigned row) const {
    return Words(tokens).subspan(start[row], start[row + 1] - start[row] - 1);
  }
  bool allowed(Words p, unsigned w) const {
    // Both edges have letters. At least one letter Mass is rare.
    return w + 5 <= p.size() && alpha.at(p[0]) && alpha.at(p[w - 1]) &&
           std::ranges::any_of(p.first(w), [&](Word x) {
             return alpha.at(x) && freq.at(x) < 100000;
           });
  }
};
struct Query {
  unsigned row, q, w, h, old, b, c, fresh, winner, votes;
  std::vector<Word> text;
  Words before(bool shifted) const {
    return Words(text).first(q + (shifted ? h : 0));
  }
};

struct Site {
  unsigned row, q, w, h;
  Words gap(const Leads &t) const { return t.line(row).subspan(w, q - w); }
};

struct Support {
  unsigned n = 0;
  std::set<unsigned> pages;
  std::set<Spelling> types;
  void add(const Leads &t, Site s) {
    n++;
    if (pages.size() < 3)
      pages.insert(s.row);
    if (types.size() < 3) {
      Spelling x{};
      std::copy_n(t.line(s.row).begin(), s.w, x.begin());
      types.insert(x);
    }
  }
  bool enough() const { return pages.size() == 3 && types.size() == 3; }
};

struct Frame {
  unsigned id = missing, start = 0, size = 0, positive = 0;
  std::vector<Site> sites;
};

struct Hash {
  template <typename T> size_t operator()(const T &word) const {
    size_t h = 0;
    for (auto x : word)
      h = 65537 * h + x;
    return h;
  }
};
using Suffixes = std::unordered_map<Triple, Frame, Hash>;
using Frames = std::unordered_map<Pair, Suffixes, Hash>;
Triple last(Words p) { return {p[p.size() - 3], p[p.size() - 2], p.back()}; }
Frame &at(Frames &inventory, Words p, unsigned w) {
  return inventory[{p[w], p[w + 1]}][last(p)];
}

std::vector<Query> requests(const Leads &t, Frames &inventory,
                            const std::string &path) {
  std::ifstream in(path);
  require(bool(in), path);
  std::vector<Query> result;
  Query r;
  while (in >> r.row) {
    in >> r.q >> r.w >> r.h >> r.old >> r.b >> r.c >> r.fresh >> r.winner >>
        r.votes;
    require(in && r.q >= r.w + 5 && r.w >= 1 && r.w <= 5 && r.h <= 5,
            "Bad query");
    r.text.resize(r.q + r.h + r.w);
    for (auto &x : r.text)
      in >> x;
    require(in && t.allowed(r.before(false), r.w) &&
                std::ranges::equal(Words(r.text).last(r.w),
                                   Words(r.text).first(r.w)),
            "Bad return");
    // Include rejected alternatives and candidates with no registered frame.
    for (unsigned w = 1; w <= 5; w++)
      if (t.allowed(r.before(false), w))
        at(inventory, r.before(false), w);
    at(inventory, r.before(true), r.w);
    result.push_back(r);
  }
  require(in.eof(), "Incomplete query");
  return result;
}

void scan(Frames &inventory, const Leads &t, const std::string &keys) {
  unsigned id = 0;
  std::ifstream in(keys);
  Pair b;
  Triple c;
  unsigned start, n, m;
  while (in >> b[0] >> b[1] >> c[0] >> c[1] >> c[2] >> start >> n >> m) {
    if (inventory.contains(b) && inventory.at(b).contains(c)) {
      auto &f = inventory.at(b).at(c);
      f = {id, start, n, m, {}};
    }
    id++;
  }
  require(in.eof(), "Bad frame file");
  for (unsigned r = 0; r + 1 < t.start.size(); r++) {
    auto line = t.line(r);
    std::vector<std::pair<unsigned, Suffixes *>> tables;
    for (unsigned w = 1; w <= 5; w++)
      if (t.allowed(line, w)) {
        auto p = inventory.find({line[w], line[w + 1]});
        if (p != inventory.end())
          tables.emplace_back(w, &p->second);
      }
    if (tables.empty())
      continue;
    for (unsigned q = 6; q <= line.size(); q++) {
      auto k = last(line.first(q));
      for (auto [w, options] : tables) {
        if (w + 5 > q)
          continue;
        auto f = options->find(k);
        if (f == options->end())
          continue;
        // Search complete returns, including those that cross position six.
        auto end = std::min<size_t>(q + 5 + w, line.size());
        auto part = line.subspan(q, end - q);
        auto match = std::ranges::search(part, line.first(w));
        unsigned h = match.empty() ? 6 : match.begin() - part.begin();
        f->second.sites.push_back({r, q, w, h});
      }
    }
  }
  size_t kept = 0, rejected = 0, total = 0;
  for (auto &[_, keys] : inventory)
    for (auto &[key, f] : keys) {
      Support s;
      for (auto trial : f.sites)
        if (trial.h < 6)
          s.add(t, trial);
      require(s.enough() == (f.id != missing), "Missing or inadmissible frame");
      if (s.enough()) {
        kept++;
        require(s.n == f.positive && f.sites.size() == f.size,
                "Wrong support count");
      } else
        rejected++;
      total += f.sites.size();
    }
  std::cout << "Base frames supported " << kept << " insufficient " << rejected
            << " training sites " << total << "\n";
}
struct Rule {
  Frame *frame = nullptr;
  unsigned w = 0, b = 0, c = 0, weight = 0;
  auto rank() const { return std::tuple(b + c, c, weight, 5 - w); }
  bool accepts(const Leads &t, Words prompt, Site s) const {
    auto u = prompt.subspan(w), v = s.gap(t);
    return v.size() >= b + c && std::ranges::equal(u.first(b), v.first(b)) &&
           std::ranges::equal(u.last(c), v.last(c));
  }
};

Rule select(const Leads &t, Frames &inventory, const Query &r, bool shifted) {
  Rule best{};
  auto p = r.before(shifted);
  for (unsigned w = 1; w <= 5; w++) {
    if ((shifted && w != r.w) || !t.allowed(p, w))
      continue;
    auto &f = at(inventory, p, w);
    if (f.id == missing)
      continue;
    auto u = p.subspan(w);
    std::map<Pair, Support> eligible;
    for (auto s : f.sites) {
      if (s.h > 0 && (shifted || s.h == 6))
        continue;
      auto v = s.gap(t);
      size_t n = std::min(u.size(), v.size());
      auto left =
          std::mismatch(u.begin(), u.begin() + n, v.begin()).first - u.begin();
      auto right = std::mismatch(u.rbegin(), u.rbegin() + n, v.rbegin()).first -
                   u.rbegin();
      for (unsigned i = 2; i <= 12 && i <= left; i++)
        for (unsigned j = 3; j <= 12 && j <= right && i + j <= n; j++)
          eligible[{i, j}].add(t, s);
    }
    for (auto &[lengths, s] : eligible) {
      Rule rule{&f, w, lengths[0], lengths[1], s.n};
      if (s.enough() && rule.rank() > best.rank())
        best = rule;
    }
  }
  return best;
}

using Ending = std::array<int, 6>;
Ending next(Words line, unsigned cut) {
  Ending a{};
  std::ranges::copy(line.subspan(cut, std::min<size_t>(6, line.size() - cut)),
                    a.begin());
  return a;
}
Ending move(const Leads &t, Site s, unsigned w) {
  // A negative entry denotes a position of the query opening. Fill it only
  // after counting distinct proposals. A literal Mass always has a positive ID.
  auto line = t.line(s.row);
  Ending a = next(line, s.q);
  if (s.h == 6)
    return a;
  auto tail = next(line, s.q + s.h + s.w);
  for (unsigned j = s.h; j < 6; j++)
    a[j] = (j - s.h < w) ? -int(j - s.h) - 1 : tail[j - s.h - w];
  return a;
}
struct Bundle {
  unsigned count = 0, first = missing;
  void add(unsigned index) {
    count++;
    first = std::min(first, index);
  }
};
struct Winner {
  Bundle b;
  bool tie = false;
  Ending output{};
};

template <class T> T pick(const std::map<T, Bundle> &values, Winner &winner) {
  unsigned high = 0, first = missing, equal = 0;
  T result{};
  for (auto &[key, x] : values) {
    if (x.count > high) {
      first = missing;
      high = x.count;
      equal = 0;
    }
    if (x.count == high) {
      equal++;
      if (x.first < first) {
        first = x.first;
        result = key;
      }
    }
  }
  winner.b = {high, first};
  winner.tie |= equal > 1;
  return result;
}

enum Policy { All, Reverse, Early, Late };
struct Ballot {
  Ending a;
  unsigned k, row;
};
struct Poll {
  std::vector<Ballot> ledger;

  std::map<Ending, Bundle> answers;
  unsigned n = 0;
  void add(Ending a, unsigned k, unsigned row = missing) {
    if (row != missing)
      ledger.push_back({a, k, row});
    answers[a].add(k);
    n++;
  }
  Poll variant(Policy policy) const {
    require(ledger.size() == n, "Missing ballot ledger");
    Poll other;
    for (size_t i = 0; i < n; i++) {
      auto [a, k, row] = ledger[i];
      if (policy == Early && i && ledger[i - 1].row == row)
        continue;
      if (policy == Late && i + 1 < n && ledger[i + 1].row == row)
        continue;
      // Negate site order keeping the sentinel distinct. Tallying still
      // chooses the smallest rank among alternatives with equal counts.
      other.add(a, policy == Reverse ? missing - 1 - k : k);
    }
    return other;
  }
  Winner whole() const {
    Winner w;
    w.output = pick(answers, w);
    return w;
  }
  Winner column() const {
    // Each chosen prefix occupies a contiguous range after sorting by content.
    Winner w;
    auto begin = answers.begin(), end = answers.end();
    for (unsigned j = 0; j < 6 && begin != end; j++) {
      std::map<int, Bundle> counts;
      for (auto i = begin; i != end; i++) {
        auto &v = counts[i->first[j]];
        v.count += i->second.count;
        v.first = std::min(v.first, i->second.first);
      }
      int x = pick(counts, w);
      while (begin->first[j] != x)
        begin++;
      end = begin;
      while (end != answers.end() &&
             std::equal(begin->first.begin(), begin->first.begin() + j + 1,
                        end->first.begin()))
        end++;
      if (std::next(begin) == end) {
        w.output = begin->first;
        w.b = begin->second;
        break;
      }
    }
    return w;
  }
};
void words(std::ostream &out, Ending a) {
  for (unsigned j = 0; j < a.size(); j++) {
    if (j)
      out << ' ';
    out << a[j];
    if (!a[j])
      break;
  }
}
void emit(std::ostream &out, Winner w) {
  out << '\t' << w.b.count << ' ' << w.tie << ' ';
  if (w.b.first == missing)
    out << "-1\t";
  else {
    out << w.b.first << '\t';
    words(out, w.output);
  }
}
struct Totals {
  size_t all = 0, issued = 0, tied = 0, ctied = 0, different = 0;
  void summarize(std::ostream &out, const Poll &p, bool reverse = false) {
    out << '\t' << p.n;
    auto a = p.whole(), b = p.column();
    if (reverse && p.n) {
      a.b.first = missing - 1 - a.b.first;
      b.b.first = missing - 1 - b.b.first;
    }
    emit(out, a);
    emit(out, b);
    all += p.n;
    issued += p.n > 0;
    tied += a.tie;
    ctied += b.tie;
    different += a.output != b.output;
  }
};
constexpr const char *arms[] = {"first", "voters", "span",
                                "same",  "mask",   "renew"};
struct Results {
  std::array<Totals, 6> totals{};
  size_t shifted = 0, changed = 0, no_new = 0, varied = 0, returned = 0,
         multi = 0, beyond = 0;
  void show(const std::string &name, size_t n) const {
    std::cout << name << " openings " << n << " delayed " << shifted
              << " crossing " << beyond << " unsupported renewal " << no_new
              << " changed origins " << changed << "\n";
    std::cout << "Prior supporters " << returned << " with different widths "
              << varied << " across " << multi << " queries\n";
    std::cout << "pool witnesses issued tied tied_col distinct_choices\n";
    for (unsigned j = 0; j < 6; j++) {
      auto a = totals[j];
      std::cout << arms[j] << ' ' << a.all << ' ' << a.issued << ' ' << a.tied
                << ' ' << a.ctied << ' ' << a.different << '\n';
    }
  }
};
using Votes = std::array<Poll, 6>;
void original(const Leads &t, Rule rule, const Query &r, std::ostream &prev,
              Votes &p, Results &z) {
  require(rule.w == r.w && rule.b == r.b && rule.c == r.c &&
              rule.frame->id == r.old,
          "Different opening alignment");
  auto &f = *rule.frame;
  auto d = Words(r.text).subspan(r.q, r.h);
  Poll prior;
  std::set<unsigned> pages;
  unsigned k = f.start;
  for (auto s : f.sites) {
    if (rule.accepts(t, r.before(false), s)) {
      pages.insert(s.row);
      prior.add(move(t, s, r.w), k);
      auto donor = t.line(s.row);
      unsigned cut = s.q + r.h + s.w;
      if (cut <= donor.size() &&
          std::ranges::equal(d, donor.subspan(s.q, r.h))) {
        auto proposal = next(donor, cut);
        p[2].add(proposal, k, s.row);
        if (s.h == r.h)
          p[3].add(proposal, k, s.row);
      }
    }
    k++;
  }
  auto w = prior.whole();
  auto earliest = f.sites.at(w.b.first - f.start);
  auto actual = w.output;
  for (auto &x : actual)
    if (x < 0)
      x = r.text.at(-x - 1);
  prev << r.row << '\t' << r.q << '\t' << prior.n << '\t' << pages.size()
       << '\t' << rule.weight << '\t';
  words(prev, actual);
  prev << '\t' << w.b.count << ' ' << w.tie << ' ' << w.b.first << ' '
       << earliest.h << '\n';
  if (!r.votes)
    return;
  require(earliest.h == r.h && w.b.first == r.winner && w.b.count == r.votes,
          "Different winner");
  // Select voters by full symbolic equality, without first requiring a
  // matching D, identical donor width, or even a recurrence.
  bool unequal = false;
  k = f.start;
  for (auto s : f.sites) {
    if (rule.accepts(t, r.before(false), s) && move(t, s, r.w) == w.output) {
      require(s.h == r.h, "Inconsistent return");
      auto proposal = next(t.line(s.row), s.q + s.h + s.w);
      p[1].add(proposal, k, s.row);
      if (k == w.b.first)
        p[0].add(proposal, k, s.row);
      z.returned++;
      if (s.w != r.w) {
        unequal = true;
        z.varied++;
      }
    }
    k++;
  }
  z.multi += unequal;
  require(p[1].n == r.votes && p[0].n == 1, "Lost prior voters");
}
void shifted(const Leads &t, Rule rule, const Query &r, Votes &p, Results &z) {
  z.shifted += r.h > 0;
  z.beyond += r.h + r.w > 6;
  if (!rule.w) {
    z.no_new++;
    return;
  }
  require(rule.frame->id == r.fresh, "Wrong frame on renewal");
  auto &f = *rule.frame;
  z.changed += r.h > 0 || rule.b != r.b || rule.c != r.c;
  unsigned k = f.start;
  for (auto s : f.sites) {
    auto donor = t.line(s.row);
    if (rule.accepts(t, r.before(true), s) && s.q + s.w <= donor.size()) {
      auto a = next(donor, s.q + s.w);
      p[4].add(a, k, s.row);
      if (std::ranges::equal(donor.first(s.w), donor.subspan(s.q, s.w)))
        p[5].add(a, k, s.row);
    }
    k++;
  }
  require(p[5].n == rule.weight, "Wrong number of immediate returns");
}
void header(std::ostream &out) {
  out << "row\tcut";
  for (std::string a : arms) {
    if (a == "mask")
      out << "\tb\tc";
    out << '\t' << a << "_n\t" << a << "_vote\t" << a << "\t" << a
        << "_col_vote\t" << a << "_col";
  }
  out << '\n';
}
void verify(const Leads &t, Frames &inventory, const std::vector<Query> &input,
            const std::string &name) {
  std::ofstream prev(name + ".prev");
  std::ofstream output[4];
  const char *files[] = {".next", ".reverse", ".early", ".late"};
  for (unsigned j = 0; j < 4; j++) {
    output[j].open(name + files[j]);
    require(prev && output[j], name);
    header(output[j]);
  }
  Results z;
  for (auto &r : input) {
    Votes p;
    auto old = select(t, inventory, r, false),
         fresh = select(t, inventory, r, true);
    original(t, old, r, prev, p, z);
    shifted(t, fresh, r, p, z);
    for (Policy policy : {All, Reverse, Early, Late}) {
      auto &out = output[policy];
      out << r.row << '\t' << r.q;
      for (unsigned j = 0; j < p.size(); j++) {
        if (j == 4)
          out << '\t' << fresh.b << '\t' << fresh.c;
        if (policy == All)
          z.totals[j].summarize(out, p[j]);
        else
          Totals{}.summarize(out, p[j].variant(policy), policy == Reverse);
      }
      out << '\n';
    }
  }
  prev.close();
  for (auto &out : output) {
    out.close();
    require(prev && out, "Incomplete replay");
  }
  z.show(name, input.size());
}
} // namespace
int main(int argc, char **argv) {
  require(argc == 5,
          "Expected token stream, frame table, after directory and split");
  std::string dir = argv[3], split = argv[4];
  std::string source = dir + "/" + split, out = dir + "/checks/" + split;
  Leads t(argv[1], out);
  Frames inventory;
  auto a = requests(t, inventory, source + ".observed");
  auto b = requests(t, inventory, source + ".generated");
  scan(inventory, t, argv[2]);
  verify(t, inventory, a, out + ".observed");
  verify(t, inventory, b, out + ".generated");
}
