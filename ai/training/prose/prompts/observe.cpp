// Position matrices for an independently supplied vocabulary of contrasts.
// Read only anonymous changes, the two candidates, and training paragraphs.
// A page contributes at most once to each cell except in the occurrences row.
#include "../position.hpp"
#include <iostream>
#include <limits>
#include <vector>

namespace {
using namespace prose;

// Each table gives counts in the order xu,xv,yu,yv at this position.
// For a shared position x=y. The following Mass can still differ.
enum Measure {
  exact,
  occurrences,
  reverse,
  absolute,
  shorter,
  longer,
  beside,
  adjacent,
  paragraph,
  article,
  ordered,
  conditioned,
  two,
  bridge,
  matched,
  equal,
  nmeasures
};
constexpr std::array names{"exact",     "occurrences", "reverse", "absolute",
                           "shorter",   "longer",      "beside",  "adjacent",
                           "paragraph", "article",     "ordered", "conditioned",
                           "two",       "bridge",      "matched", "equal"};
static_assert(names.size() == nmeasures);

struct Hit {
  Id pos, first, last;
};
using Hits = std::vector<Hit>;
using Index = uint16_t;
struct Word {
  Hits hits;
  std::vector<size_t> trigger;
  std::vector<size_t> links;
  Id pages = 0;
  Id count = 0;
  Id last_article = missing;
  bool in_first = false;
};

// A separate reading for the given-location task. Given an absent
// request word and a distinguishing Mass in one statement, ask how often
// both occur together anywhere in a paragraph or article.
struct Link {
  Index first, second;
  bool flipped;
  Id article = 0, paragraph = 0, shifted = 0;

  Index trigger() const { return flipped ? second : first; }
  Index other() const { return flipped ? first : second; }

  static bool together(const Hits &x, const Hits &y) {
    size_t i = 0, j = 0;
    while (i < x.size() && j < y.size()) {
      if (x[i].first == y[j].first)
        return true;
      if (x[i].first < y[j].first)
        ++i;
      else
        ++j;
    }
    return false;
  }

  void visit(const Word &a, const Word &b, Id step) {
    // Keep all margins, offset one article and close the circle on save.
    shifted += step && b.last_article == step - 1;
    if (!b.hits.empty()) {
      ++article;
      paragraph += together(a.hits, b.hits);
    }
  }
};

struct Question {
  Id distance;
  // Spelling indexes in the small table of relevant words.
  Index x, y, u, v;
  // Literal training numbers in the original text.
  Id prev, before, after_x, after_y;
  Id xp, yp, up, vp;
  std::array<std::array<Id, 4>, nmeasures> cell{};
  Id visited = missing;

  // A common opportunity control. Both rivals on this page have the
  // required space in the same paragraph. Take the earliest of each.
  Id first(Span text, const Hits &h) const {
    for (const auto &p : h)
      if (p.last - p.pos >= distance)
        return text[p.pos + distance];
    return 0;
  }

  void add(Span text, Id j, Id anchor, Id target, Id next, const Hits &from,
           const Hits &to, bool common, Id earliest) {
    if (from.empty() || to.empty())
      return;
    ++cell[article][j];
    cell[equal][j] += common && earliest == target;
    const Id d = distance;
    bool row = false, order = false, hit = false, back = false, one = false,
         less = false, more = false, tail = false, both = false,
         endpoints = false;
    // Both lists run forward. Keep the earliest anchor that could still
    // share the paragraph with the candidate.
    auto at = from.begin();
    for (const auto &[pos, left, right] : to) {
      while (at != from.end() && at->pos < left)
        ++at;
      if (at == from.end())
        break;
      if (at->pos > right)
        continue;
      row = true;
      order |= at->pos < pos;
      one |= pos > left && text[pos - 1] == anchor;
      less |= pos - left >= d - 1 && text[pos - (d - 1)] == anchor;
      more |= pos - left > d && text[pos - (d + 1)] == anchor;
      back |= right - pos >= d && text[pos + d] == anchor;
      if (pos - left >= d && text[pos - d] == anchor) {
        hit = true;
        ++cell[occurrences][j];
        if (text[pos - 1] == prev) {
          tail = true;
          both |= pos - left >= 2 && text[pos - 2] == before;
          endpoints |= d > 1 && text[pos - d + 1] == next;
        }
      }
    }
    cell[paragraph][j] += row;
    cell[ordered][j] += order;
    cell[exact][j] += hit;
    cell[reverse][j] += back;
    cell[absolute][j] += hit || back;
    cell[adjacent][j] += one;
    cell[shorter][j] += less;
    cell[longer][j] += more;
    cell[beside][j] += less || more;
    cell[conditioned][j] += tail;
    cell[two][j] += both;
    cell[bridge][j] += endpoints;
    cell[matched][j] += common && hit;
  }

  void tally(Span text, Id page, const std::vector<Word> &words) {
    // The rarer side may have both words in this page.
    if (visited == page)
      return;
    visited = page;
    const auto &a = words[x].hits, &b = words[y].hits;
    const auto &s = words[u].hits, &t = words[v].hits;
    if ((a.empty() && b.empty()) || (s.empty() && t.empty()))
      return;
    const Id pa = first(text, a), pb = x == y ? pa : first(text, b);
    bool common = pa && pb;
    add(text, 0, xp, up, after_x, a, s, common, pa);
    add(text, 1, xp, vp, after_x, a, t, common, pa);
    if (shared())
      return;
    add(text, 2, yp, up, after_y, b, s, common, pb);
    add(text, 3, yp, vp, after_y, b, t, common, pb);
  }

