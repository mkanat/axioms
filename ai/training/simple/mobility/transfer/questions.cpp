// Construct paired alternatives without using any of the signed answers.
#include "signed.hpp"
#include <random>

using namespace movement;

namespace {
struct Candidate {
  Id y, z, pos;
};
struct Bundle {
  Candidate a, b;
  Id offset;
  bool keep = true;
};
using Bank = std::map<std::array<Id, 3>, std::vector<Candidate>>;

struct Maker {
  const Sources &data;
  const Rows &evaluation;
  Words frequency;
  std::vector<Phrase> table;
  Presence seen;
  Bank bank;
  std::vector<Bundle> test;
  // Shuffle only physical positions, after grouping them by width,
  // signed distance and the training count band of the occupant.
  std::mt19937 rng{0x20261231};
  std::mt19937 flip{0x20261230};
  Maker(const Sources &d, const Rows &e)
      : data(d), evaluation(e), frequency(d.letters.size()),
        seen(d.letters.size()) {
    for (Id w : d.local.text)
      ++frequency[w];
    for (Id w : d.other.text)
      ++frequency[w];
  }
  Id draw(Id n) {
    // Rejection keeps the Fisher-Yates shuffle independent of library
    // implementations of uniform_int_distribution.
    Id threshold = (Id(0) - n) % n;
    Id r;
    do {
      r = rng();
    } while (r < threshold);
    return r % n;
  }
  void gather(const Lexicon &links) {
    std::map<Phrase, Id> ids;
    for (auto &e : links.links)
      if (!e.table && !ids.contains(e.y)) {
        ids[e.y] = table.size();
        table.push_back(e.y);
      }
    std::vector<Words> where(table.size());
    for (Id page = 0; page < evaluation.pages(); ++page) {
      auto text = evaluation.row(page);
      for (Id last = 0; last < text.size(); ++last) {
        for (Id n = 1; n <= 3 && n <= last + 1; ++n) {
          if (text[last + 1 - n] >= data.letters.size() ||
              !data.letters[text[last + 1 - n]])
            break;
          auto i = ids.find(phrase(text.subspan(last + 1 - n, n)));
          if (i != ids.end())
            where[i->second].push_back(evaluation.starts[page] + last);
        }
      }
    }
    Id kept = 0, all = 0;
    for (Id y = 0; y < table.size(); ++y)
      if (!where[y].empty()) {
        seen.inspect(data, table[y]);
        Id width = trim(table[y]).size();
        for (Id p : where[y]) {
          visit(evaluation, p, width, 3, [&](Id offset, Id z) {
            if (z >= frequency.size() || frequency[z] < 8 || !data.letters[z])
              return;
            ++all;
            if (seen.found(z, offset))
              return;
            seen.add(z, offset);
            ++kept;
            bank[{offset, width, Id(std::bit_width(frequency[z]))}].push_back(
                {y, z, p});
          });
        }
      }
    std::cout << "observed " << all
              << " eligible occurrences including repetitions, " << kept
              << " new distinct placements\n";
  }
  void match() {
    Id raw = 0;
    for (auto &[key, v] : bank) {
      std::ranges::sort(v, {}, &Candidate::pos);
      for (Id i = v.size(); i > 1; --i)
        std::swap(v[i - 1], v[draw(i)]);
      for (Id i = 1; i < v.size(); i += 2) {
        ++raw;
        auto a = v[i - 1], b = v[i];
        if (a.y == b.y || a.z == b.z)
          continue;
        if (contains(table[a.y], a.z) || contains(table[b.y], a.z) ||
            contains(table[a.y], b.z) || contains(table[b.y], b.z))
          continue;
        test.push_back({a, b, key[0]});
      }
    }
    bank.clear();
    std::cout << raw << " initial assignment pairs, " << test.size()
              << " with distinct origins and occupants\n";
  }
  void reject_known() {
    std::vector<Words> query(table.size());
    for (Id i = 0; i < test.size(); ++i) {
      query[test[i].a.y].push_back(i);
      query[test[i].b.y].push_back(i);
    }
    for (Id y = 0; y < table.size(); ++y)
      if (!query[y].empty()) {
        seen.inspect(data, table[y]);
        for (Id i : query[y]) {
          Bundle &b = test[i];
          auto [true_z, other_z] =
              b.a.y == y ? Pair{b.a.z, b.b.z} : Pair{b.b.z, b.a.z};
          require(!seen.found(true_z, b.offset), "seen placement in test");
          if (seen.found(other_z, b.offset))
            b.keep = false;
        }
      }
  }
  void save(const Path &dir) {
    Output questions(dir / "questions"), answers(dir / "solutions");
    Id kept = 0;
    for (auto &b : test)
      if (b.keep) {
        Pair z = {b.a.z, b.b.z};
        Id exchange = flip() & 1U;
        if (exchange)
          std::swap(z[0], z[1]);
        questions.add(Question{{table[b.a.y], table[b.b.y]}, z, b.offset});
        answers.add(Solution{{b.a.pos, b.b.pos}, exchange});
        ++kept;
      }
    questions.close();
    answers.close();
    std::cout << kept
              << " assignment pairs after checking crossed placements\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, prompts and edition");
  Path index(argv[1]), folder(argv[2]);
  std::string side = argv[3];
  Sources data(index, side);
  Lexicon links(index, side == "simple");
  Rows prompts(folder / "given");
  Maker maker(data, prompts);
  maker.gather(links);
  maker.match();
  maker.reject_known();
  maker.save(folder);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
