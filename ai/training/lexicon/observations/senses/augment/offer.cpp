// All candidates originated in an x,+1 observation. Only the ordering changes.
#include "../books.hpp"
#include <algorithm>
#include <map>
#include <unordered_map>
#include <utility>

using Words = std::vector<Id>;
using Groups = std::array<Words, 6>;
using Key = std::array<Id, 5>;
using Pair = std::array<Id, 2>;

struct Prompt {
  Id x, previous, index;
  Groups groups;
};

struct Level {
  Key rank;
  Words words;
};

struct Offer {
  std::vector<Level> best;
  std::size_t covered = 0;

  void add(Id word, Key rank) {
    if (covered >= 5 && rank < best.back().rank)
      return;
    auto it = best.begin();
    while (it != best.end() && it->rank > rank)
      ++it;
    if (it != best.end() && it->rank == rank)
      it->words.push_back(word);
    else
      best.insert(it, Level{rank, {word}});
    ++covered;
    while (covered - best.back().words.size() >= 5) {
      covered -= best.back().words.size();
      best.pop_back();
    }
  }
  void write(std::ostream &out) const {
    for (auto &level : best) {
      out << '\t';
      bool first = true;
      for (auto word : level.words) {
        if (!first)
          out << ',';
        out << word;
        first = false;
      }
    }
    out << '\n';
  }
};

struct Evidence {
  Id word, direct, marginal;
  Id joint = 0;
  Id available = 0;
  Id rotated = 0;
  std::array<Id, 6> exact{};
};

constexpr std::array names = {
    "direct",      "literal",  "partner",      "last_partner",
    "marginal",    "rotated",  "any",          "product",
    "product_any", "hold",     "hold_partner", "replace0",
    "replace1",    "replace2", "replace3",     "replace4"};

struct Ranking {
  std::array<Offer, names.size()> lists;

  void add(const Evidence &item) {
    auto &[c, d, p, j, a, r, g] = item;
    Id w = g[0];
    Id i = 0;
    lists[i++].add(c, {d});
    lists[i++].add(c, {j, d});
    lists[i++].add(c, {j, w, d});
    lists[i++].add(c, {j, d, w});
    lists[i++].add(c, {j, p, d});
    lists[i++].add(c, {j, r, d});
    lists[i++].add(c, {j, a, d});
    lists[i++].add(c, {j, d * w, d});
    lists[i++].add(c, {j, d * a, d});
    lists[i++].add(c, {j, d, a, p});
    lists[i++].add(c, {j, d, a, p, w});
    for (unsigned k = 1; k < g.size(); ++k)
      lists[i++].add(c, {j, g[k], d});
    require(i == lists.size(), "missing ranking");
  }
  void write(Id index, std::ostream &out) const {
    for (unsigned i = 0; i < lists.size(); ++i) {
      out << index << '\t' << names[i];
      lists[i].write(out);
    }
  }
};

void unique(Words &values) {
  std::sort(values.begin(), values.end());
  values.erase(std::unique(values.begin(), values.end()), values.end());
}

struct Observed {
  Words direct;
  Words donor;
  Words rotated;
};

struct Origin {
  Words direct;
  Words donor;
  std::unordered_map<Id, Observed> after;
};

struct Use {
  Id last = 0, count = 0;
  void add(Id origin) {
    if (last != origin) {
      last = origin;
      ++count;
    }
  }
};

struct Data {
  std::vector<unsigned char> alpha;
  std::map<Id, Origin> data;
  std::unordered_map<Id, std::unordered_map<Id, Use>> other;
  std::vector<Prompt> questions;

  Data(const Path &base, const Path &dir)
      : alpha(load<unsigned char>(base / "alpha.bin")) {
    std::ifstream f(dir / "prompts.tsv");
    Prompt p{};
    Id n;
    while (f >> p.x >> p.previous >> p.index >> n) {
      require(n > 0 && n <= 7 && p.previous && p.x, "invalid prompt");
      other.try_emplace(p.previous);
      data[p.x].after.try_emplace(p.previous);
      for (auto &g : p.groups) {
        g.resize(n);
        for (auto &y : g) {
          require(bool(f >> y) && y && y != p.x, "invalid partner");
          data[y].after.try_emplace(p.previous);
        }
        auto check = g;
        unique(check);
        require(check.size() == g.size(), "duplicate partner");
      }
      questions.push_back(p);
    }
    require(f.eof() && questions.size(), "no prompts");
  }