  bool shared() const { return x == y && after_x == after_y; }
};

class Columns {
  Text train;
  File<Id> pages;
  std::vector<Word> words{1};
  std::vector<Index> interest;
  std::vector<Question> cases;
  std::vector<Link> links;
  Id step = 0;
  std::vector<Index> active;

  Index label(Id spelling) {
    if (spelling >= interest.size())
      interest.resize(size_t(spelling) + 1);
    auto &id = interest[spelling];
    if (id == 0) {
      require(words.size() <= std::numeric_limits<Index>::max(),
              "Too many queried words");
      id = words.size();
      words.emplace_back();
    }
    return id;
  }

  void finish(Id page) {
    const auto text = train.words.view();
    for (Index item : active) {
      for (size_t q : words[item].trigger)
        cases[q].tally(text, page, words);
      for (size_t i : words[item].links) {
        auto &link = links[i];
        link.visit(words[item], words[link.other()], step);
      }
    }
    for (Index item : active) {
      words[item].last_article = step;
      words[item].in_first |= !step;
      ++words[item].pages;
      words[item].count += words[item].hits.size();
      words[item].hits.clear();
    }
    active.clear();
    ++step;
  }

public:
  explicit Columns(const Path &base)
      : train(base / "links" / "index"),
        pages(base / "prose" / "train" / "pages") {
    require(pages.size() == train.rows() && pages.size() > 0, "Bad page table");
  }

  void read(const Path &changes) {
    std::ifstream in(changes);
    require(bool(in), "Missing changes");
    Id row;
    while (in >> row) {
      Question q{};
      Id start_at_anchors;
      in >> q.distance >> q.xp >> q.yp >> q.up >> q.vp >> q.prev >> q.before >>
          q.after_x >> q.after_y >> start_at_anchors;
      require(in && cases.size() == row && q.distance >= 1 &&
                  q.distance < missing && q.xp && q.yp && q.up && q.vp &&
                  (q.xp == q.yp || q.distance >= 4) && q.up != q.vp && q.prev &&
                  q.before && q.after_x && q.after_y && q.xp != q.up &&
                  q.xp != q.vp && q.yp != q.up && q.yp != q.vp &&
                  start_at_anchors <= 1,
              "Malformed contrast");
      q.x = label(q.xp);
      q.y = label(q.yp);
      q.u = label(q.up);
      q.v = label(q.vp);
      // This choice affects scan cost only. Every contributing article has
      // at least one of x,y and at least one of u,v.
      words[start_at_anchors ? q.x : q.u].trigger.push_back(row);
      if (!start_at_anchors || q.x != q.y)
        words[start_at_anchors ? q.y : q.v].trigger.push_back(row);
      cases.push_back(q);
    }
    require(in.eof() && !cases.empty(), "Incomplete changes");
  }

  void scan() {
    const auto text = train.words.view();
    Id previous = pages[0];
    require(previous < missing, "Reserved page number");
    for (Id i = 0; i < train.rows(); ++i) {
      Id page = pages[i];
      if (page != previous) {
        require(page > previous && page < missing, "Nonmonotone pages");
        finish(previous);
        previous = page;
      }
      Id begin = train.starts[i], end = train.starts[i + 1] - 1;
      require(begin < end && end < text.size() && !text[end], "Bad paragraph");
      for (Id p = begin; p < end; ++p) {
        const Id word = text[p];
        if (word >= interest.size())
          continue;
        Index id = interest[word];
        if (id) {
          auto &h = words[id].hits;
          if (h.empty())
            active.push_back(id);
          h.push_back({p, begin, end - 1});
        }
      }
    }
    finish(previous);
  }

  void read_links(const Path &source) {
    std::ifstream in(source);
    require(bool(in), "Missing lexical pairs");
    Id row;
    while (in >> row) {
      Id x, y, t;
      in >> x >> y >> t;
      require(in && row == links.size() && x && y && x != y && t <= 1,
              "Malformed lexical pair");
      Link link{label(x), label(y), bool(t)};
      words[link.trigger()].links.push_back(row);
      links.push_back(link);
    }
    require(in.eof() && !links.empty(), "Incomplete lexical pairs");
  }

  void save_links(const Path &destination) const {
    std::ofstream out(destination);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    for (size_t i = 0; i < links.size(); ++i) {
      const auto &a = links[i];
      Id wrap = words[a.trigger()].in_first &&
                words[a.other()].last_article == step - 1;
      out << i << '\t' << words[a.first].pages << '\t' << words[a.second].pages
          << '\t' << a.article << '\t' << a.paragraph << '\t'
          << a.shifted + wrap << '\n';
    }
    out.close();
  }

  void save(const Path &destination) const {
    std::ofstream out(destination);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    for (size_t i = 0; i < cases.size(); ++i) {
      const auto &q = cases[i];
      for (size_t k = 0; k < nmeasures; ++k) {
        out << i << '\t' << names[k];
        for (size_t j = 0; j < 4; ++j)
          out << '\t' << q.cell[k][q.shared() ? j % 2 : j];
        out << '\n';
      }
      out << i << "\tpages";
      for (Index w : {q.x, q.y, q.u, q.v})
        out << '\t' << words[w].pages;
      out << '\n' << i << "\ttokens";
      for (Index w : {q.x, q.y, q.u, q.v})
        out << '\t' << words[w].count;
      out << '\n';
    }
    out.close();
  }
};
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 4 || argc == 6,
                 "observe BASE CHANGES OUTPUT [PAIRS COINCIDENCES]");
  Columns task(argv[1]);
  task.read(argv[2]);
  if (argc == 6)
    task.read_links(argv[4]);
  task.scan();
  task.save(argv[3]);
  if (argc == 6)
    task.save_links(argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
