#pragma once
#include "common.hpp"

namespace reach {
struct Pieces {
  Draws context, target, one, whole, triples;
};
static_assert(sizeof(Pieces) == 5 * sizeof(Draws));

// Prefix numbers name exact runs. A child of P is indexed by (P, next
// Mass). Position zero is reserved for the empty run. Unlike the signed
// cells, a run requires one site witnessing all of its positions at once.
class Runs {
  struct Node {
    Key key;
    Mask seen;
    bool branch;
  };
  std::vector<Id> slots;
  std::vector<Node> nodes;
  Id mask{};

  Id locate(Key k) const {
    Id i = mix(k) & mask;
    while (slots[i] && nodes[slots[i]].key != k)
      i = (i + 1) & mask;
    return i;
  }

  void grow() {
    auto next = std::max<size_t>(1024, 2 * slots.size());
    require(next < missing, "Too many runs");
    mask = next - 1;
    slots.assign(next, 0);
    for (Id i = 1; i < nodes.size(); ++i)
      slots[locate(nodes[i].key)] = i;
  }

  void add(Span s) {
    Id n = 0;
    for (Id x : s) {
      if (nodes.size() * 3 > slots.size() * 2)
        grow();
      auto k = combine(n, x);
      auto j = locate(k);
      if (!slots[j]) {
        nodes[n].branch = true;
        slots[j] = nodes.size();
        nodes.push_back({k, 0, false});
      }
      n = slots[j];
    }
  }

  Draws find(Span s, Span earlier) const {
    Id i = 0;
    for (auto x : s) {
      i = slots[locate(combine(i, x))];
      if (!i)
        throw std::runtime_error("Missing run query");
    }
    Mask m = nodes[i].seen;
    if (std::search(earlier.begin(), earlier.end(), s.begin(), s.end()) !=
        earlier.end())
      m |= local;
    return expand(m);
  }

public:
  explicit Runs(const Questions &questions) {
    nodes.push_back({});
    questions.each([&](const Probe &, const Question &q) {
      q.segments([&](Span s) { add(s); });
    });
    std::cerr << nodes.size() - 1 << " run prefixes, estimate "
              << (nodes.capacity() * sizeof(Node) + slots.size() * sizeof(Id)) /
                     1048576
              << " MiB\n";
  }
  void put(const Id *p, Mask group) {
    Id i = 0;
    for (Id j = 0; j < extent; ++j) {
      Id x = p[j];
      i = slots[locate(combine(i, x))];
      if (!i)
        break;
      auto &site = nodes[i];
      site.seen |= group;
      if (!x || !site.branch)
        break;
    }
  }
  void end(Mask group) {
    Id i = slots[locate(combine(0, 0))];
    if (i)
      nodes[i].seen |= group;
  }
  void finish() const {}
  std::vector<Pieces> answers(const Questions &questions) const {
    std::vector<Pieces> out;
    out.reserve(questions.probes.size());
    Id before = missing;
    Span earlier;
    questions.each([&](const Probe &p, const Question &q) {
      if (p.number != before) {
        before = p.number;
        earlier = questions.given(p);
      }
      auto w = q.words();
      Pieces a{find(w.first(q.k), earlier), find(w.last(q.h), earlier),
               find(w.last(q.h + 1), earlier), find(w, earlier), all};
      q.windows([&](Span s) { a.triples &= find(s, earlier); });
      out.push_back(a);
    });
    return out;
  }
};
} // namespace reach
