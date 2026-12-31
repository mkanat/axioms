// Read the visible text in position order. No official decision, overlap
// table, future Mass or length of the current paragraph enters a choice.
#include "tables.hpp"
namespace {
using namespace audit;
struct Vote {
  const Six &def;
  bool whole;
  std::array<Six, writers> replies{};
  std::uint16_t mask = 0;

  bool different(const Six &a, const Six &b) const {
    return whole ? a != b : a[0] != b[0];
  }
  void offer(Writer k, const Six &s, bool allowed = true) {
    if (allowed && different(def, s)) {
      replies[k] = s;
      mask |= 1u << k;
    }
  }
  Route compare(const Six &chosen_literal) {
    replies[one] = def;
    replies[strong] = chosen_literal;
    Writer choice = chosen_literal == def ? one : strong, other = one;
    std::uint16_t eligible = mask;
    if (eligible && chosen_literal.front() != 0) {
      choice = Writer(std::countr_zero(eligible));
      eligible &= eligible - 1;
    }
    while (eligible) {
      auto candidate = Writer(std::countr_zero(eligible));
      if (different(replies[choice], replies[candidate])) {
        other = candidate;
        break;
      }
      eligible &= eligible - 1;
    }
    return {mask, choice, other};
  }
};

struct Common {
  Ledger swap, tie, partner;
  explicit Common(const Paths &p)
      : swap(p.file("history", "J-rest")), tie(p.file("history", "J-both")),
        partner(p.file("partners", "agreement")) {}
  void finish() const {
    swap.finish();
    tie.finish();
    partner.finish();
  }
};

class Question {
  bool whole;
  Ledger best, move, direct, first, many;
  Write chosen, challenger;
  std::array<Id, writers> totals{};
  Id saved = 0, rivals = 0;

public:
  explicit Question(const Paths &p, bool six)
      : whole(six), best(p.strong(six)),
        move(p.file("returns/support",
                    six ? "whole.replies" : "column.replies")),
        direct(p.file("history", six ? "sixchange" : "change")),
        first(p.file("opening", six ? "primary" : "column")),
        many(p.file("joint", six ? "six" : "next")),
        chosen(p.output / (six ? "replay.six" : "replay.next")),
        challenger(p.output / (six ? "runner.six" : "runner.next")) {}

  Route write(Id n, Id limit, Words prompt, bool initial, const Six &standard,
              const Six &column, const Six &slot, const Six &tie,
              const Six &partner) {
    Vote v{standard, whole};
    bool compatible = column == standard;
    v.offer(both, tie, compatible);
    v.offer(joint, many.resolve(n, limit, standard));
    v.offer(agreement, partner, !whole);
    v.offer(rest, slot, compatible);
    v.offer(opening, first.resolve(n, limit, standard), initial);
    auto local = direct.resolve(n, limit, standard);
    bool repeated =
        prompt.size() >= 6 && std::ranges::equal(prompt.last(6), local);
    v.offer(history, local, !repeated);
    v.offer(confirmed, move.resolve(n, limit, standard));
    auto r = v.compare(best.resolve(n, limit, standard));
    ++totals[r.source];
    if (v.replies[r.source] != standard) {
      chosen.add(Receipt{n, v.replies[r.source]});
      ++saved;
    }
    if (r.other != one) {
      challenger.add(Receipt{n, v.replies[r.other]});
      ++rivals;
    }
    return r;
  }

  void finish() {
    for (auto d : {&best, &move, &direct, &first, &many})
      d->finish();
    chosen.finish();
    challenger.finish();
    std::cout << (whole ? "six" : "next") << '\t' << saved << '\t' << rivals;
    for (Id n : totals)
      std::cout << '\t' << n;
    std::cout << '\n';
  }
};

void replay(const Paths &p) {
  Input source(p);
  Common c(p);
  Question next(p, false), six(p, true);
  Write routes(p.output / "routes");
  Id row = 0, n = 0, begin = 2;
  for (Id pos = 2; pos < source.text.size(); ++pos) {
    Id token = source.text[pos];
    if (!token) {
      need(pos > begin, "Empty paragraph");
      begin = pos + 1;
      ++row;
      continue;
    }
    need(token < source.limit(), "Bad supplied Mass");
    auto prefix = source.text.view().subspan(begin, pos + 1 - begin);
    bool initial = !row || source.pages[row - 1] != source.pages[row];
    auto &ballot = source.one_record[n];
    Six a = after(source.train.view(), ballot[3]);
    Six b = after(source.train.view(), ballot[5]);
    need((ballot[0] > 0) == (a != blank) && (a == blank) == (b == blank),
         "Inconsistent One answer");
    auto slot = c.swap.resolve(n, source.limit(), b);
    auto tie = c.tie.resolve(n, source.limit(), b);
    auto ally = c.partner.resolve(n, source.limit(), b);
    Routes r{
        next.write(n, source.limit(), prefix, initial, b, b, slot, tie, ally),
        six.write(n, source.limit(), prefix, initial, a, b, slot, tie, ally)};
    routes.add(r);
    ++n;
  }
  need(row == source.pages.size() && n == source.one_record.size(),
       "Lost positions");
  c.finish();
  routes.finish();
  std::cout << "question\tchanged\tconflicts";
  for (auto label : names)
    std::cout << '\t' << label;
  std::cout << '\n';
  next.finish();
  six.finish();
}
} // namespace
int main(int argc, char **argv) try {
  replay(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
