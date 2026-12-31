// Additional guarded transfers on unpaired openings.
#include "refine.hpp"
using namespace movement;

namespace {
struct Candidate {
  Id id, first_pos, original, observed, shorter, flags;
};
struct Tie {
  Phrase y;
  Id at, width, base;
  std::vector<Candidate> options;
  TieResult choose() const {
    TieResult out{at, base, width};
    for (Id basis = 0; basis < fallback_names.size(); ++basis) {
      for (Id test = 0; test < forms; ++test) {
        auto score = [&](const Candidate &v) {
          Id priority = basis == 1 ? v.observed : basis == 2 ? v.shorter : 0;
          bool supported = test && (v.flags & bit(test - 1));
          return std::tuple{priority, supported, no_word - v.first_pos};
        };
        auto best = std::ranges::max_element(options, {}, score);
        out.origin[basis * forms + test] = best->original;
      }
    }
    require(out.origin[0] == base, "incorrect literal order");
    return out;
  }
};
// For each tied Mass retain all literal continuations at W. Filter only on
// the first position, then proceed to the remaining five literal columns.
struct Ties {
  const Sources &data;
  const Lexicon &dictionary;
  const Words &strong;
  Ballot ballot;
  std::vector<Tie> rows;
  Words counts;
  using Key = std::pair<uint64_t, uint64_t>;
  std::map<Key, Id> end_count;
  std::map<Words, Id> frequent;
  Ties(const Sources &d, const Lexicon &l, const Words &s)
      : data(d), dictionary(l), strong(s), ballot(d), counts(d.letters.size()) {
  }
  Id after(Text stem, Id z) {
    if (stem.empty())
      return 0;
    if (z) {
      Words window(stem.begin(), stem.end());
      window.push_back(z);
      auto scan = [&](const Book &b) {
        auto positions = b.ending(window);
        return positions.width == window.size() ? positions.size() : 0;
      };
      return scan(data.local) + scan(data.other);
    }
    auto a = data.local.ending(stem), b = data.other.ending(stem);
    if (a.width != stem.size())
      a = {};
    if (b.width != stem.size())
      b = {};
    auto k = std::pair{key(a), key(b)};
    auto i = end_count.find(k);
    if (i != end_count.end())
      return i->second;
    Id n = 0;
    for (Id p : data.local.sites(a))
      n += !data.local.text[p + 1];
    for (Id p : data.other.sites(b))
      n += !data.other.text[p + 1];
    end_count[k] = n;
    return n;
  }
  void collect(Text prefix, Id at, const Receipt &e) {
    if (!e.width || e.base_support * 2 > e.base_count)
      return;
    Phrase y{};
    for (Id n = std::min(e.width, Id(3)); n > 0; --n) {
      auto q = phrase(prefix.last(n));
      auto p = dictionary.by_y.find(q);
      if (p != dictionary.by_y.end() &&
          !dictionary.links[p->second.front()].table) {
        y = q;
        break;
      }
    }
    if (!y[0])
      return;
    auto stem = prefix.last(e.width);
    Id *remember = nullptr;
    if (e.base_count >= 32) {
      auto [it, added] =
          frequent.try_emplace(Words(stem.begin(), stem.end()), no_word);
      if (!added) {
        if (it->second != no_word) {
          Tie current = rows.at(it->second);
          require(current.base == e.origin[literal], "changed literal overlap");
          current.at = at;
          rows.push_back(std::move(current));
        }
        return;
      }
      remember = &it->second;
    }
    Words points;
    for (auto *b : {&data.local, &data.other}) {
      auto where = b->ending(stem);
      if (where.width != e.width)
        continue;
      for (Id p : b->sites(where)) {
        Id site = b == &data.other ? p | away : p;
        points.push_back(site);
        ++counts[data.token(site, 1)];
      }
    }
    require(points.size() == e.base_count, "invalid literal sites");
    std::map<Id, Words> options;
    for (Id p : points) {
      Id z = data.token(p, 1);
      if (counts[z] == e.base_support)
        options[z].push_back(p);
    }
    for (Id p : points)
      counts[data.token(p, 1)] = 0;
    if (options.size() < 2)
      return;
    Tie tie{y, at, e.width, e.origin[literal], {}};
    for (auto &[z, sites] : options) {
      Id where = *std::ranges::min_element(sites);
      ballot.points.swap(sites);
      Id after_z = ballot.cast().site;
      tie.options.push_back(
          {z, where, after_z, after(trim(y), z), after(stem.subspan(1), z), 0});
    }
    if (remember)
      *remember = rows.size();
    rows.push_back(std::move(tie));
  }
  // Group by partner spelling and retain sites for the two page exclusions.
  void witness() {
    std::map<Phrase, Words> targets, partners;
    for (Id j = 0; j < rows.size(); ++j)
      targets[rows[j].y].push_back(j);
    for (Id i = 0; i < dictionary.links.size(); ++i) {
      auto &e = dictionary.links[i];
      if (targets.contains(e.y))
        partners[e.x].push_back(i);
    }
    Words head(data.letters.size());
    Presence masks(data.letters.size());
    std::vector<Pair> previous;
    for (auto &[x, links] : partners) {
      for (Id z : masks.used)
        head[z] = 0;
      previous.clear();
      masks.clear();
      sites(data.other, x, [&](Id p) {
        Id z = data.other.text[p + 1];
        previous.push_back({p, head[z]});
        head[z] = previous.size();
        masks.add(z, 0);
        if (z)
          masks.add(data.other.text[p + 2], 1);
        Id before = data.other.text[p - trim(x).size()];
        if (before)
          masks.add(before, 4);
      });
      for (Id i : links) {
        auto &e = dictionary.links[i];
        for (Id j : targets.at(e.y)) {
          for (auto &v : rows[j].options) {
            Id z = v.id;
            if (e.table == 0) {
              if (masks.found(z, 4))
                v.flags |= bit(3);
              if (masks.found(z, 1))
                v.flags |= bit(4);
            }
            if (!masks.found(z, 0))
              continue;
            if (e.table == 0) {
              for (Id level = e.level - 1; level < 3; ++level)
                v.flags |= bit(level);
              if (strong.at(i) & 1)
                v.flags |= bit(12);
              if (strong.at(i) & 2)
                v.flags |= bit(13);
              if (v.flags & bit(11))
                continue;
              for (Id h = head[z]; h; h = previous[h - 1][1]) {
                Id page = data.other.page(previous[h - 1][0]);
                if (dictionary.witnessed(i, page))
                  continue;
                v.flags |= bit(10);
                if (std::ranges::search(data.local.row(page), trim(e.y))
                        .empty()) {
                  v.flags |= bit(11);
                  break;
                }
              }
            }
            if (e.table == 1)
              v.flags |= bit(9);
            if (e.table == 2) {
              v.flags |= bit(8);
              if (e.level == 1)
                v.flags |= bit(7);
            }
            if (e.table == 3)
              v.flags |= bit(5);
            if (e.table == 4)
              v.flags |= bit(6);
          }
        }
      }
    }
  }
};
struct Restricted {
  const Sources &data;
  const Lexicon &links;
  const Words &strong;
  Writer writer;
  Restricted(const Sources &d, const Lexicon &lex, const Words &s)
      : data(d), links(lex), strong(s), writer(d, lex) {}
  void write(Text prefix, Id at, const Receipt &e, Output &out) {
    if (prefix.size() <= std::max(e.width, Id(2)))
      return;
    std::array<Nomination, narrow_rules> winners{};
    auto suffix = data.other.empty();
    for (Id r = 0; r <= 2 && r + 1 < prefix.size(); ++r) {
      if (r && !data.other.extend(suffix, prefix[prefix.size() - r]))
        break;
      if (r != 2 && e.link == no_word)
        continue;
      auto visible = prefix.first(prefix.size() - r);
      for (Id n = 1; n <= 3 && n < visible.size() &&
                     n + std::max(e.width, Id(2)) <= prefix.size();
           ++n) {
        auto it = links.by_y.find(phrase(visible.last(n)));
        if (it == links.by_y.end())
          continue;
        auto left = visible.first(visible.size() - n);
        for (Id i : it->second) {
          auto &link = links.links[i];
          if (link.table && (link.table != 4 || r != 2))
            continue;
          if (!link.table && r != 2 && !strong.at(i))
            continue;
          Nominations candidate{};
          writer.offer(candidate, left, prefix.last(r), suffix, e.width, i);
          if (link.table == 4) {
            winners[r2_skip].consider(candidate[skip]);
            continue;
          }
          auto &choice = candidate[third];
          if (!choice.active())
            continue;
          if (r == 2)
            for (Id level = link.level - 1; level < 3; ++level)
              winners[level].consider(choice);
          if (strong.at(i) & 1) {
            winners[initial].consider(choice);
            winners[initial_0 + r].consider(choice);
          }
          if (strong.at(i) & 2) {
            winners[final].consider(choice);
            winners[final_0 + r].consider(choice);
          }
        }
      }
    }
    StrictResult value{at, e.origin[literal], e.width};
    value.origin.fill(value.literal_site);
    bool emit = false;
    for (Id rule = 0; rule < narrow_rules; ++rule) {
      auto &winning = winners[rule];
      if (!winning.active())
        continue;
      auto v = writer.votes.read({}, winning.sites);
      if (!v.majority())
        continue;
      value.origin[rule] = v.site;
      emit = true;
    }
    require(value.origin[r2_third] == e.origin[two_after],
            "R2 decision mismatch");
    if (emit)
      out.add(value);
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, prompts and edition");
  Path index(argv[1]), dir(argv[2]);
  std::string side = argv[3];
  Sources data(index, side);
  Lexicon links(index, side == "simple");
  auto strong = read<Id>(index / "strong");
  Rows prompts(dir / "given");
  std::ifstream answers(dir / "answers", std::ios::binary);
  answers.exceptions(std::ios::badbit | std::ios::failbit);
  Ties ties(data, links, strong);
  Restricted strict(data, links, strong);
  Output narrow(dir / "narrow"), tied(dir / "tied");
  for (Id page = 0; page < prompts.pages(); ++page) {
    auto row = prompts.row(page);
    for (Id i = 0; i < row.size(); ++i) {
      Receipt e{};
      answers.read(reinterpret_cast<char *>(&e), sizeof(e));
      Id at = prompts.starts[page] + i;
      ties.collect(row.first(i + 1), at, e);
      strict.write(row.first(i + 1), at, e, narrow);
    }
  }
  narrow.close();
  ties.witness();
  for (auto &tie : ties.rows)
    tied.add(tie.choose());
  tied.close();
  std::cout << ties.rows.size() << " eligible ties, " << prompts.tokens()
            << " openings\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
