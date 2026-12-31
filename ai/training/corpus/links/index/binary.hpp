// Shared fixed-width I/O only. The writer and verifier compute their own keys.
#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Table = std::vector<Id>;
using Path = std::filesystem::path;
constexpr size_t capacity = 1 << 15;

template <class T> size_t length(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  if (bytes % sizeof(T) || bytes / sizeof(T) > std::numeric_limits<Id>::max())
    throw std::runtime_error("Invalid file size for " + path.string());
  return bytes / sizeof(T);
}

template <class T> void load(std::ifstream &file, T *dst, size_t n) {
  if (n && !file.read(reinterpret_cast<char *>(dst), n * sizeof(T)))
    throw std::runtime_error("Incomplete binary input");
}

inline Table read(const Path &path) {
  Table v(length<Id>(path));
  std::ifstream f(path, std::ios::binary);
  load(f, v.data(), v.size());
  return v;
}

template <class T> class Input {
  std::ifstream file;
  size_t left, first = 0, stop = 0;
  std::vector<T> buffer;

public:
  explicit Input(const Path &path)
      : file(path, std::ios::binary), left(length<T>(path)),
        buffer(std::min(capacity, left)) {}
  bool next(T &x) {
    if (first == stop) {
      if (!left)
        return false;
      stop = std::min(left, capacity);
      load(file, buffer.data(), stop);
      left -= stop;
      first = 0;
    }
    x = buffer[first++];
    return true;
  }
};

template <class T> class Output {
  std::ofstream file;
  std::vector<T> buffer;
  void emit() {
    if (buffer.empty())
      return;
    file.write(reinterpret_cast<const char *>(buffer.data()),
               buffer.size() * sizeof(T));
    buffer.clear();
  }

public:
  explicit Output(const Path &path) : file(path, std::ios::binary) {
    file.exceptions(std::ios::badbit | std::ios::failbit);
    buffer.reserve(capacity);
  }
  void put(T x) {
    buffer.push_back(x);
    if (buffer.size() == capacity)
      emit();
  }
  void close() {
    emit();
    file.close();
  }
};
