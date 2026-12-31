#pragma once
// Let observations supply votes regardless of which rows supplied earlier
// origins.
#include "../write.hpp"
#include <fstream>
#include <set>
#include <string>

using Group = std::vector<int>;
constexpr std::array<const char *, 4> schemes{"first", "second", "third",
                                              "alternate"};
struct Groups {
  Group books;
  Group removal;
  std::array<Group, 4> halves;
  Groups(const std::string &file, int rows) {
    std::ifstream in(file);
    for (int i = 0; i < rows; ++i) {
      int b, id;
      if (!(in >> b >> id) || b < 0 || id < 0 || id >= rows)
        throw std::runtime_error("Invalid group record");
      books.push_back(b);
      removal.push_back(id);
      for (auto &groups : halves) {
        int v;
        if (!(in >> v) || v < 0 || v > 2)
          throw std::runtime_error("Unexpected half");
        groups.push_back(v);
      }
    }
    std::string excess;
    if (in >> excess || !in.eof() ||
        int(std::set<int>(removal.begin(), removal.end()).size()) != rows)
      throw std::runtime_error("Invalid removal order");
    for (auto &part : halves)
      for (int i : {0, 1})
        if (std::ranges::count(part, i) != rows / 2)
          throw std::runtime_error("Mismatched sample sizes");
  }

  // 0 = supplies evidence to both discoveries. A row can belong to one book,
  // participate in rediscovery elsewhere and always supply final votes.
  Group mask(int held, bool matched_size) const {
    auto n = std::ranges::count(books, held);
    if (n < 1 || n > int(books.size()) - n)
      throw std::runtime_error("Cannot match removal size");
    Group result(books.size(), 0);
    for (int i : removal) {
      if ((books[i] == held) != matched_size) {
        result[i] = 1;
        if (--n == 0)
          break;
      }
    }
    if (n)
      throw std::runtime_error("Incomplete removal");
    return result;
  }
};

struct Revised {
  Partition once, twice;
  explicit Revised(int n) : once(n), twice(n) {}
  void verify() const {
    for (size_t i = 0; i < once.size(); ++i)
      if (once[i].empty() || twice[i].empty())
        throw std::runtime_error("Missing observation");
  }
};

struct Layouts {
  const Corpus &rows;
  const Groups &groups;
  Partition raw;

  Layouts(const Corpus &train, const Groups &g)
      : rows(train), groups(g), raw(divide_all(rows, {})) {}

  std::pair<Exchanges, Exchanges> discover(const Group &membership,
                                           int required) const {
    // No excluded row has any interval in either count. Keep the original
    // indices because the vote order in the final table never changes.
    Partition sample(rows.size());
    for (size_t i = 0; i < rows.size(); ++i)
      if (membership[i] == required)
        sample[i] = raw[i];
    auto one = learn(rows, sample, {});
    for (size_t i = 0; i < rows.size(); ++i)
      if (membership[i] == required)
        sample[i] = align(rows[i], one);
    auto two = learn(rows, sample, one);
    return {std::move(one), std::move(two)};
  }

  Revised all() const {
    auto one = learn(rows, raw, {});
    Revised output(int(rows.size()));
    output.once = divide_all(rows, one);
    output.twice = divide_all(rows, learn(rows, output.once, one));
    return output;
  }

  std::pair<Revised, Revised> split(const Group &halves) const {
    int n = int(rows.size());
    Revised same(n), other(n);
    for (int side = 0; side < 2; ++side) {
      auto [one, two] = discover(halves, side);
      for (int i = 0; i < n; ++i) {
        // The surplus row votes with its book's side. It contributes no
        // evidence to either rediscovery in this comparison.
        auto &table = (std::min(1, halves[i]) == side ? same : other);
        table.once[i] = align(rows[i], one);
        table.twice[i] = align(rows[i], two);
      }
    }
    same.verify();
    other.verify();
    return {std::move(same), std::move(other)};
  }

  Revised holdout(bool matched_size) const {
    Revised tables(int(rows.size()));
    for (int k = 0; k <= std::ranges::max(groups.books); ++k) {
      auto [one, two] = discover(groups.mask(k, matched_size), 0);
      for (int i = 0; i < int(rows.size()); ++i) {
        if (groups.books[i] != k)
          continue;
        tables.once[i] = align(rows[i], one);
        tables.twice[i] = align(rows[i], two);
      }
    }
    tables.verify();
    return tables;
  }
};
