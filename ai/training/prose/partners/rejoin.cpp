// Complete an earlier vote one column at a time, keeping the first position
// fixed. Re-enter a donor row, or continue from a different x observation.
#include "common.hpp"
#include <unordered_map>

namespace partners {
struct PromptSet {
  Id number, group, x, n;
  Words original;
};
struct Choice {
  Words words;
  Id active;
};
using Tail = std::array<Id, 7>;
using Rows = std::vector<Tail>;
using Donors = std::vector<Words>;
using Votes = std::unordered_map<Id, Id>;
enum Rule {
  Original,
  One,
  Two,
  Joint,
  Shift,
  Column,
  Strict,
  Bridge,
  Late,
  Last,
  Early,
  N
};
static_assert(sizeof(PromptSet) == 40 && sizeof(Choice) == 28 && N == 11);

struct Occurrences {
  Frequencies freq;
  Map<Id> text, positions;
  Id last = 0;
  Rows result;
  explicit Occurrences(const Layout &data)
      : freq(data), text(data.train / "text"),
        positions(data.train / "positions") {}

  const Rows &read(Id x) {
    require(freq.rare(x), "Need a rare origin");
    if (last != x) {
      result.clear();
      View all = positions.data().subspan(freq.bounds.data()[x], freq.count(x));
      std::vector<Id> sorted(all.begin(), all.end());
      std::sort(sorted.begin(), sorted.end());
      for (Id pos : sorted) {
        Tail w{};
        require(text.data()[pos] == x, "Wrong origin");
        for (Id &v : w)
          if (!(v = text.data()[++pos]))
            break;
        result.push_back(w);
      }
      last = x;
    }
    return result;
  }
};

bool matches(const Words &a, const Words &b, Id at, Id n) {
  return std::equal(a.begin() + at - n, a.begin() + at, b.begin() + at - n);
}

// The last generated Mass is real in every vote. Prior positions cannot
// include End. An x observation can supply End once, never its padding.
Votes additional(const Rows &rows, Id at, Id last, Rule mode) {
  Votes v;
  Id k = at + (mode == Shift);
  for (auto &x : rows)
    if (x[k - 1] && (mode == Column || x[k - 1] == last))
      ++v[x[k]];
  return v;
}

Choice complete(const Words &plan, const Donors &donors, const Rows &rows,
                Rule mode) {
  Choice reply{{plan[0]}, 0};
  auto &w = reply.words;
  for (Id at = 1; at < w.size() && w[at - 1]; ++at) {
    Id length = mode == Strict || mode == Original ? at
                : mode == Two                      ? std::min(at, 2u)
                                                   : 1;
    Votes votes;
    std::vector<Id> order;
    bool rejoin = false;
    for (auto &d : donors) {
      if (!matches(d, w, at, length))
        continue;
      rejoin |= !matches(d, w, at, at);
      if (!votes[d[at]]++)
        order.push_back(d[at]);
    }
    require(!order.empty(), "No witness of the preceding decision");
    Id best = 0, selected = invalid;
    if (mode >= Joint && mode <= Strict) {
      auto extra = additional(rows, at, w[at - 1], mode);
      for (Id v : order) {
        Id score = votes[v] * extra[v];
        if (score > best) {
          best = score;
          selected = v;
        }
      }
      reply.active += best != 0;
    } else
      reply.active += rejoin;
    if (!best)
      for (Id v : order)
        if (votes[v] > best) {
          best = votes[v];
          selected = v;
        }
    require(selected != invalid, "No continuing donor");
    w[at] = selected;
  }
  return reply;
}

Choice resume(const Words &w, const Rows &rows, Rule mode) {
  const Id prefix = mode == Early ? 2 : 3;
  if (!w[prefix - 1])
    return {w, 0};
  const Id shift = mode == Late;
  std::vector<const Tail *> live;
  for (const auto &x : rows) {
    if (x[0] == w[0] || x[prefix - 1 + shift] != w[prefix - 1])
      continue;
    if (mode == Last || x[1 + shift] == w[1])
      live.push_back(&x);
  }
  if (live.empty())
    return {w, 0};
  Choice result{{}, Id(live.size())};
  std::copy_n(w.begin(), prefix, result.words.begin());
  for (Id at = prefix; at < w.size(); ++at) {
    Votes votes;
    for (auto x : live)
      ++votes[(*x)[at + shift]];
    Id best = 0, chosen = 0;
    for (auto x : live) {
      Id v = (*x)[at + shift];
      if (votes[v] > best) {
        best = votes[v];
        chosen = v;
      }
    }
    result.words[at] = chosen;
    if (!chosen)
      break;
    std::erase_if(live,
                  [&](const Tail *x) { return (*x)[at + shift] != chosen; });
  }
  return result;
}

void issue(const Layout &data, const Path &packed, const Path &output) {
  Occurrences contexts(data);
  std::ifstream in(packed, std::ios::binary);
  std::ofstream out(output, std::ios::binary);
  require(in && out, "Missing input or output");
  PromptSet prompt;
  Donors donors;
  Id count[2]{};
  while (consume(in, prompt)) {
    require(prompt.group < 2 && prompt.n && prompt.n <= 256, "Bad donor set");
    ++count[prompt.group];
    donors.resize(prompt.n);
    in.read(reinterpret_cast<char *>(donors.data()), prompt.n * sizeof(Words));
    require(bool(in), "Missing starting donors");
    const auto &rows = contexts.read(prompt.x);
    emit(out, prompt.number);
    emit(out, prompt.group);
    for (Id i = 0; i < N; ++i) {
      auto rule = Rule(i);
      auto v = rule >= Bridge ? resume(prompt.original, rows, rule)
                              : complete(prompt.original, donors, rows, rule);
      require(i || v.words == prompt.original, "Inconsistent starting vote");
      emit(out, v);
    }
  }
  out.close();
  require(bool(out), "Cannot save assembled replies");
  std::cout << count[0] << " two-sided ballots and " << count[1]
            << " changes by agreement\n";
}
} // namespace partners

int main(int argc, char **argv) {
  try {
    partners::require(argc == 4, "Usage: rejoin BASE INPUT OUTPUT");
    partners::issue(partners::Layout(argv[1]), argv[2], argv[3]);
  } catch (const std::exception &e) {
    std::cerr << e.what() << "\n";
    return 1;
  }
}
