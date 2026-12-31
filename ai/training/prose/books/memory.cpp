// Keep the exact article-history votes, including ties and earliest positions.
// The large books need incremental counts for common shorter alignments.
#include "../history/origins.hpp"
#include "evidence.hpp"
#include <memory>

using namespace history;

namespace {
using books::depths;
using books::Recent;
using books::Support;

struct Outcome {
  Reply result;
  Support backing;
};

struct Election {
  // One entry per distinct reply prefix. The root is the empty prefix.
  // A terminal entry has either reached End or reached six real positions.
  struct Entry {
    Id n = 0, earliest = 0, latest = 0, next = 0;
    Winner mode;
  };
  std::vector<Entry> prefixes{1};
  std::unordered_map<Wide, Id> edges;
  Winner whole;
  Id last_row = missing, rows = 0, counted = 0;

  void include(View text, Site s) {
    rows += s.row != last_row;
    last_row = s.row;
    Id parent = 0;
    for (Id word : read(text, s.position)) {
      Wide key = (Wide(parent) << 32) | word;
      auto [it, fresh] = edges.try_emplace(key, prefixes.size());
      Id child = it->second;
      if (fresh)
        prefixes.push_back({0, s.position, 0, 0, {}});
      auto &c = prefixes[child];
      c.latest = s.position;
      auto &p = prefixes[parent];
      if (p.mode.better(++c.n, c.earliest))
        p.next = child;
      parent = child;
      if (!word)
        break;
    }
    whole.better(prefixes[parent].n, prefixes[parent].earliest);
  }

  Outcome current(View text, Id width, const std::vector<Site> &sites) {
    while (counted < sites.size())
      include(text, sites[counted++]);
    Reply reply{width,
                counted,
                rows,
                whole.first,
                whole.votes,
                0,
                prefixes[0].mode.votes,
                whole.tie};
    for (Id j = 0; prefixes[j].next; j = prefixes[j].next) {
      if (prefixes[j].mode.tie)
        reply.flags |= j ? 2 : 6;
      reply.column = prefixes[j].mode.first;
    }
    const auto &first = prefixes[prefixes[0].next];
    return {reply, {first.earliest, first.latest}};
  }
};

// Retain all occurrences in order. Only a frequently observed suffix needs
// another level of indexing. Classify new sites by the preceding Mass once,
// the first time a longer opening actually looks there.
struct Group {
  std::vector<Site> sites;
  std::unordered_map<Id, Group> longer;
  std::unique_ptr<Election> ballot;
  Id moved = 0;
  Group *extend(View text, Id width, Id word) {
    while (moved < sites.size()) {
      Site s = sites[moved++];
      Id prior = text[s.position - width];
      if (prior)
        longer[prior].sites.push_back(s);
    }
    auto it = longer.find(word);
    return it == longer.end() ? nullptr : &it->second;
  }
};

struct Directory {
  static constexpr Id limit = 64;
  std::unordered_map<Id, Group> seen;
  Match widest;
  Vote voter;
  void add(View text, Id begin, Id stop, Id row) {
    for (Id p = begin; p < stop; ++p)
      seen[text[p]].sites.push_back({p, row});
  }
  Outcome query(View text, View prefix, Id earliest = 0) {
    auto it = seen.find(prefix.back());
    if (it == seen.end() || it->second.sites.back().row < earliest)
      return {};
    Group *group = &it->second;
    Id width = 1;
    while (group->sites.size() > limit) {
      Group *next =
          width == prefix.size()
              ? nullptr
              : group->extend(text, width, prefix[prefix.size() - width - 1]);
      if (!next || next->sites.back().row < earliest) {
        if (group->sites[0].row < earliest)
          break;
        if (!group->ballot)
          group->ballot = std::make_unique<Election>();
        return group->ballot->current(text, width, group->sites);
      }
      ++width;
      group = next;
    }
    widest.reset();
    auto start =
        std::ranges::lower_bound(group->sites, earliest, {}, &Site::row);
    for (auto at = start; at != group->sites.end(); ++at) {
      Site s = *at;
      Id w = width;
      while (w < prefix.size() &&
             text[s.position - w] == prefix[prefix.size() - w - 1])
        ++w;
      widest.add(w, s);
    }
    Reply result = voter.tally(text, widest, {});
    Support backing;
    for (Site s : widest.sites)
      if (text[s.position + 1] == text[result.column + 1]) {
        if (!backing.first)
          backing.first = s.position;
        backing.last = s.position;
      }
    return {result, backing};
  }
};

void permute(std::vector<Id> &data, const Input &in, Id r) {
  // The same permutation as ../history/local.cpp, applied after the last cut.
  std::vector<Id> indices;
  for (Id p = in.first(r); p <= in.stop(r); ++p) {
    Id w = in.text[p];
    if (in.letters[w])
      indices.push_back(p);
    data.push_back(w);
  }
  Wide state = r;
  for (Id i = indices.size(); i > 1; --i) {
    state = mix(state);
    std::swap(data[indices[i - 1]], data[indices[state % i]]);
  }
}

void write(const Files &f, const Input &in, const std::string &source) {
  // A single directory suffices for J. At the end of each paragraph, add
  // just the origins whose replies would have required the unknown End.
  Directory directory;
  const bool within = source == "p" || source == "j";
  const bool shuffle = source == "s";
  std::vector<Id> permuted{0, 0};
  prose::Binary out(f.path(source));
  std::unique_ptr<prose::Binary> windows;
  if (source == "j")
    windows = std::make_unique<prose::Binary>(f.path("recent"));
  Id initial = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    if (in.initial(r))
      initial = r;
    if (source == "p" || in.initial(r))
      directory.seen.clear();
    Id begin = in.first(r), added = begin;
    for (Id p = begin; p < in.stop(r); ++p) {
      auto visible = in.text.first(p + 1);
      if (within && p - begin >= horizon) {
        directory.add(visible, added, p + 1 - horizon, r);
        added = p + 1 - horizon;
      }
      View prefix = visible.subspan(begin);
      auto full = directory.query(shuffle ? View(permuted) : visible, prefix);
      out.add(full.result);
      if (windows) {
        Recent recent;
        recent.backing = full.backing;
        for (Id k = 0; k < depths.size(); ++k)
          recent.votes[k] =
              r - initial <= depths[k]
                  ? full.result
                  : directory.query(visible, prefix, r - depths[k]).result;
        windows->add(recent);
      }
    }
    if (source == "p")
      continue;
    if (shuffle)
      permute(permuted, in, r);
    auto complete = shuffle ? View(permuted) : in.text.first(in.stop(r) + 1);
    directory.add(complete, added, in.stop(r), r);
  }
  out.close();
  if (windows)
    windows->close();
  if (shuffle) {
    prose::Binary mixed(f.path("permuted"));
    for (Id word : permuted)
      mixed.add(word);
    mixed.close();
  }
}

