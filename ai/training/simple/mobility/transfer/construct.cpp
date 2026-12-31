// Intersect independent signed placements at origins outside the matched
// ending.
#include "construct.hpp"
using namespace movement;
namespace {
struct Index {
  const Book &book;
  std::vector<Range> lookup;
  std::map<Phrase, Range> phrases;
  Index(const Book &b, Id n) : book(b), lookup(n) {
    for (Id i = 0; i < b.posts.size(); ++i) {
      auto &r = lookup.at(b.text[b.posts[i]]);
      if (!r.width)
        r = {i, i + 1, 1};
      else
        r.last = i + 1;
    }
  }
  Range find(Phrase b) {
    if (!b[1])
      return b[0] < lookup.size() ? lookup[b[0]] : Range{};
    auto i = phrases.find(b);
    if (i != phrases.end())
      return i->second;
    auto m = trim(b);
    auto r = book.ending(m);
    if (r.width != m.size())
      r = {};
    phrases.emplace(b, r);
    return r;
  }
  // Search from either endpoint, always requiring the intervening positions
  // to be within the same physical paragraph.
  bool fits(Phrase b, Id z, Id d, bool backward) {
    auto g = find(b);
    if (!g.width || (!z && backward))
      return false;
    Range f = lookup.at(z);
    if (z && !f.width)
      return false;
    auto &v = book.text;
    auto across = [&](Id left) {
      for (Id q = 1; q < d; ++q)
        if (!v[left + q])
          return false;
      return true;
    };
    if (!z || g.size() <= f.size()) {
      for (Id p : book.sites(g)) {
        if (backward) {
          Id step = g.width - 1 + d;
          if (p > step && v[p - step] == z && across(p - step))
            return true;
        } else if (p + d < v.size() && v[p + d] == z && across(p))
          return true;
      }
    } else {
      for (Id q : book.sites(f)) {
        if (backward) {
          Id start = q + d;
          if (start + g.width > v.size())
            continue;
          if (v[start] == b[0] && across(q) &&
              std::ranges::equal(Text(v).subspan(start, g.width), trim(b)))
            return true;
        } else {
          if (q < d + g.width)
            continue;
          Id start = q - d + 1 - g.width;
          if (v[start] == b[0] && across(q - d) &&
              std::ranges::equal(Text(v).subspan(start, g.width), trim(b)))
            return true;
        }
      }
    }
    return false;
  }
};
struct Placement {
  const Lexicon &dictionary;
  Index local, other;
  std::unordered_map<uint64_t, Id> cache;
  Placement(const Sources &data, const Lexicon &lex)
      : dictionary(lex), local(data.local, data.letters.size()),
        other(data.other, data.letters.size()) {
    require(data.letters.size() < (1U << 24), "word IDs too large");
  }
  Id evidence(Id word, Id z, Id d) {
    if (word >= local.lookup.size())
      return 0;
    uint64_t key = (uint64_t(d) << 48) | (uint64_t(word) << 24) | z;
    auto hit = cache.find(key);
    if (hit != cache.end())
      return hit->second;
    Id mask = 0;
    Phrase y{word, 0, 0};
    if (local.fits(y, z, d, true) || other.fits(y, z, d, true))
      mask |= bit(reverse_sign);
    if (local.fits(y, z, d + 1, false) || other.fits(y, z, d + 1, false))
      mask |= bit(further);
    if (local.fits(y, z, d, false) || other.fits(y, z, d, false))
      mask |= bit(columns);
    else if (auto it = dictionary.by_y.find(y); it != dictionary.by_y.end()) {
      for (Id i : it->second) {
        auto &link = dictionary.links[i];
        if (link.table == 0) {
          if (!(mask & bit(wrong_sign)) && other.fits(link.x, z, d, true))
            mask |= bit(wrong_sign);
          if (!(mask & bit(round1 + link.level - 1)) &&
              other.fits(link.x, z, d, false))
            for (Id r = link.level - 1; r < 3; ++r)
              mask |= bit(round1 + r);
        } else if (link.table == 3 && !(mask & bit(rotating)) &&
                   other.fits(link.x, z, d, false))
          mask |= bit(rotating);
        else if (link.table == 4 && !(mask & bit(skipping)) &&
                 other.fits(link.x, z, d, false))
          mask |= bit(skipping);
      }
    }
    if (cache.size() < 1000000)
      cache.emplace(key, mask);
    return mask;
  }
};
struct SourceSet {
  Range a{}, b{};
  Id width() const { return std::max(a.width, b.width); }
  Id size() const { return a.size() + b.size(); }
};
struct Candidate {
  Id word = 0, at = 0;
};
struct Builder {
  const Sources &data;
  const Lexicon &lex;
  Placement matrix;
  Words counts, order;
  std::map<std::pair<uint64_t, uint64_t>, std::vector<Candidate>> frequent;
  std::map<std::pair<uint64_t, uint64_t>, Id> ends;
  Builder(const Sources &d, const Lexicon &l)
      : data(d), lex(l), matrix(d, l), counts(d.letters.size()),
        order(counts.size()) {}
  bool repeated_pages(const SourceSet &pair) const {
    if (pair.size() < 2)
      return false;
    Id first_page = no_word;
    for (auto *b : {&data.local, &data.other}) {
      for (Id at : b->sites(b == &data.local ? pair.a : pair.b)) {
        Id page = b->page(at);
        if (first_page == no_word)
          first_page = page;
        else if (page != first_page)
          return true;
      }
    }
    return false;
  }
  SourceSet align(Text visible, bool fresh) const {
    auto a = data.local.empty(), b = data.other.empty();
    SourceSet best{}, two{};
    for (auto i = visible.rbegin(); i != visible.rend(); ++i) {
      if (a.size() && !data.local.extend(a, *i))
        a = {};
      if (b.size() && !data.other.extend(b, *i))
        b = {};
      if (!a.size() && !b.size())
        break;
      best = {a, b};
      if (!fresh) {
        if (repeated_pages(best))
          two = best;
        else if (two.size())
          break;
      }
    }
    return two.size() ? two : best;
  }
  std::vector<Candidate> next(const SourceSet &pair) {
    auto k = std::pair{key(pair.a), key(pair.b)};
    if (pair.size() >= 32) {
      auto i = frequent.find(k);
      if (i != frequent.end())
        return i->second;
    }
    Id maximum = 0;
    Words seen;
    for (auto *b : {&data.local, &data.other}) {
      for (Id p : b->sites(b == &data.local ? pair.a : pair.b)) {
        Id z = b->text[p + 1], site = b == &data.local ? p : p | away;
        if (!counts[z]) {
          seen.push_back(z);
          order[z] = site;
        } else
          order[z] = std::min(order[z], site);
        maximum = std::max(maximum, ++counts[z]);
      }
    }
    std::vector<Candidate> options;
    for (Id z : seen) {
      if (counts[z] == maximum)
        options.push_back({z, order[z]});
      counts[z] = 0;
    }
    require(!options.empty(), "missing training placements");
    if (pair.size() >= 32)
      frequent.emplace(k, options);
    return options;
  }
  Text terminal_y(Text prefix, Id width) const {
    for (Id n = std::min(width, Id(3)); n >= 2; --n) {
      auto p = lex.by_y.find(phrase(prefix.last(n)));
      if (p != lex.by_y.end() && !lex.links[p->second.front()].table)
        return prefix.last(n);
    }
    return prefix.last(1);
  }
  Id after(Text y, Id z) {
    auto a = matrix.local.find(phrase(y)), b = matrix.other.find(phrase(y));
    if (!z) {
      auto k = std::pair{key(a), key(b)};
      if (auto i = ends.find(k); i != ends.end())
        return i->second;
      Id n = 0;
      for (Id p : data.local.sites(a))
        n += !data.local.text[p + 1];
      for (Id p : data.other.sites(b))
        n += !data.other.text[p + 1];
      ends[k] = n;
      return n;
    }
    Words sequence(y.begin(), y.end());
    sequence.push_back(z);
    auto count = [&](const Book &bank) {
      auto r = bank.ending(sequence);
      return r.width == sequence.size() ? r.size() : 0;
    };
    return count(data.local) + count(data.other);
  }
  using Choices = std::array<Id, trials>;
  Choices select(Text prefix, Id at, Construction &out) {
    auto pair = align(prefix, !at);
    auto options = next(pair);
    Id width = pair.width();
    Id dmax = std::min({width + 4, Id(prefix.size()), Id(12)});
    if (!at) {
      require(width == out.width && options.size() >= 2, "not a tied opening");
      out.eligible = options.size();
      out.available = dmax > width ? dmax - width : 0;
    }
    Choices chosen{};
    if (options.size() == 1) {
      chosen.fill(options.front().word);
      return chosen;
    }
    auto y = terminal_y(prefix, width);
    using Rank = std::array<Id, 4>;
    std::array<Rank, trials> best{};
    for (auto [z, site] : options) {
      Id frequency = after(y, z);
      Choices marks{};
      for (Id d = width + 1; d <= dmax; ++d) {
        Id flags = matrix.evidence(prefix[prefix.size() - d], z, d);
        for (Id i = columns; i <= skipping; ++i)
          marks[i] += bool(flags & bit(i));
        if (d == width + 1)
          marks[nearest] = bool(flags & bit(columns));
      }
      marks[merged] = marks[columns] + marks[round3];
      if (!at) {
        out.literal_best = std::max(out.literal_best, marks[columns]);
        out.joint_best = std::max(out.joint_best, marks[merged]);
      }
      for (Id i = repeated; i < trials; ++i) {
        Rank r{i >= round1 && i <= skipping ? marks[columns] : 0, marks[i],
               i == repeated ? 0 : frequency, no_word - site};
        if (r > best[i]) {
          best[i] = r;
          chosen[i] = z;
        }
      }
    }
    return chosen;
  }
  void extend(Words &prefix, Id step, Id active, Construction &out) {
    auto proposal = select(prefix, step, out);
    std::map<Id, Id> alive;
    for (Id trial = repeated; trial < trials; ++trial)
      if (active & bit(trial)) {
        Id z = proposal[trial];
        out.replies[trial][step] = z;
        if (z && step + 1 < limit)
          alive[z] |= bit(trial);
      }
    for (auto [z, next] : alive) {
      prefix.push_back(z);
      extend(prefix, step + 1, next, out);
      prefix.pop_back();
    }
  }
  Construction construct(Text visible, const TieResult &question) {
    Words prefix(visible.begin(), visible.end());
    Construction out{question.at, question.width};
    out.replies[copying] = data.answer(question.literal_site);
    extend(prefix, 0, bit(trials) - 2, out);
    require(out.replies[repeated][0] == out.replies[copying][0] &&
                out.replies[terminal][0] ==
                    data.token(question.origin[forms], 1),
            "failed to reproduce initial answers");
    return out;
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, openings and edition");
  Path index(argv[1]), dir(argv[2]);
  std::string side = argv[3];
  Sources data(index, side);
  Lexicon lex(index, side == "simple");
  Rows prompts(dir / "given");
  auto samples = read<TieResult>(dir / "tied");
  Builder builder(data, lex);
  Output written(dir / "constructed");
  for (auto &q : samples) {
    Id page = prompts.page(q.at);
    auto prefix = prompts.row(page).first(q.at + 1 - prompts.starts[page]);
    written.add(builder.construct(prefix, q));
  }
  written.close();
  std::cout << samples.size() << " openings, " << builder.matrix.cache.size()
            << " distinct placement queries held\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
