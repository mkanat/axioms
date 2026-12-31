// Collect training occurrences of visible suffixes for free writing.
#include "sample.hpp"
#include <unordered_set>

struct Opening {
  const Text data;
  const std::vector<uint8_t> letters;
  Paths paths;
  std::vector<uint8_t> complete;
  Opening(const std::string &root, const std::string &dir)
      : data(read<Id>(dir + "/openings")),
        letters(read<uint8_t>(root + "/letters")),
        paths(letters.size(), data.size()), complete(data.size() + 1) {
    Id id = 0;
    for (auto w : data) {
      if (w)
        id = paths.insert(id, w);
      else {
        complete[id] = 1;
        id = 0;
      }
    }
  }
  // Longest previously observed opening around this point in a completed
  // training paragraph. Equal lengths choose the earliest left edge.
  Id match(Row r, Id at) const {
    Id best = 1, answer = 0;
    for (Id i = std::max<Id>(at, Width) + 1 - Width; i <= at; i++) {
      if (!letters[r[i]])
        continue;
      Id id = 0;
      for (Id j = i; j < i + Width; j++) {
        id = paths.get(id, r[j]);
        if (!id)
          break;
        if (j >= at && j + 1 - i > best && complete[id] && letters[r[j]]) {
          best = j + 1 - i;
          answer = encode(at - i, j - at);
        }
      }
    }
    return answer;
  }
};

struct Case {
  std::unordered_set<std::string> capital;
  std::ifstream text;
  std::string row;
  std::vector<uint8_t> bits;
  explicit Case(const std::string &root)
      : text(root + "/../articles/train.txt") {
    std::ifstream f(root + "/upper");
    std::string c;
    while (std::getline(f, c))
      capital.insert(c);
    if (!f.eof() || capital.empty() || !text)
      throw std::runtime_error("Missing case data");
  }
  void advance() {
    if (!std::getline(text, row))
      throw std::runtime_error("No raw line");
    bits.clear();
  }
  Id match(Row r, Id at) {
    if (bits.empty()) {
      bits.push_back(0);
      for (size_t i = 0; i < row.size();) {
        auto c = static_cast<unsigned char>(row[i]);
        size_t n = c < 128 ? 1 : c < 224 ? 2 : c < 240 ? 3 : 4;
        bits.push_back(c < 128 ? (c >= 'A' && c <= 'Z')
                               : capital.contains(row.substr(i, n)));
        i = row.find(' ', i);
        if (i == std::string::npos)
          break;
        i++;
      }
      bits.push_back(0);
      if (bits.size() != r.size())
        throw std::runtime_error("Case table misaligned");
    }
    if (!bits[at])
      return 0;
    Id l = at, h = at;
    while (h + 1 - l < Width && bits[l - 1])
      --l;
    while (h + 1 - l < Width && bits[h + 1])
      ++h;
    return encode(at - l, h - at);
  }
};

struct Every {
  Id last = 0, seen = 0, taken = 0;
  bool want(Id page, const Pool &p) {
    if (last == page)
      return false;
    last = page;
    Id ordinal = seen++;
    return taken < p.n && ordinal == (2 * taken + 1) * D(p.pages) / (2 * p.n);
  }
};

struct Selected {
  // Reverse the observed suffixes once so every width can be tested
  // against the same text position during a single sequential read.
  Paths paths;
  Text group;
  std::vector<Pool> pools{{}};
  std::vector<Every> counts;
  std::vector<Site> sites;

  Selected(const std::string &dir, const Text &x)
      : paths(*std::max_element(x.begin(), x.end()), x.size() * Width) {
    Prompt prompt(dir);
    std::vector<Request> requests;
    Id stored = 0;
    for (Id i = 0; i < x.size(); i++) {
      Request q = prompt.request(i);
      if (q.width) {
        Id node = 0;
        for (Id k = 0; k < q.width; k++)
          node = paths.insert(node, x[i - k]);
        if (node >= group.size())
          group.resize(node + 1);
        Id &id = group[node];
        if (!id) {
          id = pools.size();
          Id pages = prompt.cells[prompt.table[i][q.width - 1]].pages;
          auto n = std::min(pages, MaxPages);
          pools.push_back({stored, n, pages});
          stored += n;
        }
        q.group = id;
      }
      requests.push_back(q);
    }
    counts.resize(pools.size());
    std::cerr << pools.size() - 1 << " different suffixes, " << stored
              << " sites\n";
    if (D(stored) * sizeof(Site) > 3500000000ULL)
      throw std::runtime_error("Site capacity");
    sites.resize(stored);
    write(dir + "/requests", requests);
    write(dir + "/pools", pools);
  }
  void process(Row r, Location pos, const Opening &names, Case &forms) {
    forms.advance();
    for (Id i = 1; i + 1 < r.size(); i++) {
      Id node = 0;
      for (Id k = 0; k < Width; k++) {
        node = paths.get(node, r[i - k]);
        if (!node)
          break;
        Id a = group[node];
        if (!a || !counts[a].want(pos.page, pools[a]))
          continue;
        Site &s = sites[pools[a].first + counts[a].taken++];
        s.page = pos.page;
        s.row = pos.row;
        s.start = i - 1;
        s.lead = names.match(r, i);
        s.caps = forms.match(r, i);
        for (Id j = 0; j < Ahead && r[i + 1 + j]; j++)
          s.next[j] = r[i + 1 + j];
      }
    }
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error("Expected study folder, split and indices");
  std::string root = argv[1], out = argv[2];
  Selected selected(out, read<Id>(out + "/text"));
  Opening names(root, out);
  Case forms(root);
  training(argc, argv, [&](Row r, Location pos) {
    selected.process(r, pos, names, forms);
  });
  for (size_t i = 1; i < selected.pools.size(); i++) {
    auto &p = selected.pools[i];
    auto &c = selected.counts[i];
    if (c.seen != p.pages || c.taken != p.n)
      throw std::runtime_error("Miscounted training pages");
  }
  if (forms.text.peek() != std::ifstream::traits_type::eof())
    throw std::runtime_error("Some case rows remain");
  write(out + "/sites", selected.sites);
}
