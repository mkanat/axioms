// Read bounded blocks of PG-19 token IDs, checking every book and paragraph.
#pragma once

#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Count = std::uint64_t;
using Path = std::filesystem::path;

inline void require(bool ok, const char *message) {
  if (!ok)
    throw std::runtime_error(message);
}

template <class T> std::vector<T> load(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  require(bytes && !(bytes % sizeof(T)), "wrong file size");
  std::vector<T> out(bytes / sizeof(T));
  std::ifstream f(path, std::ios::binary);
  require(bool(f.read(reinterpret_cast<char *>(out.data()), bytes)),
          "read failed");
  return out;
}

template <class T> void dump(const Path &path, const std::vector<T> &data) {
  std::ofstream f(path, std::ios::binary);
  f.write(reinterpret_cast<const char *>(data.data()), data.size() * sizeof(T));
  f.close();
  require(bool(f), "write failed");
}

class Stream {
  std::ifstream file;
  std::vector<Id> buffer = std::vector<Id>(1 << 20);
  std::size_t start = 0, stop = 0;

public:
  explicit Stream(const Path &path) : file(path, std::ios::binary) {
    require(bool(file), "missing token stream");
  }
  bool next(Id &token) {
    if (start == stop) {
      file.read(reinterpret_cast<char *>(buffer.data()),
                buffer.size() * sizeof(Id));
      auto n = file.gcount();
      require(!file.bad() && n % sizeof(Id) == 0, "broken token stream");
      start = 0;
      stop = n / sizeof(Id);
      if (!stop)
        return false;
    }
    token = buffer[start++];
    return true;
  }
};

template <class F>
void books(const Path &path, const Path &ledger, std::size_t vocab,
           F &&process) {
  Stream in(path);
  Id token;
  for (int i = 0; i < 2; ++i)
    require(in.next(token) && !token, "initial paragraph markers missing");
  std::ifstream f(ledger);
  std::string book;
  Count rows, tokens, total = 0, retained = 0;
  bool use;
  std::vector<Id> row;
  while (f >> book >> rows >> tokens >> use) {
    Count n = 0;
    for (Count p = 0; p < rows; ++p) {
      row.clear();
      while (true) {
        require(in.next(token) && token < vocab, "unknown token");
        if (!token)
          break;
        row.push_back(token);
      }
      n += row.size();
      process(use, p == 0, row);
    }
    require(n == tokens, "book counts disagree");
    ++total;
    if (use)
      retained += tokens;
  }
  require(f.eof() && total && retained && !in.next(token),
          "incomplete book ledger");
  std::cout << "books " << total << " retained tokens " << retained << '\n';
}
