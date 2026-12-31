// Independent audit of the strongest letter examples. Read train.txt in
// order. Keep every gap, recording exact matches and one-column misses.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Count = std::uint64_t;
struct Evidence {
  Count n = 0;
  unsigned row = 0, slot = 0;
  void add(unsigned r, unsigned i) {
    if (!n) {
      row = r;
      slot = i;
    }
    ++n;
  }
};
struct Probe {
  unsigned page, correct;
  std::string frame;
  std::array<std::array<Evidence, 2>, 9> seen{};
  std::array<std::array<Count, 2>, 256> hist{};
};

struct Check {
  std::vector<std::string> letters;
  std::vector<Probe> probes;
  std::array<std::vector<unsigned>, 26 * 26> pairs;
  Count gaps = 0;
  unsigned rows = 0;

  static unsigned key(char a, char b) { return 26 * (a - 'a') + (b - 'a'); }

  Check() : letters(0x110000) {
    unsigned n;
    std::cin >> n;
    while (n--) {
      unsigned cp;
      std::string x;
      std::cin >> cp >> x;
      letters.at(cp) = x;
    }
    Probe q{};
    while (std::cin >> q.page >> q.correct >> q.frame) {
      if (q.frame.size() != 10 || q.correct < 1 || q.correct > 2)
        throw std::runtime_error("Malformed probe");
      pairs.at(key(q.frame[4], q.frame[5])).push_back(probes.size());
      probes.push_back(q);
    }
    if (probes.empty())
      throw std::runtime_error("No probes");
  }

  void scan(const char *filename) {
    std::ifstream input(filename);
    std::string line, word;
    std::vector<unsigned char> cuts;
    while (std::getline(input, line)) {
      word.assign(4, '.');
      cuts.clear();
      bool cut = true;
      for (size_t p = 0; p < line.size();) {
        auto c = static_cast<unsigned char>(line[p++]);
        unsigned cp = c;
        if (c >= 128) {
          unsigned width = c >= 240 ? 3 : c >= 224 ? 2 : 1;
          cp = c & (63 >> width);
          while (width--) {
            unsigned char u = line.at(p++);
            if ((u & 192) != 128)
              throw std::runtime_error("Invalid input");
            cp = (cp << 6) | (u & 63);
          }
        }
        auto &value = letters.at(cp);
        if (value == "-")
          cut = true;
        else
          for (char x : value) {
            word.push_back(x);
            cuts.push_back(cut);
            cut = false;
          }
      }
      word.append(4, '.');
      if (cuts.size() > 1)
        gaps += cuts.size() - 1;
      for (unsigned i = 0; i + 1 < cuts.size(); ++i) {
        const auto &ids = pairs[key(word[i + 4], word[i + 5])];
        for (auto ix : ids) {
          auto &q = probes[ix];
          unsigned miss = 0, matched = 255;
          for (unsigned j = 0; j < 10; ++j)
            if (word[i + j] != q.frame[j]) {
              unsigned k = j < 4 ? j + 1 : j - 1;
              matched ^= 1u << (k - 1);
              miss = miss ? 9 : k;
            }
          ++q.hist[matched][cuts[i + 1]];
          if (miss < 9)
            q.seen[miss][cuts[i + 1]].add(rows, i);
        }
      }
      ++rows;
    }
    if (!input.eof())
      throw std::runtime_error("Incomplete text");
  }
  void report(const char *path) {
    std::ofstream file(path);
    file << "page\tmask\twithin\tboundary\n";
    std::cerr << rows << ' ' << gaps << '\n';
    for (auto &q : probes) {
      for (unsigned i = 0; i < 256; ++i)
        file << q.page << '\t' << i << '\t' << q.hist[i][0] << '\t'
             << q.hist[i][1] << '\n';
      for (unsigned miss = 0; miss <= 8; ++miss) {
        auto &same = q.seen[miss][q.correct - 1],
             &other = q.seen[miss][2 - q.correct];
        if (!miss ? (!same.n || other.n) : !other.n)
          throw std::runtime_error("Incorrect claim of minimum eight");
        auto &example = miss ? other : same;
        std::cout << q.page << ' ' << miss << ' ' << same.n << ' ' << other.n
                  << ' ' << example.row << ' ' << example.slot << '\n';
      }
    }
    file.close();
    if (!file)
      throw std::runtime_error("Incomplete count file");
  }
};
int main(int argc, char **argv) try {
  if (argc != 3)
    return 2;
  Check check;
  check.scan(argv[1]);
  check.report(argv[2]);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
