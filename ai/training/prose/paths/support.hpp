// Requiring three articles for the extension as well as the opening.
#pragma once
#include "../literal/catalog.hpp"
#include "../position.hpp"

namespace paths {
using namespace prose;

struct Articles {
  Id first = missing, second = missing;
  bool three = false;
  void add(Id page) {
    if (first == missing)
      first = page;
    else if (page != first) {
      if (second == missing)
        second = page;
      else if (page != second)
        three = true;
    }
  }
};

struct Leader {
  Id site = 0, votes = 0;
  void compare(Leader x) {
    if (x.votes > votes || (x.votes == votes && x.site < site))
      *this = x;
  }
};

struct Vote {
  Leader plain, qualified;
};

enum Choice { one, three, sites, plain, supported, choices };
enum class Mode { initial, ordinary, extend, widths };

struct Arm {
  Id site_width = 0, page_width = 0;
  std::array<Id, choices> origin{};
  void record(Vote vote, Id width, bool at_one, bool at_three, bool joint) {
    if (at_one)
      origin[one] = vote.plain.site;
    if (at_three)
      origin[three] = vote.plain.site;
    if (!joint || page_width)
      return;
    if (!site_width && vote.plain.votes >= 3) {
      origin[sites] = vote.plain.site;
      site_width = width;
    }
    if (vote.qualified.site) {
      origin[plain] = vote.plain.site;
      origin[supported] = vote.qualified.site;
      page_width = width;
    }
  }
};

struct Decision {
  Id w1 = 0, w3 = 0;
  Arm next, whole;
};

class Writer {
  literal::Training train;
  literal::live::Catalog catalog;
  const literal::live::Layout &table;
  Span text;
  std::unordered_map<Id, Vote> cache[2];

  struct Group {
    Articles articles;
    Leader count;
  };

  // Rare endings and the uncommon case when the ordinary winner fails
  // the three-article test despite having at least three votes.
  Vote tally(Span posts, bool whole) const {
    std::unordered_map<Reply, Group, literal::ties::Spelling> counts;
    for (Id p : posts) {
      Reply key = whole ? after(text, p) : Reply{text[p + 1]};
      auto &g = counts[key];
      g.articles.add(train.pages.at(p));
      if (!g.count.votes++ || p < g.count.site)
        g.count.site = p;
    }
    Vote out;
    for (auto &[key, g] : counts) {
      out.plain.compare(g.count);
      if (g.articles.three)
        out.qualified.compare(g.count);
    }
    return out;
  }

  // For a common ending, move the origin to the last *real* position of
  // its proposed continuation. Search back to include the old ending too.
  bool enough(Id site, Id width, bool whole) const {
    Id end = site;
    Id size = whole ? horizon : 1;
    while (end - site < size && text[end + 1])
      ++end;
    bool terminal = end - site != size;
    Id count = width + end - site, node = 0;
    Articles found;
    auto check = [&](Id p) {
      if (!terminal || !text[p + 1])
        found.add(train.pages.at(p));
      return found.three;
    };
    for (Id j = 0; j < count; ++j) {
      Id word = text[end - j];
      Id child = table.next(node, word);
      if (!child) {
        for (Id p : table.rest(node, word)) {
          Id d = j + 1;
          while (d < count && text[p - d] == text[end - d])
            ++d;
          if (d == count && check(p))
            return true;
        }
        return false;
      }
      node = child;
    }
    if (!terminal)
      return table.entries[node].choice.pages >= 3;
    return table.entries[node].ends >= 3 &&
           std::ranges::any_of(table.sites(node), check);
  }

  Vote common(Id node, bool whole, bool joint) {
    auto &x = table.entries[node].choice;
    Vote result{
        whole ? Leader{x.whole, x.votes} : Leader{x.column, x.first_votes}, {}};
    if (!joint || result.plain.votes < 3)
      return result;
    auto &remembered = cache[whole];
    if (auto it = remembered.find(node); it != remembered.end())
      return it->second;
    if (enough(result.plain.site, x.width, whole))
      result.qualified = result.plain;
    else
      result = tally(table.sites(node), whole);
    if (remembered.size() < 250000)
      remembered.emplace(node, result);
    return result;
  }

  bool inspect(Decision &d, Mode mode, Id width, bool pages, Span posts,
               Id node) {
    bool first = d.w1 == 0, initial = mode == Mode::initial;
    bool maximal = pages && !d.w3;
    if (first)
      d.w1 = width;
    if (maximal)
      d.w3 = width;
    if (mode == Mode::widths)
      return pages;
    if (!pages && !(initial && first))
      return false;
    auto consider = [&](Arm &arm, bool whole) {
      bool joint = pages && mode != Mode::ordinary;
      if (arm.page_width)
        return;
      auto vote = node ? common(node, whole, joint) : tally(posts, whole);
      arm.record(vote, width, first, maximal, joint);
    };
    consider(d.next, false);
    if (initial)
      consider(d.whole, true);
    return mode == Mode::ordinary
               ? pages
               : d.next.page_width && (!initial || d.whole.page_width);
  }

public:
  explicit Writer(const Source &src)
      : train(src.index(), src.dir() / "train" / "pages"),
        catalog(src.dir() / "literal" / "catalog", train), table(catalog.table),
        text(train.text) {}

  Decision ask(Span q, Mode mode) {
    Decision answer;
    std::vector<Id> nodes;
    Id node = 0;
    for (Id w = 1; w <= q.size(); ++w) {
      Id word = q[q.size() - w];
      if (auto child = table.next(node, word)) {
        nodes.push_back(child);
        node = child;
        continue;
      }
      // The remaining sites are below the catalog's size threshold.
      // Their maximum lengths tell us exactly when each site enters as
      // we release earlier visible positions. Skip unchanged sets.
      std::vector<std::pair<Id, Id>> lengths;
      for (Id p : table.rest(node, word)) {
        Id length = w;
        while (length < q.size() &&
               text[p - length] == q[q.size() - 1 - length])
          ++length;
        lengths.emplace_back(length, p);
      }
      std::sort(lengths.rbegin(), lengths.rend());
      std::vector<Id> posts;
      Articles pages;
      for (auto [width, p] : lengths) {
        posts.push_back(p);
        pages.add(train.pages.at(p));
        if (posts.size() < lengths.size() &&
            lengths[posts.size()].first == width)
          continue;
        if (inspect(answer, mode, width, pages.three, posts, 0))
          return answer;
      }
      break;
    }
    while (!nodes.empty()) {
      Id id = nodes.back();
      nodes.pop_back();
      auto &c = table.entries[id].choice;
      if (inspect(answer, mode, c.width, c.pages >= 3, {}, id))
        break;
    }
    return answer;
  }

  Id first(Id p) const { return p ? text[p + 1] : missing; }
  Reply reply(Id p) const { return after(text, p); }
};
} // namespace paths
