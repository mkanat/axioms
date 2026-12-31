// Replay only the public key labels. No search code or row addresses from
// extend.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <span>
#include <sstream>
#include <stdexcept>
#include <vector>

using Word = std::uint32_t;
using Row = std::vector<Word>;
using Bag = std::map<Row, Word>;

Bag load(const char *name) {
  std::ifstream data(name, std::ios::binary);
  auto read = [&] {
    Word w;
    if (!data.read(reinterpret_cast<char *>(&w), sizeof w))
      throw std::runtime_error("Truncated input");
    return w;
  };
  if (read() || read())
    throw std::runtime_error("Missing prefix");
  Bag bag;
  while (data.peek() != EOF) {
    Row row;
    while (Word w = read())
      row.push_back(w);
    if (row.empty())
      throw std::runtime_error("Empty row");
    ++bag[row];
  }
  if (!data.eof() || bag.empty())
    throw std::runtime_error("Invalid input");
  return bag;
}

struct Cell {
  Word offset, mass;
};

struct Key {
  bool relative;
  int order;
  std::vector<Cell> cells;

  Key(const std::string &line, int limit) {
    std::istringstream in(line);
    relative = in.peek() == 'R';
    if (relative)
      in.get();
    if (!(in >> order) || order < (relative ? 3 : 2) || order > limit)
      throw std::runtime_error("Invalid order");
    while ((in >> std::ws).peek() != EOF) {
      Cell c{};
      if ((order != 2 && !(in >> c.offset)) || !(in >> c.mass) || !c.mass ||
          (!cells.empty() && c.offset <= cells.back().offset))
        throw std::runtime_error("Malformed cell");
      cells.push_back(c);
    }
    size_t bound = order == 2 ? 1 : order - (relative ? 1 : 2);
    if (cells.empty() || cells.size() > bound ||
        (relative && cells.front().offset))
      throw std::runtime_error("Invalid key");
  }
};

struct Hit {
  Word position, id;
};

// Each posting is immutable. Removed types stay in place with weight zero.
struct Index {
  std::vector<Bag::value_type *> types;
  std::vector<std::vector<Hit>> by_mass;

  explicit Index(Bag &bag) {
    for (auto &item : bag) {
      const Row &row = item.first;
      Word id = types.size();
      types.push_back(&item);
      for (Word pos = 0; pos < row.size(); ++pos) {
        Word w = row[pos];
        if (w >= by_mass.size())
          by_mass.resize(size_t(w) + 1);
        by_mass[w].push_back({pos, id});
      }
    }
    for (auto &list : by_mass)
      std::ranges::sort(list, {}, &Hit::position);
  }

  std::span<const Hit> candidates(Cell c, bool shift) const {
    const auto &list = by_mass.at(c.mass);
    if (shift)
      return list;
    return std::ranges::equal_range(list, c.offset, {}, &Hit::position);
  }

  Word remove(const Key &key) {
    bool shift = key.relative || key.order == 2;
    Cell pivot = key.cells.front();
    auto hits = candidates(pivot, shift);
    for (Cell c : key.cells) {
      auto other = candidates(c, shift);
      if (other.size() < hits.size()) {
        pivot = c;
        hits = other;
      }
    }
    Word *match = nullptr;
    for (auto [pos, id] : hits) {
      auto &[row, copies] = *types[id];
      if (!copies || pos < pivot.offset)
        continue;
      size_t base = pos - pivot.offset;
      if (key.cells.back().offset >= row.size() - base)
        continue;
      if (!std::ranges::all_of(key.cells, [&](Cell c) {
            return row[base + c.offset] == c.mass;
          }))
        continue;
      if (match || (key.order == 2 && copies != 1))
        throw std::runtime_error("Multiple matches");
      match = &copies;
    }
    if (!match)
      throw std::runtime_error("Missing match");
    Word n = *match;
    *match = 0;
    return n;
  }
};

int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::runtime_error("Usage: replay text order output.rows < trace");
  int limit = std::stoi(argv[2]);
  if (limit < 3 || limit > 5)
    throw std::runtime_error("Unsupported order");
  Bag bag = load(argv[1]);
  Index index(bag);
  size_t singles = 0, absolute = 0, relative = 0, removed = 0;
  std::string line;
  while (std::getline(std::cin, line)) {
    try {
      Key key(line, limit);
      removed += index.remove(key);
      ++(key.relative ? relative : key.order == 2 ? singles : absolute);
    } catch (const std::exception &error) {
      std::cerr << "Key " << singles + absolute + relative + 1 << " [" << line
                << "] ";
      throw;
    }
  }
  if (!std::cin.eof())
    throw std::runtime_error("Trace read failed");
  size_t left = 0, types = 0;
  std::ofstream output(argv[3]);
  for (const auto &[row, copies] : bag)
    if (copies) {
      ++types;
      left += copies;
      output << copies;
      for (Word w : row)
        output << ' ' << w;
      output << '\n';
    }
  output.close();
  if (!output)
    throw std::runtime_error("Residual write failed");
  std::cout << singles << '\t' << absolute << '\t' << relative << '\t'
            << removed << '\t' << left << '\t' << types << '\n';
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
