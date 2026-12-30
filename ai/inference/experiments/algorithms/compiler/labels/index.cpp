// Build eight immutable label sections for the same trusted Linux benchmark
// fixture. Little-endian, 32-bit section offsets and Entity IDs throughout.
#include <algorithm>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string_view>
#include <sys/resource.h>
#include <vector>
#include <zlib.h>

using U = uint32_t;
using Text = std::string_view;
using Array = std::vector<U>;
enum Method : U { Prefix, Sorted, Probe, Bucket, Dense, One, Four, Packed };
static_assert(std::endian::native == std::endian::little);
const U missing = UINT32_MAX;

struct Labels {
  const U *start;
  const char *bytes;
  Text operator[](U id) const {
    return {bytes + start[id], start[id + 1] - start[id]};
  }
};

U prefix(Text s) {
  return (U(uint8_t(s[0])) << 8) + (s.size() > 1 ? uint8_t(s[1]) : 0);
}
U bucket(Text s, U n) {
  return crc32(0, reinterpret_cast<const Bytef *>(s.data()), s.size()) % n;
}

struct Index {
  U mode, capacity;
  const U *directory, *ids;
  Labels labels;
  explicit Index(const U *base)
      : mode(base[0]), capacity(base[1]), directory(base + 4),
        ids(directory + base[2]),
        labels{ids + base[3], reinterpret_cast<const char *>(base)} {}
  Text label(U id) const {
    if (mode != Packed)
      return labels[id];
    const auto *p = labels.bytes + labels.start[id];
    uint16_t length;
    std::memcpy(&length, p, 2);
    return {p + 6, length};
  }
  U find(Text key) const {
    if (mode == Probe) {
      for (U slot = bucket(key, capacity); ids[slot];
           slot = slot + 1 == capacity ? 0 : slot + 1) {
        U id = ids[slot] - 1;
        if (labels[id] == key)
          return id;
      }
    } else if (mode == Packed) {
      U b = bucket(key, capacity);
      for (U j = directory[b]; j < directory[b + 1];) {
        const auto *p = labels.bytes + j;
        uint16_t length;
        std::memcpy(&length, p, 2);
        if (Text(p + 6, length) == key) {
          U id;
          std::memcpy(&id, p + 2, 4);
          return id;
        }
        j += length + 6;
      }
    } else if (mode >= Bucket) {
      U b = bucket(key, capacity);
      for (U j = directory[b]; j < directory[b + 1]; j++) {
        U id = mode == Bucket ? ids[j] : j;
        if (labels[id] == key)
          return id;
      }
    } else {
      U b = prefix(key), lo = directory[b], hi = directory[b + 1];
      while (lo < hi) {
        U mid = lo + (hi - lo) / 2;
        U id = mode == Prefix ? ids[mid] : mid;
        int delta = labels[id].compare(key);
        if (!delta)
          return id;
        if (delta < 0)
          lo = mid + 1;
        else
          hi = mid;
      }
    }
    return missing;
  }
};

// One call per batch, with the same UTF-8 byte strings as the Python reader.
extern "C" void lookup(const U *base, const U *offsets, const char *data, U n,
                       U *out) {
  const Index index(base);
  Labels labels{offsets, data};
  for (U i = 0; i < n; ++i)
    out[i] = index.find(labels[i]);
}

