// Reuse training suffix occurrences, asking whether a later column repeats
// the opening Collection of its own row. No shared opening anchor is needed.
#include "../../choose.hpp"
#include <iostream>
#include <map>

struct MassIndex {
  Corpus c;
  Text positions, pages;

  MassIndex(const std::string &folder, const std::string &work)
      : c(folder, work), positions(read<Id>(folder + "/positions")),
        pages(c.text.size()) {
    for (Id r = 0; r < c.rows(); r++)
      std::fill(pages.begin() + c.starts[r], pages.begin() + c.starts[r + 1],
                r);
  }

  Line narrow(Line part) const {
    Id x = part.back();
    if (!x || x >= c.characters.size())
      throw std::runtime_error("Missing suffix Mass");
    auto begin = positions.begin() + c.bounds[x],
         end = positions.begin() + c.bounds[x + 1];
    for (Id n = 1; n <= 2; n++) {
      auto at = [&](Id p) { return c.text[p - n]; };
      auto sub = std::ranges::equal_range(begin, end, part[part.size() - 1 - n],
                                          {}, at);
      begin = sub.begin();
      end = sub.end();
    }
    return Line(begin, end);
  }

  Text match(Line part) const {
    // Use any small set of aligned triples to find every complete occurrence.
    if (part.size() < 3)
      throw std::runtime_error("Expected at least three words");
    Id j = part.size() - 1;
    Line hits = narrow(part);
    for (Id i = 2; i < part.size() - 1 && hits.size() > 32; ++i) {
      auto other = narrow(part.first(i + 1));
      if (other.size() < hits.size()) {
        hits = other;
        j = i;
      }
    }
    Text all;
    for (Id p : hits) {
      if (p < j || p - j + part.size() > c.text.size())
        continue;
      if (std::equal(part.begin(), part.end(), c.text.begin() + p - j))
        all.push_back(p - j + part.size() - 1);
    }
    if (!std::is_sorted(all.begin(), all.end()))
      throw std::runtime_error("Unordered hits");
    return all;
  }

  Occurrence donor(Id p, Id suffix) const {
    Id r = pages[p], q = p + 1 - c.starts[r];
    Occurrence site{r, q, 0, horizon};
    Line row = c.line(r);
    if (!c.letters(row[0]))
      return site;
    // First return, longest complete eligible spelling at that start.
    for (Id j = q; j < q + horizon && j < row.size(); ++j) {
      bool rare = false;
      for (Id w = 1; w <= max_width && w + suffix <= q && j + w <= row.size();
           ++w) {
        Id mass = row[w - 1];
        if (mass != row[j + w - 1])
          break;
        if (!c.letters(mass))
          continue;
        if (c.count(mass) < 100000)
          rare = true;
        if (rare) {
          site.width = w;
          site.step = j - q;
        }
      }
      if (site.width)
        break;
    }
    return site;
  }

  Occurrence one(Occurrence s) const {
    // When a single first Mass is eligible it has the same earliest start.
    if (!s.width || c.count(c.line(s.row)[0]) >= 100000)
      return {s.row, s.cut, 0, horizon};
    return {s.row, s.cut, 1, s.step};
  }
};

struct Result {
  Proposal words;
  Id votes, tied, origin, donor, step;
  void emit(std::ostream &out, Line prompt, Id width) const {
    if (!width) {
      out << "\t-";
      return;
    }
    out << '\t' << width << ' ' << votes << ' ' << tied << ' ' << origin << ' '
        << donor << ' ' << step;
    for (auto x : words) {
      out << ' ' << (x >= slot ? prompt[x - slot] : x);
      if (!x)
        break;
    }
  }
};

Result plurality(const Corpus &c, const std::vector<Occurrence> &pool,
                 Id width) {
  std::unordered_map<Proposal, Choice, ProposalHash> counts;
  for (Id i = 0; i < pool.size(); i++) {
    auto &v = counts[expand(c, pool[i], width)];
    if (!v.count++)
      v.first = i;
  }
  auto choice = mode(counts);
  auto s = pool[choice.first];
  return {expand(c, s, width),         choice.count, choice.tied,
          c.starts[s.row] + s.cut - 1, s.width,      s.step};
}