  void ingest(Id w, const std::vector<Pair> &rows, Id cut, int phase) {
    auto &origin = data[w];
    // The receiver and donor can be restricted to separate books.
    Id n = rows.size();
    Id first = phase == 1 ? cut : 0;
    Id last = phase == 2 ? cut : n;
    for (Id i = 0; i < n; ++i) {
      auto [anchor, c] = rows[i];
      auto found = origin.after.find(anchor);
      if ((phase == 0 || i < first || i >= last) && alpha[c]) {
        origin.direct.push_back(c);
        if (found != origin.after.end())
          found->second.direct.push_back(c);
      }
      if (i < first || i >= last)
        continue;
      if (alpha[c]) {
        origin.donor.push_back(c);
        auto it = other.find(anchor);
        if (it != other.end())
          it->second[c].add(w);
        if (found != origin.after.end())
          found->second.donor.push_back(c);
      }
      if (found != origin.after.end()) {
        auto rotated = rows[i + 1 == last ? first : i + 1][1];
        if (alpha[rotated])
          found->second.rotated.push_back(rotated);
      }
    }
    std::sort(origin.direct.begin(), origin.direct.end());
    unique(origin.donor);
    for (auto &[_, counter] : origin.after) {
      unique(counter.donor);
      unique(counter.rotated);
    }
  }

  void observe(const Path &work, int phase) {
    std::ifstream info(work / "profiles.tsv");
    std::ifstream pairs(work / "neighbors.bin", std::ios::binary);
    std::vector<Pair> rows;
    Id center, size, cut, previous = 0;
    Count total = 0, eligible = 0, records = 0;
    while (info >> center >> size >> cut) {
      require(center > previous && cut <= size && size <= 65536,
              "inconsistent profiles");
      rows.resize(size);
      if (size)
        require(bool(pairs.read(reinterpret_cast<char *>(rows.data()),
                                size * sizeof(Pair))),
                "missing neighbors");
      ingest(center, rows, cut, phase);
      total += size;
      previous = center;
      ++records;
    }
    require(info.eof() && total && records == data.size() &&
                pairs.peek() == EOF,
            "wrong profile size");
    for (auto &[_, entry] : other)
      eligible += entry.size();
    std::cout << "phase " << phase << " origins " << records << " any frames "
              << eligible << " queries " << questions.size() << std::endl;
  }
};

struct Candidates {
  const Data &data;
  std::vector<Id> slot;
  std::vector<Evidence> plain;
  Id active = 0;
  Groups sets;

  explicit Candidates(const Data &d) : data(d), slot(d.alpha.size()) {}

  void start(const Prompt &p, std::ostream &output) {
    if (active == p.x) {
      require(sets == p.groups, "different partners for one x");
      return;
    }
    require(active < p.x, "unordered prompts");
    for (auto &e : plain)
      slot[e.word] = 0;
    plain.clear();
    active = p.x;
    sets = p.groups;
    output << active;
    for (auto word : data.data.at(active).direct) {
      if (!slot[word]) {
        plain.push_back({word, 0, 0});
        slot[word] = plain.size();
        output << '\t' << word;
      }
      ++plain.back().direct;
    }
    output << '\n';
    for (auto y : p.groups[0]) {
      for (auto c : data.data.at(y).donor)
        if (auto j = slot[c])
          ++plain[j - 1].marginal;
    }
  }

  void answer(const Prompt &p, std::ostream &out) const {
    auto candidates = plain;
    auto &broad = data.other.at(p.previous);
    for (auto &e : candidates) {
      auto it = broad.find(e.word);
      if (it != broad.end())
        e.available = it->second.count;
    }
    auto &own = data.data.at(active).after.at(p.previous);
    for (auto c : own.direct)
      ++candidates.at(slot[c] - 1).joint;
    for (auto c : own.donor)
      if (auto j = slot[c]) {
        auto &e = candidates[j - 1];
        require(e.available, "missing reference origin");
        --e.available;
      }
    for (unsigned i = 0; i < p.groups.size(); ++i) {
      for (auto y : p.groups[i]) {
        auto &cells = data.data.at(y).after.at(p.previous);
        for (auto c : cells.donor)
          if (auto j = slot[c])
            ++candidates[j - 1].exact[i];
        if (!i)
          for (auto c : cells.rotated)
            if (auto j = slot[c])
              ++candidates[j - 1].rotated;
      }
    }
    Ranking offers;
    for (auto &e : candidates) {
      require(e.available >= e.exact[0] && e.marginal >= e.exact[0] &&
                  e.direct >= e.joint,
              "inconsistent support");
      offers.add(e);
    }
    offers.write(p.index, out);
  }
};

int main(int argc, char **argv) {
  require(argc == 4, "expected table, working directory and phase");
  Path base = argv[1], work = argv[2];
  int phase = std::stoi(argv[3]);
  require(phase >= 0 && phase <= 2, "invalid phase");
  Data data(base, work);
  data.observe(work, phase);
  Candidates choices(data);
  std::ofstream all(work / ("eligible" + std::to_string(phase) + ".tsv"));
  std::ofstream answers(work / ("answers" + std::to_string(phase) + ".tsv"));
  for (auto &p : data.questions) {
    choices.start(p, all);
    choices.answer(p, answers);
  }
  all.close();
  answers.close();
  require(all && answers, "incomplete positions");
}
