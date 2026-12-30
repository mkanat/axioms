// A direct-access grammar with a size-optimal choice of aligned levels.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Id = uint32_t;
using Size = uint64_t;
using Bytes = std::vector<uint8_t>;
constexpr int header = 10;   // SR01 header
constexpr int levels = 16;   // allow 1 through 65,536 entries per block
constexpr int directory = 6; // block exponent, ID width, four-byte byte offset
constexpr int guard = 3; // allow four-byte reads across the last packed field

Id read32(const Bytes &data, Size offset) {
  return data[offset] | (Id(data[offset + 1]) << 8) |
         (Id(data[offset + 2]) << 16) | (Id(data[offset + 3]) << 24);
}
void write32(Bytes &data, Size offset, Id value) {
  for (int i = 0; i < 4; ++i)
    data[offset + i] = value >> (8 * i);
}

struct Level {
  // ID at each aligned block position and first position for every ID.
  // The all-zero block is reserved as ID zero for padding at every size.
  std::vector<Id> ids, first;
  int width = 4;
};
using Levels = std::array<Level, levels + 1>;
Levels intern(const Bytes &bytes, Id length) {
  Levels table;
  auto &base = table[0];
  base.ids.reserve(length);
  for (Id i = 0; i < length; ++i)
    base.ids.push_back((bytes[header + i / 2] >> (4 * (i % 2))) & 15);
  for (int s = 1; s <= levels; ++s) {
    const auto &lower = table[s - 1].ids;
    auto &current = table[s];
    current.ids.reserve((lower.size() + 1) / 2);
    std::unordered_map<Size, Id> unique;
    unique.emplace(0, 0);
    current.first.push_back(0);
    for (Id i = 0; i < lower.size(); i += 2) {
      Size key =
          (Size(lower[i]) << 32) | (i + 1 < lower.size() ? lower[i + 1] : 0);
      auto [it, added] = unique.try_emplace(key, unique.size());
      if (added)
        current.first.push_back(i / 2);
      current.ids.push_back(it->second);
    }
    current.width = std::max(1, int(std::bit_width(unique.size() - 1)));
  }
  return table;
}

Size cost(Size count, int width) { return directory + (count * width + 7) / 8; }
struct Plan {
  Size size = std::numeric_limits<Size>::max();
  std::vector<int> path;
};
// A path with k probes has a top-level ID array and k-1 dictionaries.
// Only retain the best path for each level and probe budget.
std::vector<Plan> choose(const Levels &table) {
  std::array<Plan, levels + 1> plans;
  plans[0] = {0, {0}};
  std::vector<Plan> choices;
  for (int depth = 1; depth <= levels; ++depth) {
    auto next = plans;
    Plan best;
    for (int s = 1; s <= levels; ++s) {
      for (int t = 0; t < s; ++t) {
        if (plans[t].path.empty())
          continue;
        Size children = Size(table[s].first.size()) << (s - t);
        Size size = cost(children, table[t].width) + plans[t].size;
        if (size < next[s].size) {
          next[s] = {size, plans[t].path};
          next[s].path.insert(next[s].path.begin(), s);
        }
      }
      Size size = header + 1 + guard +
                  cost(table[s].ids.size(), table[s].width) + next[s].size;
      if (size < best.size)
        best = {size, next[s].path};
    }
    if (choices.empty() || best.size < choices.back().size)
      choices.push_back(best);
    plans = next;
  }
  return choices;
}

Bytes serialize(const Bytes &source, const Levels &table, const Plan &plan) {
  Bytes data(plan.size, 0);
  std::copy_n(source.begin(), header, data.begin());
  data[1] = 'B'; // SB01 distinguishes a grammar from the literal SR01 list.
  data[header] = plan.path.size();
  Size address = header + 1 + directory * plan.path.size();
  int parent = -1;
  for (Size k = 0; k < plan.path.size(); ++k) {
    int level = plan.path[k];
    auto &current = table[level];
    Size slot = header + 1 + k * directory;
    data[slot] = level;
    data[slot + 1] = current.width;
    write32(data, slot + 2, address);
    Size buffer = 0;
    int bits = 0;
    auto append = [&](Id x) {
      buffer |= Size(x) << bits;
      bits += current.width;
      while (bits >= 8) {
        data.at(address++) = uint8_t(buffer);
        bits -= 8;
        buffer >>= 8;
      }
    };
    if (parent < 0) {
      for (Id x : current.ids)
        append(x);
    } else {
      auto &first = table[parent].first;
      Id fan = 1u << (parent - level);
      for (Id id = 0; id < first.size(); ++id)
        for (Id j = 0; j < fan; ++j) {
          Id pos = first[id] * fan + j;
          append(id && pos < current.ids.size() ? current.ids[pos] : 0);
        }
    }
    if (bits)
      data.at(address++) = uint8_t(buffer);
    parent = level;
  }
  if (address + guard != data.size())
    throw std::runtime_error("size mismatch");
  return data;
}

