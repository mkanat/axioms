#include "tokens.hpp"
#include <charconv>

namespace {
using namespace observations;
using DWord = std::uint64_t;
using Bytes = std::vector<unsigned char>;

// Exact prefix directory. Following an edge always compares both the
// current prefix ID and the next word's ID. No digest stands for text.
struct Directory {
  Text roots;
  std::unordered_map<DWord, Id> edges;
  Bytes extend{0}, used{0};

  explicit Directory(Id n) : roots(n + first, absent) {}

  Id create() {
    auto n = static_cast<Id>(used.size());
    used.push_back(0);
    extend.push_back(0);
    return n;
  }

  DWord key(Id p, Id w) const { return (DWord(p) << 32) | w; }

  Id insert(const Text &span) {
    require(!span.empty(), "Empty request");
    for (Id w : span)
      if (!w)
        return absent;
    Id node = 0;
    for (Id w : span) {
      if (node)
        extend[node] = 1;
      Id &next = node ? edges[key(node, w)] : roots[w];
      if (!next)
        next = create();
      node = next;
    }
    used[node] = 1;
    return node;
  }

  void observe(const Text &line, Bytes &out, Text &seen) const {
    for (size_t i = 0; i < line.size(); ++i) {
      Id node = roots[line[i]];
      size_t j = i;
      while (node) {
        if (used[node] && out[node] < 2) {
          if (!out[node])
            seen.push_back(node);
          ++out[node];
        }
        if (!extend[node] || ++j == line.size())
          break;
        auto edge = edges.find(key(node, line[j]));
        if (edge == edges.end())
          break;
        node = edge->second;
      }
    }
  }
};

struct History {
  Id eligible = 0, stay = 0, lost = 0, identical = 0, reverse = 0, gone = 0;
  Id first_stay = 0, first_loss = 0;

  void publish() const {
    for (Id n : {eligible, stay, lost, identical, reverse, gone, first_stay,
                 first_loss})
      std::cout << '\t' << n;
  }
};

struct Use {
  Id empty = 0, donor = 0, next = 0;
  History history;

  void count(Id full, const Bytes &x, const Bytes &y, bool same, Id page) {
    // The singleton donor lookup has no position constraint.
    if (!empty) {
      if (x[full] == 1) {
        ++history.eligible;
        history.gone += !y[full];
      }
      return;
    }
    bool old = x[full] == 1 && !x[empty];
    bool fresh = y[full] == 1 && !y[empty];
    if (old) {
      ++history.eligible;
      history.gone += !y[donor];
      if (fresh) {
        if (!history.stay)
          history.first_stay = page;
        ++history.stay;
        history.identical += same;
      }
      if (y[empty] == 1 && !y[full]) {
        if (!history.lost)
          history.first_loss = page;
        ++history.lost;
      }
    }
    if (fresh && x[empty] == 1 && !x[full])
      ++history.reverse;
  }
};

struct Query {
  Id gap, narrow, wide, donor;
};

struct Indices {
  Directory directory;
  Text heads{0};
  std::vector<Use> uses{Use{}};
  std::vector<Query> requests;

  explicit Indices(Id n) : directory(n) {}

  Id register_span(Id full, Id empty, Id donor) {
    if (!full)
      return 0;
    if (full >= heads.size())
      heads.resize(full + 1);
    for (Id k = heads[full]; k; k = uses[k].next)
      if (uses[k].empty == empty && uses[k].donor == donor)
        return k;
    uses.push_back({empty, donor, heads[full], {}});
    return heads[full] = uses.size() - 1;
  }

  Id compare(const Text &left, const Text &donor, const Text &right,
             Id spelled) {
    Text both = left;
    both.insert(both.end(), donor.begin(), donor.end());
    both.insert(both.end(), right.begin(), right.end());
    Id full = directory.insert(both);
    if (!full)
      return 0;
    both = left;
    both.insert(both.end(), right.begin(), right.end());
    Id empty = directory.insert(both);
    require(empty && spelled, "Missing term of a known collection");
    return register_span(full, empty, spelled);
  }

