#include "../channel.hpp"
#include "choose.hpp"

namespace {
using namespace breadth;

struct Decision {
  Answers answers;
  Seq events;

  void issue() const {
    for (size_t i = 0; i < events.size(); ++i)
      std::cout << (i ? " " : "") << events[i];
    for (auto &[rule, words] : answers)
      emit(rule, words);
    std::cout << std::endl;
  }
  void paired(const Rows &rows, Span prefix, const Written &fallback,
              Variant m) {
    bool raw_text = m == raw;
    std::string tag = raw_text ? "_raw" : "";
    auto full = filter(rows.pages, m, {}, Filter::all);
    auto group = filter(rows.pages, m, prefix, Filter::all);
    events.push_back(Id(group.size()));
    auto vote = [&](const Pool &p, Count weight = Count::pages) {
      return rows.elect(p, weight, fallback);
    };
    auto ordinary = vote(group);
    answers[raw_text ? "unaltered" : "broad"] = ordinary;
    if (!raw_text && prefix.empty())
      answers["original"] =
          group.empty() ? fallback
                        : Written{whole(group).p->text[raw], ordinary.donor};

    auto linked = rows.prefer(group, Prefer::linked);
    auto common = rows.prefer(group, Prefer::common);
    answers["linked" + tag] = vote(linked);
    answers["common" + tag] = vote(common);
    answers["positions" + tag] = vote(group, Count::positions);
    answers["origins" + tag] = vote(group, Count::origins);
    answers["linked_positions" + tag] = vote(linked, Count::positions);
    answers["common_positions" + tag] = vote(common, Count::positions);
    answers["serial" + tag] = group.empty() ? fallback : column(group);
    answers["parallel" + tag] = parallel(group, fallback);
    answers["reopen" + tag] = reopen(full, prefix, fallback);
    if (prefix.empty())
      return;
    Pool back, moved;
    if (group.empty()) {
      back = tail(full, prefix);
      moved = edge(full, rows, prefix);
    }
    events.push_back(Id(back.size()));
    events.push_back(Id(moved.size()));
    auto last = suffix(back, ordinary);
    auto turn = suffix(moved, ordinary);
    auto both = moved.empty() ? last : turn;
    answers["tail" + tag] = last;
    answers["edge" + tag] = turn;
    answers["both" + tag] = both;
    answers["close" + tag] = group.empty() && moved.empty() && back.empty()
                                 ? Written{{}, missing}
                                 : both;
  }

  Decision(const Rows &rows, Span known, const Written &literal) {
    events.push_back(Id(rows.pages.size()));
    auto ask = [&](Variant m, Filter how = Filter::all) {
      auto pool = filter(rows.pages, m, known, how);
      return rows.elect(pool, Count::pages, literal);
    };
    answers["shared"] = ask(raw, Filter::widest);
    answers["repeated"] = ask(repeated, Filter::widest);
    answers["wider"] = ask(repeated);
    answers["three"] = ask(tri);
    answers["displaced"] = ask(shift);
    if (!known.empty())
      answers["stop"] = Written{{}, missing};
    paired(rows, known, literal, raw);
    paired(rows, known, literal, less);
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training index");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Data data(argv[1]);
  Literal literal(data);
  Rows aligned(data);
  Request q;
  while (q.read()) {
    aligned.load(q.prompt);
    Decision(aligned, q.known, literal.ask(q.known).largest).issue();
  }
  require(std::cin.eof(), "Request error");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