// Interpret a serialized grammar directly, without any compiler structures.
Id lookup(const Bytes &data, Id i) {
  Id id = 0;
  int previous = 0;
  for (Id k = 0; k < data[header]; ++k) {
    Id slot = header + 1 + directory * k;
    int level = data[slot], width = data[slot + 1];
    Id index = i >> level;
    if (k) {
      int shift = previous - level;
      index = (id << shift) + (index & ((1u << shift) - 1));
    }
    Size bit = Size(index) * width;
    Id word = read32(data, read32(data, slot + 2) + bit / 8);
    id = (word >> (bit % 8)) & ((1u << width) - 1);
    previous = level;
  }
  return id;
}

Id literal(const Bytes &data, Id i) {
  return (data[header + i / 2] >> (4 * (i % 2))) & 15;
}

void measure(const std::string &label, Id length, const Bytes &source,
             const std::vector<Bytes> &grammars) {
  using Clock = std::chrono::steady_clock;
  std::mt19937 random(231);
  std::uniform_int_distribution<Id> sample(0, length - 1);
  std::vector<Id> indices(32768), answers(indices.size()),
      reference(indices.size());
  std::vector<const Bytes *> choices{&source};
  for (const auto &g : grammars)
    choices.push_back(&g);
  for (int block = 0; block <= 24; ++block) {
    for (Id &i : indices)
      i = sample(random);
    bool have_reference = false;
    std::shuffle(choices.begin(), choices.end(), random);
    for (auto data : choices) {
      bool raw = data == &source;
      auto start = Clock::now();
      if (raw) {
        for (Id i = 0; i < indices.size(); ++i)
          answers[i] = literal(source, indices[i]);
      } else {
        for (Id i = 0; i < indices.size(); ++i)
          answers[i] = lookup(*data, indices[i]);
      }
      auto stop = Clock::now();
      if (!have_reference) {
        reference = answers;
        have_reference = true;
      } else if (answers != reference)
        throw std::runtime_error("bad answer");
      double ns =
          std::chrono::duration<double, std::nano>(stop - start).count() /
          indices.size();
      if (block)
        std::cerr << label << ',' << block << ',' << (raw ? 1 : (*data)[header])
                  << ',' << ns << '\n';
    }
  }
}

void run(std::string label, const Bytes &source) {
  if (source.size() < header ||
      std::string(source.begin(), source.begin() + 4) != "SR01" ||
      source[8] != 16 || source[9] != 4)
    throw std::runtime_error("bad header");
  Size n = read32(source, 4);
  if (n < 2 || n > 8192)
    throw std::runtime_error("unsupported input size");
  Id length = n * (n - 1) / 2;
  if (source.size() != header + (length + 1) / 2)
    throw std::runtime_error("bad size");
  std::vector<Plan> choices;
  std::vector<Bytes> grammars;
  {
    auto table = intern(source, length);
    choices = choose(table);
    for (const auto &plan : choices)
      grammars.push_back(serialize(source, table, plan));
  }
  for (Id k = 0; k < grammars.size(); ++k) {
    auto &encoded = grammars[k];
    auto &plan = choices[k];
    Bytes copy(source.size(), 0);
    std::copy_n(encoded.begin(), header, copy.begin());
    copy[1] = 'R';
    for (Id i = 0; i < length; ++i)
      copy[header + i / 2] |= lookup(encoded, i) << (4 * (i % 2));
    if (copy != source)
      throw std::runtime_error("reconstruction failed");
    std::cout << label << ',' << length << ',' << source.size() << ','
              << encoded.size() << ','
              << std::min(source.size(), encoded.size()) << ','
              << plan.path.size() << ',';
    for (int s : plan.path)
      std::cout << (s == plan.path.front() ? "" : " ") << (1 << s);
    std::cout << '\n' << std::flush;
  }
  measure(label, length, source, grammars);
}

Bytes read_file(const char *path) {
  std::ifstream input(path, std::ios::binary);
  if (!input)
    throw std::runtime_error(path);
  return Bytes(std::istreambuf_iterator<char>(input), {});
}
int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("expected word and semantic rank files");
  std::cout << "case,entries,packed,grammar,min_bytes,probes,block_lengths\n";
  std::cerr << "case,block,probes,ns_per_lookup\n";
  auto data = read_file(argv[1]);
  run("word", data);
  run("semantic", read_file(argv[2]));
  // Use the same length and encoding for controls. All values are nibbles.
  Size n = read32(data, 4);
  Id length = n * (n - 1) / 2;
  std::mt19937 random(647);
  auto fill = [&](auto f) {
    std::fill(data.begin() + header, data.end(), 0);
    for (Id i = 0; i < length; ++i)
      data[header + i / 2] |= (f(i) & 15) << (4 * (i % 2));
  };
  std::array<Id, 1024> motif;
  for (auto &value : motif)
    value = random() & 15;
  for (Id period : {1024, 1023}) {
    fill([&](Id i) { return motif[i % period]; });
    run("period" + std::to_string(period), data);
  }
  fill([&](Id i) { return std::popcount(i); });
  run("popcount_mod16", data);
  fill([&](Id) { return random(); });
  run("random", data);
}
