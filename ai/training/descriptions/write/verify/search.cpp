// Independent enumeration. Store paths through visible Collections only.
// Count them at every training position. A second walk retains every witness
// used to choose a sample. No training position tables or writer headers.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace {
using U = uint32_t;
using Positions = std::vector<U>;
constexpr U limit = 48;
constexpr U no_group = UINT32_MAX;
using Text = std::vector<U>;

struct Node {
  U parent = 0;
  U width = 0;
  U matches = 0;
  U group = no_group;
  bool extends = false;
};
struct Run {
  U start, node, keep;
};

class Scan {
  Positions root;
  std::vector<Node> nodes{{}};
  std::unordered_map<uint64_t, U> branches;
  std::vector<Positions> paths;
  std::vector<Positions> groups;
  std::vector<std::vector<Run>> found;

  static uint64_t key(U p, U word) { return (uint64_t(p) << 32) | word; }
  U edge(U p, U word) {
    if (!word)
      throw std::runtime_error("Unexpected End");
    if (!p && word >= root.size())
      root.resize(size_t(word) + 1);
    U &child = p ? branches[key(p, word)] : root[word];
    if (!child) {
      nodes[p].extends = true;
      child = nodes.size();
      nodes.push_back(Node{p, nodes[p].width + 1});
    }
    return child;
  }

public:
  void ask(const Text &visible) {
    Positions ends;
    for (size_t i = 0; i < visible.size(); ++i) {
      U p = 0;
      for (size_t j = i; j < std::min(i + limit, visible.size()); ++j)
        p = edge(p, visible[j]);
      ends.push_back(p);
    }
    paths.push_back(std::move(ends));
  }

  void select() {
    for (const Positions &request : paths) {
      std::vector<Run> runs;
      U max = 0;
      for (U i = 0; i < request.size(); ++i) {
        U p = request[i];
        while (p && !nodes[p].matches)
          p = nodes[p].parent;
        if (p) {
          max = std::max(max, nodes[p].width);
          runs.push_back({i, p, 0});
        }
      }
      std::erase_if(runs, [&](const Run &r) {
        auto k = nodes[r.node].width;
        return k != max && k < std::max(U(3), max > 2 ? max - 2 : U(0));
      });
      std::ranges::sort(runs, {}, [&](const Run &r) {
        auto &d = nodes[r.node];
        return std::tuple{max - d.width, d.matches, r.start};
      });
      if (runs.size() > 64)
        runs.resize(64);
      for (auto &r : runs) {
        auto &d = nodes[r.node];
        r.keep = std::min(d.matches, d.width == max ? 2048u : 128u);
        if (d.group == no_group) {
          d.group = groups.size();
          groups.emplace_back().reserve(d.matches);
        }
      }
      found.push_back(std::move(runs));
    }
  }

  template <bool Collect> void walk(std::ifstream &in) {
    // Advance one full block per iteration with up to 47 following Masses.
    constexpr U block = 1 << 18;
    Text row(block + limit);
    in.clear();
    in.seekg(0, std::ios::end);
    auto bytes = in.tellg();
    if (bytes <= 0 || bytes % 4 || bytes / 4 >= no_group)
      throw std::runtime_error("Invalid training length");
    U size = bytes / 4;
    for (size_t begin = 0; begin < size; begin += block) {
      U n = std::min<size_t>(row.size(), size - begin);
      in.seekg(begin * 4);
      in.read(reinterpret_cast<char *>(row.data()), 4 * n);
      if (!in)
        throw std::runtime_error("Short training read");
      for (U j = 0; j < std::min(block, n); ++j) {
        U w = row[j];
        if (!w || w >= root.size())
          continue;
        U state = root[w];
        U next = j;
        while (state) {
          auto &node = nodes[state];
          if constexpr (Collect) {
            if (node.group != no_group)
              groups[node.group].push_back(begin + j);
          } else
            ++node.matches;
          if (!node.extends || ++next >= n || !row[next])
            break;
          auto hit = branches.find(key(state, row[next]));
          if (hit == branches.end())
            break;
          state = hit->second;
        }
      }
    }
  }

  // Physical positions break ties after 48 equal Masses or a common End.
  template <class Reader> void finish(const Reader &text) {
    for (auto &g : groups) {
      if (g.size() <= 128)
        continue;
      std::ranges::sort(g, [&](U a, U b) {
        U j = 0;
        while (j < limit && text[a + j] && text[a + j] == text[b + j])
          ++j;
        if (j == limit || text[a + j] == text[b + j])
          return a < b;
        return text[a + j] < text[b + j];
      });
    }
    for (size_t i = 0; i < found.size(); ++i) {
      for (auto run : found[i]) {
        auto &d = nodes[run.node];
        auto &sites = groups.at(d.group);
        if (sites.size() != d.matches)
          throw std::runtime_error("Different counts");
        std::cout << i << " " << run.start << " " << d.width << " "
                  << d.matches;
        for (U j = 0; j < run.keep; ++j)
          std::cout << " " << sites.at(uint64_t(j) * sites.size() / run.keep);
        std::cout << "\n";
      }
    }
  }
};
} // namespace

#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>

int main(int argc, char **argv) try {
  static_assert(std::endian::native == std::endian::little);
  if (argc != 2)
    throw std::runtime_error("Expected training text");
  std::ios::sync_with_stdio(false);
  std::string line;
  Scan scan;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    Text query;
    U word;
    while (in >> word)
      query.push_back(word);
    if (!in.eof())
      throw std::runtime_error("Malformed query");
    scan.ask(query);
  }
  std::ifstream in(argv[1], std::ios::binary);
  scan.walk<false>(in);
  scan.select();
  scan.walk<true>(in);
  int fd = open(argv[1], O_RDONLY);
  auto size = std::filesystem::file_size(argv[1]);
  auto begin = mmap(nullptr, size, PROT_READ, MAP_PRIVATE, fd, 0);
  if (fd < 0 || begin == MAP_FAILED)
    throw std::runtime_error("Cannot map words");
  auto words = static_cast<const U *>(begin);
  if (words[size / 4 - 1])
    throw std::runtime_error("Missing last End");
  scan.finish(words);
  close(fd);
  munmap(begin, size);
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