#ifndef LIBRARY
Array compile(Labels input, U n, U mode) {
  Array directory, ids, starts(n + 1), order(n);
  std::iota(order.begin(), order.end(), 0);
  U capacity;
  if (mode == Probe) {
    capacity = n + n / 2 + 1;
    ids.resize(capacity);
    for (U i = 0; i < n; ++i) {
      U p = bucket(input[i], capacity);
      while (ids[p])
        p = p + 1 == capacity ? 0 : p + 1;
      ids[p] = i + 1;
    }
  } else {
    bool sorted = mode == Prefix || mode == Sorted;
    capacity = sorted ? 65536
                      : n / (mode == One    ? 1
                             : mode == Four ? 4
                                            : 2) +
                            1;
    directory.resize(capacity + 1);
    Array keys(n);
    for (U i = 0; i < n; ++i) {
      keys[i] = sorted ? prefix(input[i]) : bucket(input[i], capacity);
      ++directory[keys[i] + 1];
    }
    std::partial_sum(directory.begin(), directory.end(), directory.begin());
    auto next = directory;
    for (U i = 0; i < n; ++i)
      order[next[keys[i]]++] = i;
    if (sorted)
      for (U i = 0; i < capacity; ++i)
        std::sort(order.begin() + directory[i],
                  order.begin() + directory[i + 1],
                  [&](U a, U b) { return input[a] < input[b]; });
    if (mode == Prefix || mode == Bucket) {
      ids = order;
      std::iota(order.begin(), order.end(), 0);
    }
  }
  Array result{mode, capacity, U(directory.size()), U(ids.size())};
  result.insert(result.end(), directory.begin(), directory.end());
  result.insert(result.end(), ids.begin(), ids.end());
  U offset = result.size();
  starts[0] = (offset + n + 1) * sizeof(U);
  for (U i = 0; i < n; ++i)
    starts[i + 1] =
        starts[i] + input[order[i]].size() + (mode == Packed ? 6 : 0);
  result.resize((starts[n] + 3) / 4);
  if (mode == Packed) {
    for (U i = 0; i <= capacity; ++i)
      result[4 + i] = starts[directory[i]];
    for (U i = 0; i < n; ++i) {
      const auto key = input[order[i]];
      if (key.size() > UINT16_MAX)
        throw std::length_error("Label too long");
      result[offset + order[i]] = starts[i];
      char *dest = reinterpret_cast<char *>(result.data()) + starts[i];
      uint16_t length = key.size();
      std::memcpy(dest, &length, 2);
      std::memcpy(dest + 2, &order[i], 4);
      std::memcpy(dest + 6, key.data(), key.size());
    }
    return result;
  }
  std::copy(starts.begin(), starts.end(), result.begin() + offset);
  for (U i = 0; i < n; ++i) {
    auto key = input[order[i]];
    std::memcpy(reinterpret_cast<char *>(result.data()) + starts[i], key.data(),
                key.size());
  }
  return result;
}

int main(int argc, char **argv) {
  if (argc != 4)
    return 1;
  std::ifstream f(argv[1], std::ios::binary | std::ios::ate);
  auto length = f.tellg();
  if (length <= 0 || length > 256 * 1024 * 1024)
    return 2;
  f.seekg(0);
  Array buffer((length + std::streamoff(3)) / 4);
  if (!f.read(reinterpret_cast<char *>(buffer.data()), length))
    return 3;
  U mode = std::stoul(argv[2]), n = buffer[0];
  Labels input{buffer.data() + 1,
               reinterpret_cast<const char *>(buffer.data() + n + 2)};
  auto start = std::chrono::steady_clock::now();
  Array result = compile(input, n, mode);
  std::ofstream out(argv[3], std::ios::binary);
  out.write(reinterpret_cast<const char *>(result.data()), result.size() * 4);
  out.close();
  if (!out)
    return 4;
  auto dt = std::chrono::steady_clock::now() - start;
  rusage stats{};
  getrusage(RUSAGE_SELF, &stats);
  Index index(result.data());
  for (U i = 0; i < n; ++i) {
    U id = index.find(input[i]);
    if (id >= n || index.label(id) != input[i] ||
        ((mode != Dense && mode != One && mode != Four && mode != Sorted) &&
         id != i))
      return 5;
  }
  std::cout << std::chrono::duration_cast<std::chrono::nanoseconds>(dt).count()
            << ',' << result.size() * 4 << ',' << stats.ru_maxrss << '\n';
}
#endif
