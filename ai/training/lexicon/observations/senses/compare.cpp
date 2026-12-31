// Only book observations and anonymized column questions enter this program.
#include "rows.hpp"
#include <bit>
#include <map>
#include <unordered_map>

using Links = unsigned __int128;
using Mask = unsigned;
constexpr Mask limit = 1u << width;
constexpr Id reduced = 4096;

int bits(Links value) {
  return std::popcount(Count(value)) + std::popcount(Count(value >> 64));
}

struct Pairs {
  std::array<Links, limit> link{};

  Pairs() {
    int bit = 0;
    for (Id i = 0; i < width; ++i)
      for (Id j = 0; j < i; ++j) {
        auto both = (1u << i) | (1u << j);
        for (Id m = 0; m < limit; ++m)
          if ((m & both) == both)
            link[m] |= Links(1) << bit;
        ++bit;
      }
    require(bit == 66, "wrong number of pairs");
  }
};

struct Question {
  Id index;
  bool prefix;
  Id origin;
  Id omit;
  Mask visible;
  Row context;
};

struct Agreement {
  Mask single = 0;
  Links joint = 0;

  void add(Mask m, Links pairs) {
    single |= m;
    joint |= pairs;
  }
  void write(std::ostream &out) const {
    out << '\t' << std::popcount(single) << '\t' << bits(joint);
  }
};

// Distinguish whether each pair was seen simultaneously in one observation.
class Measure {
  Pairs pairs;
  std::vector<Mask> positions;

public:
  explicit Measure(std::size_t size) : positions(size) {}

  void count(const Question &q, const std::vector<Row> &rows,
             std::ostream &out) {
    Mask all = q.visible;
    Links repeats = 0;
    for (Id j = 0; j < width; ++j)
      if (all & (1u << j)) {
        auto &m = positions[q.context[j]];
        m |= 1u << j;
        repeats |= pairs.link[m];
      }
    Agreement signed_columns, reflected, anywhere, omitted, equal;
    Id n = rows.size(), m = std::min(reduced, n);
    Id kept = 0, drawn = 0, next = m ? midpoint(n, m, 0) : 0;
    for (Id i = 0; i < n; ++i) {
      const auto &r = rows[i];
      Mask same = 0;
      if (q.prefix) {
        // Future entries cannot participate in the choice of this origin.
        for (Id j = 0; j < radius; ++j)
          if (r[j] == q.context[j])
            same |= 1u << j;
      } else {
        Mask mirror = 0, seen = 0, twice = 0;
        for (Id j = 0; j < width; ++j) {
          auto hits = positions[r[j]];
          same |= hits & (1u << j);
          mirror |= hits & (1u << (width - 1 - j));
          twice |= hits & seen;
          seen |= hits;
        }
        // Two positions bearing the same spelling must have two witnesses
        // even in the comparison that ignores their direction and distance.
        auto allowed = ~repeats | pairs.link[twice];
        reflected.add(mirror, pairs.link[mirror]);
        anywhere.add(seen, pairs.link[seen] & allowed);
      }
      same &= all;
      auto joint = pairs.link[same];
      signed_columns.add(same, joint);
      if (!q.omit || std::find(r.begin(), r.end(), q.omit) == r.end()) {
        omitted.add(same, joint);
        ++kept;
      }
      if (i == next) {
        equal.add(same, joint);
        next = ++drawn < m ? midpoint(n, m, drawn) : n;
      }
    }
    require(drawn == m, "missed equal-exposure observation");
    out << q.index << '\t' << n << '\t' << kept;
    for (auto item : {signed_columns, reflected, anywhere, omitted, equal})
      item.write(out);
    out << '\n';
    for (auto code : q.context)
      positions[code] = 0;
  }
};

using Counts = std::unordered_map<Id, Id>;

void offer(Id origin, Id previous, const Counts &counts, std::ostream &out) {
  std::vector<std::pair<Id, Id>> ranking;
  Count total = 0;
  ranking.reserve(counts.size());
  for (auto [word, n] : counts) {
    ranking.emplace_back(n, word);
    total += n;
  }
  std::sort(ranking.rbegin(), ranking.rend());
  out << origin << '\t' << previous << '\t' << total << '\t' << ranking.size();
  auto cutoff = ranking.size() < 5 ? 1 : ranking[4].first;
  for (auto [n, word] : ranking) {
    if (n < cutoff)
      break;
    out << '\t' << word << '\t' << n;
  }
  out << '\n';
}

void following(Id origin, const std::vector<Row> &rows,
               const std::vector<Question> &requests,
               const std::vector<unsigned char> &alpha, std::ostream &out) {
  std::map<Id, Counts> marked;
  for (const auto &q : requests)
    if (q.prefix) {
      auto last = q.context[radius - 1];
      require(last, "missing last visible position");
      marked.try_emplace(last);
    }
  if (marked.empty())
    return;
  Counts all;
  for (auto &row : rows) {
    auto word = row[radius];
    if (!alpha.at(word))
      continue;
    ++all[word];
    auto it = marked.find(row[radius - 1]);
    if (it != marked.end())
      ++it->second[word];
  }
  offer(origin, 0, all, out);
  for (auto &[key, choices] : marked)
    offer(origin, key, choices, out);
}

int main(int argc, char **argv) {
  require(argc == 3, "expected table and questions folders");
  Path train = argv[1], work = argv[2];
  auto alpha = load<unsigned char>(train / "alpha.bin");
  auto starts = load<Count>(train / "records.bin");
  std::ifstream table(train / "positions.bin", std::ios::binary);
  require(starts.size() == alpha.size() + 1 && starts.front() == 0 &&
              std::filesystem::file_size(train / "positions.bin") ==
                  sizeof(Row) * starts.back(),
          "wrong training table");
  std::map<Id, std::vector<Question>> by_origin;
  std::ifstream file(work / "questions.tsv");
  Question item{};
  Id last = alpha.size() - 1;
  Id n = 0;
  while (file >> item.index >> item.prefix >> item.origin >> item.omit >>
         item.visible) {
    require(item.index == n++ && item.origin && item.visible &&
                item.visible < limit,
            "invalid question");
    for (Id i = 0; i < width; ++i) {
      auto &w = item.context[i];
      require(bool(file >> w), "incomplete positions");
      last = std::max(last, w);
      if (item.visible & (1u << i))
        require(w >= alpha.size() || alpha[w],
                "non-alphabetic visible position");
      if (item.prefix && i >= radius)
        require(!w && !item.omit && !(item.visible & (1u << i)),
                "future observation");
    }
    by_origin[item.origin].push_back(item);
  }
  require(file.eof() && n, "no questions");
  Measure measure(last + 1);
  std::ofstream scores(work / "agreements.tsv");
  std::ofstream offered(work / "offers.tsv");
  Count total = 0;
  std::vector<Row> rows;
  for (auto &[origin, requests] : by_origin) {
    rows.clear();
    if (origin < alpha.size()) {
      rows.resize(starts[origin + 1] - starts[origin]);
      if (!rows.empty()) {
        table.seekg(starts[origin] * sizeof(Row));
        table.read(reinterpret_cast<char *>(rows.data()),
                   rows.size() * sizeof(Row));
        require(bool(table), "cannot read origin");
      }
    }
    for (auto &q : requests)
      measure.count(q, rows, scores);
    total += rows.size() * requests.size();
    following(origin, rows, requests, alpha, offered);
  }
  scores.close();
  offered.close();
  require(bool(scores) && bool(offered), "cannot write observations");
  std::cout << n << " requests " << total << " aligned rows examined\n";
}
