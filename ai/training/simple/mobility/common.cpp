// Compare literal and switched partners on one common population of pages.
#include "subjects.hpp"
namespace elsewhere {
using Key = uint64_t;
constexpr Id barred = 256;
using Four = std::array<Id, 4>;
struct Counts {
  Four contexts{}, shared{}, fresh{}, reversed{}, opposite{};
  void write(std::ostream &out) const {
    for (auto list : {contexts, shared, fresh, reversed, opposite})
      for (auto n : list)
        out << '\t' << n;
    out << '\n';
  }
};

struct Positions {
  std::unordered_map<Key, Id> frames;
  void note(Id a, Id b, Id bit) { frames[(Key(a) << 32) | b] |= bit; }
  void calculate(std::ostream &out, Id index, Id reach) const {
    // Each assignment is A=(0,1), B=(2,3) or A'=(0,3), B'=(2,1).
    // The lower four bits indicate X in ordinary English and Y in
    // Simple English. The next four use the opposite registers.
    Counts response[2];
    constexpr Four left{0, 2, 0, 2}, right{1, 3, 3, 1};
    for (const auto &[key, bits] : frames) {
      if (!(bits & 255))
        continue;
      Id other = 0;
      if (bits & 85) {
        auto p = frames.find(std::rotl(key, 32));
        if (p != frames.end())
          other = p->second;
      }
      for (Id side = 0; side < 2; ++side) {
        auto &r = response[side];
        Id a = bits >> (4 * side), b = other >> (4 * side);
        for (Id j = 0; j < 4; ++j) {
          r.contexts[j] += (a >> j) & 1;
          if (!(a & (1 << left[j])))
            continue;
          if (a & (1 << right[j])) {
            ++r.shared[j];
            r.fresh[j] += !(bits & barred);
          }
          if (b & (1 << right[j])) {
            ++r.reversed[j];
            r.opposite[j] += !((bits | other) & barred);
          }
        }
      }
    }
    for (Id side = 0; side < 2; ++side) {
      out << index << '\t' << reach << '\t' << side;
      response[side].write(out);
    }
  }
};

struct Common {
  const Corpus &data;
  const Index &index;
  std::vector<uint8_t> occupancy;
  Common(const Corpus &c, const Index &q)
      : data(c), index(q), occupancy(c.rows.size()) {}
  void count(std::ostream &out, Id index_number, Four terms) {
    std::fill(occupancy.begin(), occupancy.end(), 0);
    for (Id id : terms)
      for (auto spot : index.terms[id].pages)
        ++occupancy[spot.page];
    Positions one, two;
    for (Id j = 0; j < 4; ++j) {
      auto &term = index.terms[terms[j]];
      Id w = term.m.size();
      for (auto site : term.pages) {
        auto &row = data.rows[site.page];
        auto use = [&](Slice words, Id i, Id side) {
          if (!At::unique(i))
            return;
          Id bit = occupancy[site.page] >= 2 ? barred : 1u << (j + 4 * side);
          one.note(words[i - 1], words[i + w], bit);
          if (i >= 2 && i + w + 1 < words.size())
            two.note(words[i - 2], words[i + w + 1], bit);
        };
        use(row.en, site.en, j % 2);
        use(row.simple, site.simple, 1 - j % 2);
      }
    }
    one.calculate(out, index_number, 1);
    two.calculate(out, index_number, 2);
  }
  void run(Path output) {
    std::ofstream file;
    file.exceptions(std::ios::badbit | std::ios::failbit);
    file.open(output);
    require(index.questions.size() % 2 == 0, "Need paired alternatives");
    for (Id i = 0; i < index.questions.size(); i += 2) {
      auto [a, b] = index.questions[i];
      auto [c, d] = index.questions[i + 1];
      count(file, i / 2, {a, b, c, d});
      if ((i / 2 + 1) % 500 == 0)
        std::cout << i / 2 + 1 << " assignments\n" << std::flush;
    }
    file.close();
  }
};
} // namespace elsewhere

int main(int argc, char **argv) try {
  using namespace elsewhere;
  require(argc == 4, "Expected input corpus, terms, outputs");
  Corpus data(argv[1]);
  Index questions(data, argv[2]);
  Common(data, questions).run(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
