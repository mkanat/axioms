// Only this second program accepts the author's later positions for
// full-coverage scores. It checks request identity and all stopping rules.
#include "stats.hpp"
namespace {
using namespace prose_pair;
using View = std::array<Row, methods>;
using Small = std::array<Id, six>;
using Replies = std::array<Small, real_methods.size()>;
constexpr Id none = UINT32_MAX;
template <class T> void read(std::ifstream &in, T &record) {
  static_assert(std::is_trivially_copyable_v<T>);
  in.read(reinterpret_cast<char *>(&record), sizeof(record));
  check(in.good(), "Truncated decisions");
}
Id length(Row x) {
  Id n = 0;
  while (n < x.size() && x[n] && x[n] != pass)
    ++n;
  return n;
}
struct Reader {
  std::ifstream points, series, trace;
  bool dense;
  Answer one;
  Replies all;
  std::array<Id, 46> facts;
  explicit Reader(const std::string &p)
      : points(p + ".point", std::ios::binary),
        series(p + ".six", std::ios::binary),
        trace(p + ".trace", std::ios::binary),
        dense(std::filesystem::file_size(p + ".six") > 0) {
    check(points && series && trace, "Missing answers");
  }
  View get(Id page, Id cut, size_t vocabulary) {
    std::array<Id, 2> head{};
    read(points, head);
    check(head[0] == page && head[1] == cut, "Different request order");
    read(points, one.word);
    read(trace, facts);
    View rows;
    for (Id m = 0; m < methods; ++m)
      rows[m] = Row(&one.word[m], 1);
    if (dense) {
      read(series, all);
      for (Id i = 0; i < real_methods.size(); ++i) {
        auto id = real_methods[i];
        rows[id] = all[i];
        check(all[i][0] == one.word[id], "Feedback changed the first decision");
      }
    }
    for (auto row : rows) {
      bool done = false;
      for (auto w : row) {
        check(w == pass || (!done && w < vocabulary && w != start),
              "Invalid word or extra answer after End");
        done |= w == pass || w == end;
      }
    }
    return rows;
  }
  void finish() {
    for (auto in : {&points, &series, &trace})
      check(in->peek() == EOF, "Excess decisions");
  }
};
struct Assessment {
  Reader receipts;
  Alphabet abc;
  Books training;
  std::optional<Search> index;
  Table tables;
  std::vector<uint8_t> letters;
  std::string root;
  std::vector<std::vector<bool>> changes;
  explicit Assessment(const std::string &name, const Path &data)
      : receipts(name), root(name) {
    std::ifstream masses(name + ".words");
    std::string word;
    for (Id i = 0; i < 2; ++i)
      check(bool(std::getline(masses, word)) && word.empty(),
            "Invalid boundaries");
    while (std::getline(masses, word)) {
      auto n = abc.mass.size();
      check(!word.empty() && abc.id(word) == n, "Duplicate Mass");
    }
    std::ifstream alphabet(name + ".alpha", std::ios::binary);
    letters.resize(abc.mass.size());
    alphabet.read(reinterpret_cast<char *>(letters.data()), letters.size());
    check(alphabet.good() && alphabet.peek() == EOF,
          "Missing spelling classes");
    auto size = abc.mass.size();
    training = train(data, abc);
    check(size == abc.mass.size(), "Unexpected training Mass");
    index.emplace(training);
  }
  void add(std::string_view label, const Observation &obs, const View &rows,
           Method m, Method b) {
    bool complete = rows[m].size() == six && rows[b].size() == six;
    auto a = rows[m], other = rows[b];
    if (!complete) {
      a = a.first(1);
      other = other.first(1);
    }
    tables.row(label, m, b).add(obs, a, other, complete);
  }
  void score(Id page, Row a, Row b) {
    bool shared = index->long_match(a) || index->long_match(b);
    bool whole = contained(a, b);
    Id changed = none, first = none;
    for (Id cut = 0; cut <= b.size(); ++cut) {
      auto e = receipts.get(page, cut, abc.mass.size());
      Row prefix = b.first(cut), goal = b.subspan(cut);
      if (cut && changed == none &&
          (cut > a.size() || prefix.back() != a[cut - 1]))
        changed = cut;
      if (cut && first == none && e[paired][0] != e[base][0])
        first = cut;
      Id n = goal.size(), mask = 0;
      bool alpha = false;
      if (n >= six) {
        auto h = goal.first(six);
        mask = (index->includes(h) ? old_training : 0) |
               (contained(a, h) ? old_source : 0) |
               (contained(prefix, h) ? old_opening : 0);
        alpha = std::ranges::all_of(h, [&](Id x) { return bool(letters[x]); });
      }
      Observation obs{page, cut,    0,    n,      mask,  a,
                      b,    prefix, goal, shared, !mask, alpha};
      std::string_view tag = cut ? "all" : "start";
      for (Id i = 0; i < methods; ++i)
        add(tag, obs, e, Method(i), base);
      auto pair = [&](std::string_view section) {
        for (auto m : {copy, target, base})
          add(section, obs, e, paired, m);
      };
      for (auto m : {copy, target, paired, base})
        if (receipts.dense) {
          auto size = length(e[m]);
          tables.seen[{tag, m}].add(obs, e[m], *index, size);
        }
      if (!cut)
        continue;
      for (auto methods : {std::pair{paired, copy},
                           std::pair{paired, target},
                           std::pair{paired, direct},
                           std::pair{paired, marked},
                           std::pair{paired, strict},
                           std::pair{vote, literal},
                           std::pair{vote, donor},
                           std::pair{marked, revert},
                           std::pair{edges, fixed},
                           std::pair{lex2, lex1},
                           std::pair{lex3, lex2},
                           std::pair{vote, literal_major},
                           std::pair{merge, vote},
                           std::pair{retreat, vote},
                           std::pair{reverse, vote},
                           std::pair{paired, vote},
                           std::pair{paired, literal},
                           std::pair{paired, literal_major},
                           std::pair{paired, donor},
                           std::pair{paired, only1},
                           std::pair{paired, only2},
                           std::pair{paired, only3},
                           std::pair{paired, finish_source},
                           std::pair{paired, finish_train},
                           std::pair{concur, concur_literal},
                           std::pair{concur, concur_donor},
                           std::pair{concur, concur_one},
                           std::pair{concur, concur_swap},
                           std::pair{concur, concur_stay}}) {
        add(tag, obs, e, methods.first, methods.second);
      }
      if (!shared)
        pair("clear");
      pair(whole ? "whole_source" : "incomplete_source");
      if (shared)
        pair("same_run");
      if (changed == cut)
        pair("first_disagreement");
      if (first == cut)
        pair("first_intervention");
      if (changed <= cut)
        pair("already_different");
      if (changed == none)
        pair("still_matching");
      if (cut == 4)
        pair("four");
      if (cut == 8)
        pair("eight");
      if (n >= six) {
        if (!mask)
          pair("new_six");
        if (!mask && !shared)
          pair("new_clear");
        if (mask & old_source)
          pair("in_source");
        else
          pair("outside_source");
        if (!(mask & old_training))
          pair("outside_training");
      }
      if (receipts.facts[1] < cut)
        pair("missing_last");
      if (receipts.facts[8])
        pair("joined_interval");
      if (receipts.facts[40]) {
        add("dictionary", obs, e, lex3, base);
        add("dictionary", obs, e, lex3, lex1);
        add("dictionary", obs, e, extended, marked);
        for (auto m : {lex1, lex2, lex_missing, lex_mutual, lex_strict})
          add("dictionary", obs, e, m, base);
      }
    }
  }
  void run(const Path &questions) {
    std::ifstream data(questions);
    check(data.good(), "Missing reference");
    size_t size = abc.mass.size();
    Id page = none;
    Words a, b;
    auto complete = [&]() {
      if (page == none)
        return;
      check(!a.empty() && !b.empty() && abc.mass.size() == size,
            "Missing text or unrecognized words");
      score(page, a, b);
    };
    for (std::string line; std::getline(data, line);) {
      auto [which, value] = pair_text(line);
      if (which == "+")
        b.push_back(abc.id(value));
      else {
        complete();
        Id next = std::stoul(which);
        check(page == none || next > page, "Wrong article order");
        page = next;
        a = abc.read(value);
        b.clear();
      }
    }
    check(data.eof() && page != none, "Empty or missing questions");
    complete();
    receipts.finish();
    tables.output(root);
  }
};
} // namespace
int main(int argc, char **argv) try {
  check(argc == 4, "Expected prefix, paired training rows, questions");
  Assessment job(argv[1], argv[2]);
  job.run(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
