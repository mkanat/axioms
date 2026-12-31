// Rebuild the winning site from the text itself, without the occurrence
// index or the index lookup procedures. Use the reported sites only at end.
#include "stream.hpp"
#include <tuple>
#include <unordered_map>
struct Site {
  int row = -1, start = -1;
  bool operator==(const Site &) const = default;
};
struct Discovery {
  Site actual;
  tuple<Id, Id, Id> rank = {UINT32_MAX, 0, 0};
};
struct Query {
  Id panels = 0;
  array<Site, 2> expected;
  array<Discovery, 2> result;
};
struct Audit {
  unordered_map<string, Id> tokens;
  Table<Query> checks;
  void add(const string &file, Id bit) {
    ifstream rows(file);
    if (!rows)
      throw runtime_error("No queries");
    array<Site, 2> reported;
    Id n;
    while (rows >> reported[0].row >> reported[0].start >> reported[1].row >>
           reported[1].start >> n) {
      Sequence key = {};
      if (n > 6)
        throw runtime_error("Invalid window length");
      for (Id i = 0; i < n; i++) {
        string w;
        if (!(rows >> w))
          throw runtime_error("No token");
        key[i] = tokens.try_emplace(w, tokens.size() + 1).first->second;
      }
      auto &q = checks.include(key, n);
      if ((q.panels & bit) || (q.panels && q.expected != reported))
        throw runtime_error("Inconsistent queries");
      q.panels |= bit;
      q.expected = reported;
    }
    if (!rows.eof())
      throw runtime_error("Incomplete ledger");
  }
  void check(Stream &input, const string &folder, Id group, Id shard) {
    ifstream words(folder + "/words");
    vector<Id> local;
    string w;
    while (getline(words, w)) {
      auto it = tokens.find(w);
      local.push_back(it == tokens.end() ? 0 : it->second);
    }
    if (!words.eof() || local.empty() || local.front())
      throw runtime_error("Invalid vocabulary");
    vector<Id> ids;
    input.scan(folder, local.size(), [&](const vector<Id> &row, Id r) {
      ids.resize(row.size());
      transform(row.begin(), row.end(), ids.begin(),
                [&](Id pos) { return local[pos]; });
      checks.find(ids, [&](Query &q, Id i, Id n) {
        auto &seen = q.result[group];
        // The short-position table orders the first matching shard by the
        // preceding one or two local token numbers, then by occurrence.
        Id left = (n <= 2 && i) ? row[i - 1] : 0;
        Id earlier = (n == 1 && i >= 2) ? row[i - 2] : 0;
        auto rank = tuple(shard, left, earlier);
        if (rank < seen.rank) {
          seen.rank = rank;
          seen.actual = {(int)r, (int)i};
        }
      });
    });
  }
  void report() {
    Id counts[2][7][4] = {};
    for (auto &entry : checks.entries) {
      auto &q = entry.evidence;
      auto lead = q.result[0].actual, article = q.result[1].actual;
      if (lead != q.expected[0] || article != q.expected[1])
        throw runtime_error(
            "Different site for width " + to_string(entry.length) +
            ", actual " + to_string(lead.row) + "," + to_string(lead.start) +
            " / " + to_string(article.row) + "," + to_string(article.start));
      if (lead.row >= 0 && article.row < 0)
        throw runtime_error("Missing training lead");
      for (Id s = 0; s < 2; s++)
        if (q.panels & (1u << s)) {
          auto &t = counts[s][entry.length];
          t[0]++;
          t[1] += lead.row >= 0;
          t[2] += article.row >= 0;
          t[3] += article.row >= 0 && article.start > 0;
        }
    }
    cout << checks.entries.size() << " distinct sequences across the splits\n";
    cout << "split width queries lead article article_interior\n";
    for (Id s = 0; s < 2; s++) {
      array<Id, 4> total = {};
      for (Id n = 1; n <= 6; n++) {
        cout << (s ? "test " : "dev ") << n;
        for (Id j = 0; j < 4; j++) {
          cout << ' ' << counts[s][n][j];
          total[j] += counts[s][n][j];
        }
        cout << '\n';
      }
      cout << (s ? "test all" : "dev all");
      for (Id x : total)
        cout << ' ' << x;
      cout << '\n';
    }
  }
};
int main(int argc, char **argv) {
  if (argc < 5)
    throw runtime_error(
        "Expected dev and test files, lead and article indices");
  Audit audit;
  audit.add(argv[1], 1);
  audit.add(argv[2], 2);
  Stream leads, full;
  audit.check(leads, argv[3], 0, 0);
  for (int i = 4; i < argc; i++)
    audit.check(full, argv[i], 1, i - 4);
  audit.report();
}
