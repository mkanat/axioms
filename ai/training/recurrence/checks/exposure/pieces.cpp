// Locate every contiguous part of each reply after retaining only wholly
// alphabetic tokens. Mixed words are removed on both sides of the comparison.
#include "stream.hpp"
#include <filesystem>
#include <unordered_map>
using Folder = filesystem::path;
struct Found {
  int row = -1, begin = -1, end = -1;
};
struct Pieces {
  unordered_map<string, Id> dictionary;
  Table<Found> checks;
  void load(const Folder &work) {
    ifstream in(work / "pieces");
    Id n;
    while (in >> n) {
      if (!n || n > 6)
        throw runtime_error("Wrong width");
      Sequence key = {};
      for (Id i = 0; i < n; ++i) {
        string w;
        if (!(in >> w))
          throw runtime_error("No word");
        key[i] = dictionary.try_emplace(w, dictionary.size() + 1).first->second;
      }
      checks.include(key, n);
    }
    if (!in.eof() || checks.entries.empty())
      throw runtime_error("Missing pieces");
  }
  void scan(Stream &stream, const Folder &work, const Folder &folder) {
    vector<Id> code;
    ifstream words(work / (folder.filename().string() + ".clean"));
    string w;
    while (getline(words, w)) {
      if (w.empty() || (w.front() != '0' && w.front() != '1'))
        throw runtime_error("Bad lexicon");
      if (w.front() == '0')
        code.push_back(UINT32_MAX);
      else {
        auto it = dictionary.find(w.substr(1));
        code.push_back(it == dictionary.end() ? 0 : it->second);
      }
    }
    if (!words.eof() || code.empty())
      throw runtime_error("Missing vocabulary");
    vector<Id> ids, source;
    stream.scan(folder.string(), code.size(), [&](const vector<Id> &row, Id r) {
      ids.clear();
      source.clear();
      for (Id i = 0; i < row.size(); i++) {
        Id token = code[row[i]];
        if (token == UINT32_MAX)
          continue;
        source.push_back(i);
        ids.push_back(token);
      }
      checks.find(ids, [&](Found &site, Id i, Id n) {
        if (site.row < 0)
          site = {(int)r, (int)source[i], (int)source[i + n - 1] + 1};
      });
    });
  }
  void report() const {
    for (const auto &entry : checks.entries) {
      auto site = entry.evidence;
      cout << site.row << ' ' << site.begin << ' ' << site.end << '\n';
    }
  }
};
int main(int argc, char **argv) {
  if (argc < 3)
    throw runtime_error("Expected work folder and shards");
  Stream stream;
  Pieces x;
  x.load(argv[1]);
  for (int i = 2; i < argc; i++)
    x.scan(stream, argv[1], argv[i]);
  x.report();
}
