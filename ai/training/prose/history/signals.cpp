// Compare both directions of each matched choice on the very same requests.
#include "clues.hpp"
#include "evaluate.hpp"
#include <map>
using namespace history;
using namespace history::clues;

struct Choice {
  File<prose::Written> ledger;
  size_t at = 0;
  explicit Choice(Path path) : ledger(path) {}
  Tail answer(Id n, const Tail &fallback) {
    return at < ledger.size() && ledger[at].number == n ? ledger[at++].proposal
                                                        : fallback;
  }
};

struct Signals {
  File<Record> records;
  File<Id> counts;
  Choice any, full;
  size_t i = 0;
  std::map<std::string, Pair> groups;
  std::map<std::string, Id> first;
  explicit Signals(const Files &f)
      : records(f.source("clues")), counts(f.index() / "counts"),
        any(f.source("T-any")), full(f.source("J-full")) {}
  Id frequency(Id x) const { return counts[x + 1] - counts[x]; }

  void observe(Id n, Id p, Exposure e, const Target &t, const Ballot &one,
               const Evaluation &input) {
    Tail common = any.answer(n, one.column), whole = full.answer(n, one.column);
    Id used = 0;
    while (i < records.size() && records[i].number == n) {
      const auto &q = records[i++];
      Id k = q.position;
      require(k && k < horizon && q.methods && q.methods < 16 &&
                  !(used & q.methods) && one.reply.count() >= 2 &&
                  (one.reply.flags & 4),
              "Invalid clue record");
      used |= q.methods;
      Result earlier(read(input.original.view(), q.earlier), t);
      Result later(read(input.original.view(), q.later), t);
      auto &a = earlier.answer, &b = later.answer;
      auto &in = input.in;
      require(!(q.mask[E] & 65) && !(q.mask[P] & 65) && in.letters[a[0]] &&
                  in.letters[b[0]] && in.letters[a[k]] && in.letters[b[k]] &&
                  a[0] != b[0] && a[k] != b[k] && a[k] != a[0] &&
                  b[k] != b[0] && b[k] != a[0] && a[k] != b[0] &&
                  matched(frequency(a[k]), frequency(b[k])) &&
                  matched(frequency(a[0]), frequency(b[0])),
              "Unmatched clues or observed first Mass");
      if (q.methods & 1)
        groups["available"].add(t, later, earlier);
      for (Id source = 0; source < sources; ++source) {
        bool seek = q.methods & (2u << source);
        if (!q.distinguishes(source)) {
          require(!seek, "No distinguishing clue");
          continue;
        }
        bool last = q.known(source, true);
        auto &chosen = last ? later : earlier;
        auto &other = last ? earlier : later;
        auto &x = chosen.answer;
        auto &y = other.answer;
        bool lower = frequency(x[0]) < frequency(y[0]);
        bool rarer = frequency(x[k]) < frequency(y[k]);
        for (bool search : {false, true}) {
          if (!(search ? seek : q.methods & 1))
            continue;
          std::string name =
              std::string(search ? "seek." : "first.") + "EPU"[source];
          auto compare = [&](std::string suffix) {
            groups[name + suffix].add(t, other, chosen);
          };
          compare("");
          auto compare_ballot = [&](std::string method, const Tail &reply) {
            Result prior(reply, t);
            groups[name + ".over-" + method].add(t, prior, chosen);
            bool replace = y[0] == reply[0];
            if (replace || x[0] == reply[0])
              groups[name + ".in-" + method].add(
                  t, prior, replace ? chosen : prior, replace);
          };
          compare_ballot("One", one.column);
          compare_ballot("T-any", common);
          compare_ballot("J-full", whole);
          if (one.reply.n == 2 * one.reply.first_votes)
            compare(".two-only");
          if (!first.contains(name) || first.at(name) != t.page) {
            first[name] = t.page;
            compare(".article");
          }
          compare(last ? ".later" : ".earlier");
          compare(lower ? ".lower-first" : ".other-first");
          compare(rarer ? ".lower-clue" : ".other-clue");
          if (lower && rarer)
            compare(".both-lower");
          compare(".k" + std::to_string(k + 1));
          compare(one.reply.first_votes > 1 ? ".several" : ".single");
          compare(frequency(x[k]) < 4096 ? ".uncommon" : ".common");
          if (!(q.known(P, false) || q.known(P, true)))
            compare(".absent-P");
          if ((q.seen(E, false) ^ q.seen(E, true)) == (1u << k))
            compare(".alone-E");
          if (q.distinguishes(E) && q.distinguishes(U) &&
              q.known(E, true) != q.known(U, true))
            compare(".opposed");
          if (e.clear && e.separate)
            compare(".separate");
          if (e.visible >= 8 && t.remaining >= 8 && !e.centered &&
              in.letters[t.gold[0]] && in.letters[in.text[p]] &&
              in.letters[in.text[p - 1]])
            compare(".interior");
          if (t.six() && std::none_of(t.gold.begin(), t.gold.end(), [&](Id z) {
                return z == x[k] || z == y[k];
              }))
            compare(".neither-next-six");
        }
      }
    }
    require(!used || (used & 1), "Missing first matched pair");
  }
  void save(const Files &f) {
    require(i == records.size() && any.at == any.ledger.size() &&
                full.at == full.ledger.size(),
            "Unconsumed proposals");
    std::ofstream out(f.path("signals.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    for (auto &[name, row] : groups)
      row.print(out, name);
    out.close();
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Signals study(f);
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &a,
                  const Local &) { study.observe(n, p, e, t, a.one, input); });
  study.save(f);
}
