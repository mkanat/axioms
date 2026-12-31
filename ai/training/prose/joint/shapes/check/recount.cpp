// Independent sample. Map relevant spellings to short row and column numbers.
// At each possible answer inspect the five previous positions. Paragraph
// boundaries clear all previous positions after offering End itself.
#include "origins.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Id = std::uint32_t;
using Counter = std::uint64_t;
struct Question {
  Id a, b, answer;
};
struct Labels {
  std::uint16_t visible = 0, answer = 0;
};

std::vector<Question> questions(const char *path) {
  std::ifstream stream(path);
  if (!stream)
    throw std::runtime_error("No requested keys");
  std::vector<Question> rows;
  Question q{};
  while (stream >> q.a >> q.b >> q.answer) {
    if (!q.a)
      throw std::runtime_error("Invalid origin");
    rows.push_back(q);
  }
  if (rows.empty() || !stream.eof())
    throw std::runtime_error("Bad requested keys");
  return rows;
}

struct Data {
  origins::Ballots ballots;
  std::vector<Labels> names;
  Id stride = 1;
  std::vector<Id> first, middle;
  std::vector<std::array<Counter, 5>> pairs;
  std::vector<std::array<Counter, 10>> triples;
  std::vector<Counter> frequency;
  std::array<Id, 5> prior{};

  Id first_at(Question q) const {
    return Id(names[q.answer].answer) * stride + names[q.a].visible;
  }

  Id second_at(Question q) const {
    return first[first_at(q)] * stride + names[q.b].visible;
  }

  void allocate(const std::vector<Question> &keys, Id words,
                const std::vector<origins::Opening> &openings) {
    // A previously unseen spelling can be requested at a visible position.
    for (auto &x : openings)
      for (auto w : x.visible)
        words = std::max(words, w + 1);
    for (auto q : keys)
      words = std::max({words, q.a + 1, q.b + 1, q.answer + 1});
    names.resize(words);
    Id columns = 1;
    auto visible = [&](Id w) -> Id {
      if (w && !names[w].visible) {
        if (stride >= 65536)
          throw std::runtime_error("Too many visible symbols");
        names[w].visible = stride++;
      }
      return names[w].visible;
    };
    for (auto &x : openings)
      for (auto w : x.visible)
        visible(w);
    for (auto q : keys) {
      visible(q.a);
      visible(q.b);
      if (!names[q.answer].answer) {
        if (columns >= 65536)
          throw std::runtime_error("Too many requested answers");
        names[q.answer].answer = columns++;
      }
    }
    ballots.setup(stride);
    for (auto &x : openings) {
      origins::Words labels{};
      std::transform(x.visible.begin(), x.visible.end(), labels.begin(),
                     visible);
      ballots.ask(x.request, labels);
    }
    if (Counter(stride) * columns > 24'000'000)
      throw std::runtime_error("Too many pair slots");
    first.resize(stride * columns);
    frequency.resize(columns);
    pairs.emplace_back();
    for (auto q : keys)
      if (!q.b) {
        first[first_at(q)] = pairs.size();
        pairs.emplace_back();
      }
    if (first.size() + Counter(stride) * pairs.size() > 24'000'000)
      throw std::runtime_error("Too many triple slots");
    middle.resize(stride * pairs.size());
    triples.emplace_back();
    for (auto q : keys)
      if (q.b) {
        if (!first[first_at(q)])
          throw std::runtime_error("Missing pair");
        middle[second_at(q)] = triples.size();
        triples.emplace_back();
      }
  }

  void offer(Id y) {
    auto label = names[y];
    if (label.answer) {
      ++frequency[label.answer];
      auto *row = first.data() + label.answer * stride;
      for (Id left = 0; left < 5; ++left) {
        Id ab = row[prior[left]];
        if (!ab)
          continue;
        ++pairs[ab][left];
        const Id *col = middle.data() + ab * stride;
        // For d=1,2,3,4,5 the last usable triple index is one before
        // the corresponding stop below. Inspect later positions from
        // nearest to farthest relative to the answer.
        constexpr std::array<Id, 5> stop{0, 1, 3, 6, 10};
        for (Id j = 0; j < left; ++j)
          if (Id k = col[prior[j]])
            ++triples[k][stop[left] - j - 1];
      }
    }
    if (!y) {
      prior.fill(0);
      return;
    }
    for (Id i = 4; i > 0; --i)
      prior[i] = prior[i - 1];
    prior[0] = label.visible;
  }

  void scan(const char *path, Id words) {
    std::ifstream file(path, std::ios::binary);
    constexpr Id block = 1 << 20;
    std::vector<Id> buffer(block + 5);
    Counter n = 0;
    Id last = 0, remaining = 0;
    while (file) {
      file.read(reinterpret_cast<char *>(buffer.data() + remaining),
                block * sizeof(Id));
      if (file.gcount() % sizeof(Id))
        throw std::runtime_error("Truncated word");
      Id total = remaining + file.gcount() / sizeof(Id);
      if (!file && !file.eof())
        throw std::runtime_error("Read failure");
      Id length = file.eof() ? total : total - 5;
      if (file.eof())
        std::fill_n(buffer.data() + length, 5, 0);
      for (Id j = 0; j < length; ++j) {
        last = buffer[j];
        if (last >= words || (n < 2 && last))
          throw std::runtime_error("Bad spelling");
        if (n >= 2) {
          ballots.observe(prior, n - 1, buffer.data() + j);
          offer(last);
        }
        ++n;
      }
      remaining = total - length;
      std::copy_n(buffer.data() + length, remaining, buffer.data());
    }
    if (!file.eof() || n <= 2 || last)
      throw std::runtime_error("Incomplete text");
  }

  void emit(const std::vector<Question> &keys) const {
    for (auto q : keys) {
      std::cout << frequency[names[q.answer].answer];
      if (q.b) {
        for (auto n : triples[middle[second_at(q)]])
          std::cout << ' ' << n;
      } else {
        for (auto n : pairs[first[first_at(q)]])
          std::cout << ' ' << n;
      }
      std::cout << '\n';
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 6)
    throw std::runtime_error(
        "Expected keys, text, vocabulary size, openings and sites");
  auto keys = questions(argv[1]);
  Id words = std::stoul(argv[3]);
  Data data;
  data.allocate(keys, words, origins::read(argv[4]));
  data.scan(argv[2], words);
  data.emit(keys);
  data.ballots.write(argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
