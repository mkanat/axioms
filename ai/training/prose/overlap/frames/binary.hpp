// Fixed-width little-endian working tables.
#pragma once

#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <limits>
#include <stdexcept>
#include <vector>

using Id = std::uint32_t;
using Wide = std::uint64_t;
using Path = std::filesystem::path;
using Words = std::vector<Id>;
static_assert(std::endian::native == std::endian::little);

inline void check(bool condition, const char *message) {
  if (!condition)
    throw std::runtime_error(message);
}

template <class T> std::size_t count(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  check(bytes % sizeof(T) == 0 &&
            bytes / sizeof(T) < std::numeric_limits<Id>::max(),
        "Invalid table");
  return bytes / sizeof(T);
}

template <class T> std::vector<T> read(const Path &path) {
  std::vector<T> values(count<T>(path));
  std::ifstream input(path, std::ios::binary);
  check(bool(input.read(reinterpret_cast<char *>(values.data()),
                        values.size() * sizeof(T))),
        "Short read");
  return values;
}

template <class T> void save(const Path &path, const std::vector<T> &values) {
  std::ofstream out(path, std::ios::binary);
  out.write(reinterpret_cast<const char *>(values.data()),
            values.size() * sizeof(T));
  out.close();
  check(bool(out), "Short write");
}