struct Scope {
  std::array<Choice, max_width + 1> widths{};
  Result single, answers[max_width + 1];
  Id repeats = 0;

  void learn(const MassIndex &t, const std::vector<Occurrence> &pool,
             const Result &literal) {
    std::vector<Occurrence> ones;
    for (Id i = 0; i < pool.size(); i++) {
      auto s = pool[i];
      ones.push_back(t.one(s));
      if (!s.width)
        continue;
      ++repeats;
      auto &v = widths[s.width];
      if (!v.count++)
        v.first = i;
    }
    single = repeats ? plurality(t.c, ones, 1) : literal;
    for (Id w = 1; w <= max_width; w++)
      answers[w] = repeats ? plurality(t.c, pool, w) : literal;
  }

  Id own(Id mask) const {
    // Most frequent returned donor width admissible at the recipient.
    // With no observed width in common, retain the shortest legal width.
    Id best = 0;
    for (Id w = 1; w <= max_width; w++) {
      if (!(mask & (1u << w)))
        continue;
      auto a = widths[w], b = widths[best];
      if (!best || a.count > b.count ||
          (a.count == b.count && a.first < b.first))
        best = w;
    }
    return best;
  }

  void emit(std::ostream &out, Line prompt, Id shared, Id mask) const {
    single.emit(out, prompt, mask & 2 ? 1 : 0);
    answers[shared].emit(out, prompt, (mask & (1u << shared)) ? shared : 0);
    Id w = own(mask);
    answers[w].emit(out, prompt, w);
  }
};

struct Summary {
  Id sites;
  Result literal;
  Scope apart, overlap;
  Summary(const MassIndex &t, Line part) {
    Text match = t.match(part);
    sites = match.size();
    if (sites < 3)
      throw std::runtime_error("Insufficient witnesses");
    std::vector<Occurrence> normal, wide;
    for (auto p : match) {
      normal.push_back(t.donor(p, part.size()));
      wide.push_back(t.donor(p, 0));
    }
    literal = plurality(t.c, normal, 0);
    // No donor may mark a literal continuation.
    literal.donor = 0;
    literal.step = horizon;
    apart.learn(t, normal, literal);
    overlap.learn(t, wide, literal);
  }
};

void run(const MassIndex &t, const std::string &base) {
  std::ifstream in(base + ".requests");
  std::ofstream out(base + ".tsv");
  if (!in || !out)
    throw std::runtime_error("Missing files");
  out << "row\tcut\tsites\tdisjoint\topen\tc_sites\tc_"
         "returns\tliteral\tone\tshared\town\tone_open\tshared_open\town_"
         "open\tc_literal\tc_shared\n";
  std::map<Text, Summary> table;
  Id r, q, length, c, w, mask;
  while (in >> r >> q >> length >> c >> w >> mask) {
    if (!w || w > max_width || q < length || length < c || !(mask & (1u << w)))
      throw std::runtime_error("Invalid request");
    Text prompt(q);
    for (auto &word : prompt)
      if (!(in >> word) || !word)
        throw std::runtime_error("Missing word");
    auto find = [&](Id n) -> const Summary & {
      Text key(prompt.end() - n, prompt.end());
      return table.try_emplace(key, t, Line(key)).first->second;
    };
    auto &s = find(length);
    auto &a = find(c);
    out << r << '\t' << q << '\t' << s.sites << '\t' << s.apart.repeats << '\t'
        << s.overlap.repeats << '\t' << a.sites << '\t' << a.apart.repeats;
    s.literal.emit(out, prompt, 1);
    Id before = std::min(max_width, q - length);
    s.apart.emit(out, prompt, w, mask & ((1u << (before + 1)) - 1));
    s.overlap.emit(out, prompt, w, mask);
    a.literal.emit(out, prompt, 1);
    a.apart.answers[w].emit(out, prompt, w);
    out << '\n';
  }
  out.close();
  if (!in.eof() || !out)
    throw std::runtime_error("Incomplete output");
  std::cout << table.size() << " distinct suffixes\n";
}

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected index, derived tables and split prefix");
  run(MassIndex(argv[1], argv[2]), argv[3]);
}
