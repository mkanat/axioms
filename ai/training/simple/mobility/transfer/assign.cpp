// Infer placements using exchange observations in training texts only.
#include "assign.hpp"
using namespace movement;
namespace {
// Keep the actual positions for removing pages that supplied the dictionary.
struct Witnesses {
  Presence seen;
  std::vector<std::array<Id, 8>> heads;
  std::vector<Pair> prev;
  explicit Witnesses(Id n) : seen(n), heads(n) {}
  void inspect(const Book &b, Phrase x) {
    for (Id z : seen.used)
      heads[z] = {};
    seen.clear();
    prev.clear();
    sites(b, x, [&](Id p) {
      visit(b, p, trim(x).size(), 4, [&](Id offset, Id z) {
        seen.add(z, offset);
        if (!eligible(offset))
          return;
        auto &head = heads[z][offset];
        prev.push_back({p, head});
        head = prev.size();
      });
    });
  }
  void omit(const Sources &data, const Lexicon &table, Id i, Id z, Id offset,
            Id &flags) const {
    bool direct = table.links[i].level == 1;
    auto y = trim(table.links[i].y);
    for (Id k = heads[z][offset]; k; k = prev[k - 1][1]) {
      Id page = data.other.page(prev[k - 1][0]);
      if (table.witnessed(i, page))
        continue;
      flags |= bit(discovery_removed);
      if (direct)
        flags |= bit(one_discovery);
      if (std::ranges::search(data.local.row(page), y).empty()) {
        flags |= bit(unpaired);
        if (direct)
          flags |= bit(one_unpaired);
        return;
      }
    }
  }
};
struct Judge {
  const Sources &source;
  const Lexicon &table;
  std::vector<Id> strong;
  std::vector<Question> questions;
  std::vector<Assignment> answers;
  std::map<Phrase, std::vector<Pair>> required_by;
  Judge(const Sources &d, const Lexicon &t, const Path &index,
        const Path &input)
      : source(d), table(t), strong(read<Id>(index / "strong")),
        questions(read<Question>(input)), answers(questions.size()) {
    for (Id j = 0; j < questions.size(); ++j) {
      auto &q = questions[j];
      require(q.offset < 8 && eligible(q.offset) && q.z[0] != q.z[1] &&
                  q.y[0] != q.y[1],
              "invalid question");
      for (Id k : {0, 1})
        required_by[q.y[k]].push_back({j, k});
    }
  }
  void inspect_y() {
    Presence seen(source.letters.size());
    for (auto &[y, requested] : required_by) {
      seen.inspect(source, y, 4);
      for (auto [j, k] : requested) {
        auto &q = questions[j];
        for (Id a : {0, 1}) {
          Id z = q.z[a];
          require(!seen.found(z, q.offset), "known Y assignment");
          alternative(answers[j].flags[k][a], seen.observed[z], q.offset,
                      y_reversed);
        }
      }
    }
  }
  void inspect_x() {
    std::map<Phrase, Words> lookup;
    for (Id i = 0; i < table.links.size(); ++i) {
      auto &e = table.links[i];
      if (required_by.contains(e.y))
        lookup[e.x].push_back(i);
    }
    Witnesses w(source.letters.size());
    for (auto &[x, links] : lookup) {
      w.inspect(source.other, x);
      for (Id i : links) {
        auto &e = table.links[i];
        for (auto [j, k] : required_by.at(e.y)) {
          auto &q = questions[j];
          auto &reply = answers[j];
          for (Id a : {0, 1}) {
            Id z = q.z[a];
            Id us = w.seen.observed[z];
            bool hit = us & bit(q.offset);
            Id &flags = reply.flags[k][a];
            if (!e.table) {
              if (e.level == 1)
                reply.direct |= bit(k);
              if (contains(x, z))
                reply.overlap = 1;
              alternative(flags, us, q.offset, reversed);
              if (us & bit(opposite(q.offset))) {
                if (e.level == 1)
                  flags |= bit(one_reversed);
                if (e.level <= 2)
                  flags |= bit(two_reversed);
              }
              if (hit) {
                for (Id r = e.level - 1; r < 3; ++r)
                  flags |= bit(r);
                if (strong.at(i) & 1)
                  flags |= bit(initial_strict);
                if (strong.at(i) & 2)
                  flags |= bit(final_strict);
                w.omit(source, table, i, z, q.offset, flags);
              }
            } else if (hit) {
              if (e.table == 1)
                flags |= bit(swapped);
              if (e.table == 2) {
                flags |= bit(weak);
                if (e.level == 1)
                  flags |= bit(weak_first);
              }
              if (e.table == 3)
                flags |= bit(rotated);
              if (e.table == 4)
                flags |= bit(displaced);
            }
          }
        }
      }
    }
  }
  void save(const Path &output) {
    Output out(output);
    for (auto &a : answers)
      out.add(a);
    out.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "expected indexes, questions, edition and output");
  Path index(argv[1]);
  std::string side = argv[3];
  Sources source(index, side);
  Lexicon table(index, side == "simple");
  Judge judge(source, table, index, argv[2]);
  judge.inspect_y();
  judge.inspect_x();
  judge.save(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