  void ask(const Vocabulary &vocabulary, View row) {
    auto gap = take(row, '\t');
    Id k;
    auto stop = gap.data() + gap.size();
    auto [at, error] = std::from_chars(gap.data(), stop, k);
    require(at == stop && error == std::errc(), "Invalid gap");
    auto a = take(row, '\t'), b = take(row, '\t'), words = take(row, '\t'),
         c = take(row, '\t'), d = row;
    require(!b.empty() && !words.empty() && !c.empty() &&
                d.find('\t') == View::npos,
            "Incorrect query width");
    auto token = [&](View word) {
      if (word == "START OF PARAGRAPH")
        return start;
      if (word == "END OF PARAGRAPH")
        return end;
      return vocabulary.lookup(word);
    };
    Text left{token(b)}, right{token(c)}, donor;
    while (!words.empty())
      donor.push_back(token(take(words, ' ')));
    require(donor.size() <= 4, "Unplanned interval length");
    Id mass = directory.insert(donor);
    Id narrow = compare(left, donor, right, mass);
    if (!a.empty())
      left.insert(left.begin(), token(a));
    if (!d.empty())
      right.push_back(token(d));
    Id wide = compare(left, donor, right, mass);
    requests.push_back({k, narrow, wide, register_span(mass, 0, 0)});
  }

  void batch(Id page, const Bytes &x, const Bytes &y, bool same,
             const Text &seen) {
    for (Id node : seen) {
      if (node < heads.size())
        for (Id i = heads[node]; i; i = uses[i].next)
          uses[i].count(node, x, y, same, page);
    }
  }

  void collect(const std::string &path, Id vocabulary) {
    std::ifstream input(path, std::ios::binary);
    require(input.good(), "Cannot open training cache");
    Id pages = 0, identical = 0;
    DWord old_words = 0, new_words = 0;
    Text x, y, seen, also;
    Bytes before(directory.used.size()), after(directory.used.size());
    while (input.peek() != EOF) {
      Id page = decode(input);
      Id m = decode(input);
      restore(input, m, vocabulary, x);
      Id n = decode(input);
      if (n)
        restore(input, n, vocabulary, y);
      ++pages;
      identical += !n;
      old_words += m;
      new_words += n ? n : m;
      directory.observe(x, before, seen);
      if (n)
        directory.observe(y, after, also);
      // A terminal ID on both sides is assessed exactly once per page.
      for (Id id : also)
        if (!before[id])
          seen.push_back(id);
      batch(page, before, n ? after : before, !n, seen);
      for (Id id : seen) {
        before[id] = 0;
        after[id] = 0;
      }
      seen.clear();
      also.clear();
      if (pages % 500000 == 0)
        std::cerr << pages << " pages\n";
    }
    require(input.eof(), "Training cache read error");
    std::cerr << "pages\t" << pages << "\nsame\t" << identical << "\nearlier\t"
              << old_words << "\nlater\t" << new_words << "\nspellings\t"
              << vocabulary << '\n';
  }

  void publish() const {
    for (auto q : requests) {
      std::cout << q.gap;
      uses[q.narrow].history.publish();
      uses[q.wide].history.publish();
      auto root = uses[q.donor].history;
      std::cout << '\t' << root.eligible << '\t' << root.gone << '\n';
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  observations::require(argc == 2, "Provide the training directory");
  std::string folder = argv[1];
  observations::Vocabulary lexicon;
  lexicon.load(folder + "/words");
  Id size = lexicon.size();
  Indices index(size);
  std::string line;
  while (std::getline(std::cin, line))
    index.ask(lexicon, line);
  observations::require(std::cin.eof(), "Failed to read queries");
  lexicon = observations::Vocabulary{};
  std::cerr << index.requests.size() << " requests, " << index.uses.size() - 1
            << " comparisons, " << index.directory.used.size() - 1
            << " prefixes\n";
  index.collect(folder + "/paragraphs", size);
  index.publish();
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
