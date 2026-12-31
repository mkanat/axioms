// Read each article shard sequentially. For every requested reply retain
// one earliest example of each projection, including two spacing checks.
#include "stream.hpp"
#include <cstring>
#include <filesystem>
#include <sstream>
#include <unordered_map>
using Folder = filesystem::path;
struct Hit {
  int row = -1, begin = -1, end = -1;
  void print() const { cout << row << ' ' << begin << ' ' << end; }
};
struct Link {
  int index = -1;
};
struct Tokens {
  Table<Link> queries;
  vector<Hit> hits;
  vector<Id> ids, origins;
  int add(Sequence key, Id n) {
    if (!n)
      return -1;
    auto &ref = queries.include(key, n);
    if (ref.index < 0) {
      ref.index = hits.size();
      hits.emplace_back();
    }
    return ref.index;
  }
  void append(Id word, Id pos) {
    ids.push_back(word);
    origins.push_back(pos);
  }
  void finish(Id row) {
    queries.find(ids, [&](Link &link, Id i, Id n) {
      auto &hit = hits[link.index];
      if (hit.row < 0)
        hit = {(int)row, (int)origins[i], (int)origins[i + n - 1] + 1};
    });
    ids.clear();
    origins.clear();
  }
  void print(int id) const { (id < 0 ? Hit{-2, -2, -2} : hits[id]).print(); }
};

// The short and long string searches accept any matching UTF-8 bytes in
// the cleaned paragraph. Separately check that the first and last tokens
// are used in full. Punctuation-only tokens do not create empty boundaries.
class Compact {
  struct Needle {
    string value;
    int next;
    Hit whole, any;
  };
  vector<Needle> needles;
  unordered_map<string, int> map;
  static constexpr int bits = 19;
  vector<int> buckets, short_ids;
  string joined;
  vector<Id> starts, origins;
  static Id hash(const char *s) {
    uint64_t x;
    memcpy(&x, s, sizeof x);
    return (x * UINT64_C(11400714819323198485)) >> (64 - bits);
  }
  bool check(Needle &item, Id row, Id i) {
    Id end = i + item.value.size();
    if (item.any.row < 0)
      item.any = {(int)row, (int)i, (int)end};
    auto first = lower_bound(starts.begin(), starts.end(), i);
    if (first == starts.end() || *first != i)
      return false;
    auto last = lower_bound(first + 1, starts.end(), end);
    if (last == starts.end() || *last != end)
      return false;
    item.whole = {(int)row, (int)origins[first - starts.begin()],
                  (int)origins[last - starts.begin() - 1] + 1};
    return true;
  }

public:
  Compact() : buckets(1 << bits, -1) {}
  int add(const string &key) {
    if (key.empty())
      return -1;
    auto [it, fresh] = map.try_emplace(key, needles.size());
    if (fresh) {
      int index = it->second;
      needles.push_back({key, -1, {}, {}});
      if (key.size() < 8)
        short_ids.push_back(index);
      else {
        int &head = buckets[hash(key.data())];
        needles.back().next = head;
        head = index;
      }
    }
    return it->second;
  }
  void append(const char *word, Id length, Id pos) {
    starts.push_back(joined.size());
    origins.push_back(pos);
    joined.append(word, length);
  }
  void finish(Id row) {
    starts.push_back(joined.size());
    erase_if(short_ids, [&](int j) {
      auto &p = needles[j];
      size_t start = 0;
      while ((start = joined.find(p.value, start)) != string::npos) {
        if (check(p, row, start))
          return true;
        start++;
      }
      return false;
    });
    for (Id i = 0; i + 8 <= joined.size(); i++) {
      auto *link = &buckets[hash(joined.data() + i)];
      while (*link >= 0) {
        auto &p = needles[*link];
        if (joined.compare(i, p.value.size(), p.value) == 0 && check(p, row, i))
          *link = p.next;
        else
          link = &p.next;
      }
    }
    joined.clear();
    starts.clear();
    origins.clear();
  }
  void print(int id) const {
    if (id < 0) {
      cout << "-2 -2 -2 -2 -2 -2";
      return;
    }
    needles[id].whole.print();
    cout << ' ';
    needles[id].any.print();
  }
};

struct Projection {
  struct Target {
    int plain, letters, compact;
  };
  vector<Target> targets;
  Tokens plain, letters;
  Compact compact;
  unordered_map<string, Id> dictionary;
  void load(const Folder &work) {
    ifstream f(work / "targets");
    string line;
    while (getline(f, line)) {
      istringstream in(line);
      string key;
      auto add = [&](Tokens &table, bool join) {
        Id n;
        if (!(in >> n) || n > 6)
          throw runtime_error("Bad query size");
        Sequence ids = {};
        for (Id i = 0; i < n; i++) {
          string w;
          if (!(in >> w))
            throw runtime_error("Missing token");
          ids[i] =
              dictionary.try_emplace(w, dictionary.size() + 1).first->second;
          if (join)
            key += w;
        }
        return table.add(ids, n);
      };
      targets.push_back(
          {add(plain, true), add(letters, false), compact.add(key)});
      if (in >> key)
        throw runtime_error("Extra token");
    }
    if (!f.eof() || targets.empty())
      throw runtime_error("Missing targets");
  }
  void scan(const Folder &work, const Folder &folder, Stream &stream) {
    struct Word {
      Id start, length, id;
      bool alpha;
    };
    vector<Word> mapped;
    string storage;
    ifstream words(work / (folder.filename().string() + ".clean"));
    string w;
    while (getline(words, w)) {
      if (w.empty() || (w[0] != '0' && w[0] != '1'))
        throw runtime_error("Bad flags");
      bool alpha = w[0] == '1';
      w.erase(0, 1);
      auto it = dictionary.find(w);
      mapped.push_back({(Id)storage.size(), (Id)w.size(),
                        it == dictionary.end() ? 0 : it->second, alpha});
      storage += w;
    }
    if (!words.eof() || mapped.empty() || mapped.front().length)
      throw runtime_error("Bad lexicon");
    stream.scan(folder.string(), mapped.size(),
                [&](const vector<Id> &row, Id r) {
                  for (Id i = 0; i < row.size(); i++) {
                    const auto &word = mapped[row[i]];
                    if (!word.length)
                      continue;
                    // A nonempty unrequested word keeps its position. An ID of
                    // 0 blocks continuation of a candidate across this word.
                    plain.append(word.id, i);
                    if (word.alpha)
                      letters.append(word.id, i);
                    compact.append(storage.data() + word.start, word.length, i);
                  }
                  plain.finish(r);
                  letters.finish(r);
                  compact.finish(r);
                });
  }
  void report() const {
    for (auto t : targets) {
      plain.print(t.plain);
      cout << ' ';
      letters.print(t.letters);
      cout << ' ';
      compact.print(t.compact);
      cout << '\n';
    }
  }
};
int main(int argc, char **argv) {
  if (argc < 3)
    throw runtime_error("Expected work folder and article shards");
  Stream stream;
  Projection x;
  x.load(argv[1]);
  for (int i = 2; i < argc; i++)
    x.scan(argv[1], argv[i], stream);
  x.report();
}