void verify(const Files &f, const Input &in) {
  // Exhaustive comparison with the article writer. Use on small fixtures.
  File<Id> mixed(f.path("permuted"));
  File<Recent> recent(f.path("recent"));
  File<Reply> e(f.path("e")), p(f.path("p")), j(f.path("j")), s(f.path("s"));
  Direct baseline;
  Positions shuffled;
  Id i = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    if (in.initial(r)) {
      baseline.reset();
      shuffled.seen.clear();
    }
    baseline.start();
    Id first = in.first(r), stop = in.stop(r);
    for (Id q = first; q < stop; ++q, ++i) {
      auto visible = in.text.first(q + 1);
      Local actual = baseline.observe(visible, first, r);
      auto check = [i](Reply a, Reply b) {
        using Fields = std::array<Id, 8>;
        require(std::bit_cast<Fields>(a) == std::bit_cast<Fields>(b),
                "Different local ballots at " + std::to_string(i));
      };
      check(e[i], actual.prior);
      check(p[i], actual.same);
      check(j[i], actual.both);
      Support expected;
      for (const auto *m : {&baseline.earlier, &baseline.within})
        if (m->width == actual.both.width)
          for (auto site : m->sites)
            if (visible[site.position + 1] == visible[actual.both.column + 1]) {
              if (!expected.first)
                expected.first = site.position;
              expected.last = site.position;
            }
      require(expected == recent[i].backing, "Wrong +1 support");
      for (Id k = 0; k < depths.size(); ++k) {
        Match prior;
        auto prefix = visible.subspan(first);
        if (auto it = baseline.prior.seen.find(prefix.back());
            it != baseline.prior.seen.end())
          for (auto site : it->second) {
            if (r - site.row > depths[k])
              continue;
            Id w = 1;
            while (w < prefix.size() &&
                   visible[site.position - w] == visible[q - w])
              ++w;
            prior.add(w, site);
          }
        check(recent[i].votes[k],
              baseline.voter.tally(visible, prior, baseline.within));
      }
      check(s[i], baseline.other(visible.subspan(first),
                                 mixed.view().first(first), shuffled));
    }
    baseline.prior.add(in.text.first(stop + 1), first, stop, r);
    shuffled.add(mixed.view().first(stop + 1), first, stop, r);
  }
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split output verify");
  Files f(argv[1], argv[2], argv[3], argv[3]);
  Input in(f);
  for (auto source : {"e", "p", "j", "s"})
    write(f, in, source);
  if (std::stoi(argv[4]))
    verify(f, in);
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
