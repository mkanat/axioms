// Independently reconstruct the suffix prompts, continuations and evidence.
// At any proposed origin count the largest match on each training page.
// The third largest such length is the longest admissible suffix.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <map>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Word = uint32_t;
using Text = std::vector<Word>;
using View = std::span<const Word>;
void insist(bool ok, const std::string &where) {
  if (!ok)
    throw std::runtime_error(where);
}
Text read(const std::string &name) {
  std::ifstream f(name, std::ios::binary | std::ios::ate);
  std::streamoff size = f.tellg();
  insist(size > 0 && size % sizeof(Word) == 0, name);
  Text result(size / sizeof(Word));
  insist(bool(f.seekg(0).read(reinterpret_cast<char *>(result.data()), size)),
         name);
  return result;
}
struct Election {
  Word votes = 0, ties = 0, origin = 0;
  void offer(Word count, Word pos) {
    if (count > votes)
      *this = {count, 1, pos};
    else if (count == votes) {
      ++ties;
      origin = std::min(origin, pos);
    }
  }
};
struct Vote {
  Word width = 0, sites = 0, pages = 0;
  Election one, whole;
  std::vector<Election> steps;
};
struct Offer {
  std::array<Word, 6> words{};
  Word pos;
};
struct Tables {
  Text text, posts, offset, start, marked;
  std::map<Text, Vote> cache;
  Word stamp = 0;
  explicit Tables(const std::string &root)
      : text(read(root + "/text")), posts(read(root + "/positions")),
        offset(read(root + "/counts")), start(read(root + "/starts")),
        marked(start.size()) {}
  Word page(Word pos) const {
    return std::upper_bound(start.begin(), start.end(), pos) - start.begin() -
           1;
  }
  // The index stores the last three Masses in reverse order. No later
  // refinement of the index is used here.
  View short_list(View prefix, Word k) const {
    Word w = prefix.back();
    if (w + 1 >= offset.size())
      return {};
    auto a = posts.begin() + offset[w], b = posts.begin() + offset[w + 1];
    for (Word i = 1; i < k; i++) {
      auto part = std::ranges::equal_range(
          a, b, prefix[prefix.size() - 1 - i], std::ranges::less{},
          [&](Word pos) { return text[pos - i]; });
      a = part.begin();
      b = part.end();
    }
    return View(a, b);
  }
  Word choose(View p, Word k, View list) const {
    // Only the three strongest distinct pages can change the result.
    std::array<Word, 3> ids{}, length{};
    unsigned weak = 0;
    for (auto pos : list) {
      unsigned n = k;
      while (n < p.size() && p[p.size() - 1 - n] == text[pos - n])
        n++;
      if (n <= length[weak])
        continue;
      auto r = page(pos);
      unsigned j = weak;
      for (unsigned i = 0; i < 3; i++)
        if (length[i] && ids[i] == r)
          j = i;
      ids[j] = r;
      length[j] = std::max(length[j], n);
      weak = std::min_element(length.begin(), length.end()) - length.begin();
      if (length[weak] == p.size())
        break;
    }
    return length[weak];
  }

