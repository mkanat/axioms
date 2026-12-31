// Inputs are hypothetical spans, cached training answers and pre-existing
// ordinary votes. The uncompleted paragraphs are unavailable to this step.
#include "../../../combined/prior.hpp"
#include "rules.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace force;

struct Hash {
  size_t operator()(Span s) const {
    size_t code = s.size();
    for (Id x : s)
      code = (code ^ x) * 0x9e3779b185ebca87ULL;
    return code ^ (code >> 32);
  }
};
struct Equal {
  bool operator()(Span a, Span b) const { return std::ranges::equal(a, b); }
};
struct Cache {
  File<Id> keys;
  File<Evidence> values;
  std::unordered_map<Span, size_t, Hash, Equal> table;
  explicit Cache(const Path &folder)
      : keys(folder / "questions"), values(folder / "answers") {
    auto data = keys.view();
    table.reserve(values.size());
    for (size_t i = 0; i < values.size(); ++i) {
      require(!data.empty() && data[0] >= 7 && data[0] <= 36 &&
                  data[0] < data.size(),
              "Bad cache");
      require(table.emplace(data.subspan(1, data[0]), i).second,
              "Duplicate cache key");
      data = data.subspan(data[0] + 1);
    }
    require(data.empty(), "Extra cache keys");
  }
  Evidence lookup(Span key) const {
    // No policy may use the absence of a key or its position in this table.
    auto e = values[table.at(key)];
    e.check(key.size() - 6);
    return e;
  }
};

struct Changes {
  File<Written> answers;
  size_t at = 0;
  explicit Changes(const Path &file) : answers(file) {}
  Reply given(Id n, Reply ordinary) {
    while (at < answers.size() && answers[at].number < n)
      ++at;
    return at < answers.size() && answers[at].number == n ? answers[at].proposal
                                                          : ordinary;
  }
};

struct Proposals {
  Changes combined, history, strong;
  Proposals(const Path &folder, const std::string &type)
      : combined(folder / ("combined." + type)),
        history(folder / ("history." + type)),
        strong(folder / ("strong." + type)) {}
  void fill(Trial &t, Id start, Reply one) {
    t.ordinary[start + Combined] = take(combined.given(t.n, one), t.h, 0);
    t.ordinary[start + History] = take(history.given(t.n, one), t.h, 0);
    t.ordinary[start + Strong] = take(strong.given(t.n, one), t.h, 0);
    t.ordinary[start + One] = take(one, t.h, 0);
  }
};

struct Write {
  Cache cache;
  File<combined::Prior> prior;
  Proposals whole, column;
  Binary out;
  Id count{}, pairs{};
  Write(const Path &answers, const Path &votes, const Path &dest)
      : cache(answers), prior(votes / "prior"), whole(votes, "six"),
        column(votes, "next"), out(dest) {}
  void publish(Id n, Id h, std::span<const Site> sites) {
    Trial t{};
    t.n = n;
    t.h = h;
    whole.fill(t, 0, prior[n].one);
    column.fill(t, NW, prior[n].column);
    decide(t, sites);
    out.add(t);
    ++count;
  }
  void run(Span data) {
    std::vector<Site> sites;
    Id n = 0, h = 0, overlap = 0;
    while (!data.empty()) {
      require(data.size() >= 11, "Incomplete candidate");
      Id q = data[0], k = data[1], d = data[2], head = data[3];
      require((k == 3 || k == 5) && d + k >= 6 && d <= 30 && head <= 1 &&
                  data.size() >= d + 10,
              "Bad candidate");
      auto span = data.subspan(4, d + 6);
      require(std::ranges::equal(span.first(6), span.last(6)) &&
                  std::ranges::find(span, 0u) == span.end(),
              "Malformed occurrence");
      if (!sites.empty() && (n != q || h != k || overlap != (d < 6))) {
        require(n < q || (n == q && (h < k || (h == k && overlap && d >= 6))),
                "Out-of-order request");
        publish(n, h, sites);
        sites.clear();
      }
      n = q;
      h = k;
      overlap = d < 6;
      Reply g;
      std::copy_n(span.begin(), 6, g.begin());
      if (!sites.empty())
        require(std::ranges::equal(Span(g).first(k),
                                   Span(sites.front().g).first(k)),
                "Conflicting beginnings");
      sites.push_back({d, head, g, cache.lookup(span)});
      data = data.subspan(10 + d);
      ++pairs;
    }
    if (!sites.empty())
      publish(n, h, sites);
    out.close();
    std::cout << pairs << " candidate placements, " << count << " questions\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected questions, training answers, votes and output");
  File<Id> requests(argv[1]);
  Write w(argv[2], argv[3], argv[4]);
  w.run(requests.view());
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