  // Skip the witness's final zero in the prefix. Keep it as an answer.
  bool agrees(View key, Word pos) const {
    if (key.size() <= 3)
      return true;
    if (pos + 1 < key.size())
      return false;
    return std::equal(key.begin(), key.end() - 3,
                      text.begin() + pos + 1 - key.size());
  }
  void refresh(Vote &v, View key, View list) const {
    struct Count {
      Word n = 0, first = 0;
    };
    std::map<Word, Count> column;
    for (auto pos : list)
      if (agrees(key, pos)) {
        auto &x = column[text[pos + 1]];
        if (!x.n++ || pos < x.first)
          x.first = pos;
        v.sites++;
      }
    for (auto &[word, x] : column)
      v.one.offer(x.n, x.first);
  }
  // Group equal continuations first. A column choice then reduces the
  // range to one group of equal prefixes, with no further row lookups.
  void fixed(Vote &v, View key, View list) {
    ++stamp;
    std::vector<Offer> items;
    items.reserve(v.sites);
    for (auto pos : list)
      if (agrees(key, pos)) {
        auto &tag = marked[page(pos)];
        if (tag != stamp) {
          v.pages++;
          tag = stamp;
        }
        Offer a{{}, pos};
        unsigned j = pos;
        for (auto &w : a.words)
          if (!(w = text[++j]))
            break;
        items.push_back(a);
      }
    insist(items.size() == v.sites && v.pages >= 3, "Insufficient sites");
    std::ranges::sort(items, {}, &Offer::words);
    for (size_t i = 0, j; i < items.size(); i = j) {
      auto pos = items[i].pos;
      j = i + 1;
      while (j < items.size() && items[j].words == items[i].words)
        pos = std::min(pos, items[j++].pos);
      v.whole.offer(j - i, pos);
    }
    size_t lo = 0, hi = items.size();
    for (unsigned d = 0; d < 6; d++) {
      Election a;
      size_t next_lo = lo, next_hi = hi;
      for (size_t i = lo, j; i < hi; i = j) {
        auto pos = items[i].pos;
        j = i + 1;
        while (j < hi && items[j].words[d] == items[i].words[d])
          pos = std::min(pos, items[j++].pos);
        a.offer(j - i, pos);
        if (a.origin == pos) {
          next_lo = i;
          next_hi = j;
        }
      }
      v.steps.push_back(a);
      lo = next_lo;
      hi = next_hi;
      if (!items[lo].words[d])
        break;
    }
    auto f = v.steps.front();
    insist(f.votes == v.one.votes && f.ties == v.one.ties &&
               f.origin == v.one.origin,
           "First column mismatch");
  }
  const Vote *find(View p, bool all) {
    for (Word k = std::min<size_t>(p.size(), 3); k > 0; k--) {
      auto list = short_list(p, k);
      if (list.size() < 3)
        continue;
      // A failed longer search proves k is maximal here. Stop at k by
      // passing just this suffix to choose when testing shorter lengths.
      unsigned n = choose(k == 3 ? p : p.last(k), k, list);
      if (!n)
        continue;
      Text key(p.end() - n, p.end());
      auto &v = cache[key];
      if (!v.width) {
        v.width = n;
        refresh(v, key, list);
      }
      if (all && v.steps.empty())
        fixed(v, key, list);
      return &v;
    }
    return nullptr;
  }
};
void field(std::ostream &out, View values) {
  out << '\t';
  for (unsigned j = 0; j < values.size(); j++) {
    if (j)
      out << ' ';
    out << values[j];
  }
}
struct Evidence {
  Text votes, ties, first;
  void add(Election a) {
    votes.push_back(a.votes);
    ties.push_back(a.ties);
    first.push_back(a.origin);
  }
  void write(std::ostream &out) const {
    field(out, votes);
    field(out, ties);
    field(out, first);
  }
};
struct Audit {
  std::ofstream prompts, out, trace;
  Tables &t;
  Audit(Tables &t, const std::string &name)
      : prompts(name + ".ends"), out(name + ".suffix.tsv"),
        trace(name + ".suffix.evidence"), t(t) {
    out << "row\tcut\twidth\tsites\tpages\twhole\tcolumn\trefresh\n";
    trace << "row\tcut\twhole_votes\twhole_ties\twhole_origin\tcolumn_"
             "votes\tcolumn_ties\tcolumn_origins\trefresh_widths\trefresh_"
             "sites\trefresh_votes\trefresh_ties\trefresh_origins\n";
  }
  void answer(unsigned id, Text p) {
    prompts << id << ' ' << p.size();
    for (auto w : p)
      prompts << ' ' << w;
    prompts << '\n';
    out << id << '\t' << p.size();
    trace << id << '\t' << p.size();
    Vote blank;
    auto current = t.find(p, true);
    auto &v = current ? *current : blank;
    out << '\t' << v.width << '\t' << v.sites << '\t' << v.pages;
    trace << '\t' << v.whole.votes << '\t' << v.whole.ties << '\t'
          << v.whole.origin;
    Text literal, column, fresh, widths, sites;
    Evidence fixed, renew;
    for (unsigned j = 1; j <= v.steps.size(); j++) {
      auto a = v.steps[j - 1];
      column.push_back(t.text[a.origin + j]);
      fixed.add(a);
    }
    if (current)
      for (unsigned j = 1; j <= 6; j++) {
        literal.push_back(t.text[v.whole.origin + j]);
        if (!literal.back())
          break;
      }
    while (current) {
      auto a = current->one;
      widths.push_back(current->width);
      sites.push_back(current->sites);
      renew.add(a);
      fresh.push_back(t.text[a.origin + 1]);
      if (!fresh.back() || fresh.size() == 6)
        break;
      p.push_back(fresh.back());
      current = t.find(p, false);
    }
    field(out, literal);
    field(out, column);
    field(out, fresh);
    out << '\n';
    fixed.write(trace);
    field(trace, widths);
    field(trace, sites);
    renew.write(trace);
    trace << '\n';
  }
  void group(const std::string &name, unsigned id) {
    std::ifstream in(name);
    unsigned field[10];
    while (in >> field[0]) {
      for (unsigned j = 1; j < 10; j++)
        in >> field[j];
      Text p(field[1] + field[2] + field[3]);
      for (auto &w : p)
        in >> w;
      insist(bool(in), name);
      answer(id, p);
      id += 2;
    }
    insist(in.eof(), name);
  }
  void close() {
    prompts.close();
    out.close();
    trace.close();
    insist(prompts && out && trace, "Output incomplete");
  }
};
} // namespace
int main(int argc, char **argv) {
  insist(argc == 4, "Expected index, after directory and split");
  Tables tables(argv[1]);
  std::string dir = argv[2], split = argv[3], source = dir + "/" + split;
  Audit audit(tables, dir + "/checks/" + split);
  audit.group(source + ".observed", 0);
  audit.group(source + ".generated", 1);
  audit.close();
}
