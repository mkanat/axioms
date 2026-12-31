// Read only submitted primary changes and the training words at recorded sites.
// Reuse the independent audit's activated replies and intervals before sparse
// I/O.
#include <algorithm>
#include <array>
#include <bit>
#include <cerrno>
#include <cstdint>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <unistd.h>
#include <unordered_map>
#include <vector>

namespace {
using Path = std::filesystem::path;
using Id = uint32_t;
using Large = uint64_t;
constexpr Id silence = UINT32_MAX;
constexpr std::array methods{"anchor",   "end_pair", "cells",   "counts",
                             "together", "nearest",  "present", "continuous",
                             "priority", "reversed"};
constexpr Id main_rule = 8;
using Reply = std::array<Id, 6>;
struct Change {
  Id n;
  Reply y;
};
struct Ballot {
  Id address;
  uint16_t votes, total;
  uint8_t rank, tie;
  uint16_t choices;
};
struct Row {
  Id n, d;
  std::array<Ballot, methods.size()> votes;
};
struct Bundle {
  Row original;
  std::array<Id, methods.size()> words;
};
struct Need {
  Id site, number, method;
  bool operator<(const Need &b) const { return site < b.site; }
};
struct Excerpt {
  Id at;
  std::array<Id, 21> words;
};
static_assert(sizeof(Change) == 28 && sizeof(Row) == 128 &&
              sizeof(Bundle) == 168 && sizeof(Excerpt) == 88);
static_assert(std::endian::native == std::endian::little && sizeof(off_t) >= 8);

void check(bool ok) {
  if (!ok)
    throw std::runtime_error("Incomplete or inconsistent control input");
}

template <class T> std::vector<T> read(const Path &file) {
  Large n = std::filesystem::file_size(file);
  check(!(n % sizeof(T)));
  std::vector<T> result(n / sizeof(T));
  std::ifstream in(file, std::ios::binary);
  check(bool(in.read(reinterpret_cast<char *>(result.data()), n)));
  return result;
}

using Cache = std::unordered_map<Id, Id>;
Cache known(const Path &work) {
  auto sites = read<Id>(work / "sites");
  auto chosen = read<Reply>(work / "selected");
  check(sites.size() == chosen.size());
  Cache result;
  result.reserve(sites.size());
  for (size_t i = 0; i < sites.size(); ++i) {
    auto [p, first] = result.emplace(sites[i], chosen[i][0]);
    check(first || p->second == chosen[i][0]);
  }
  return result;
}

class Blocks {
  static constexpr Large words = 1024;
  std::array<Id, words> page;
  int fd;
  Large length;
  Large active = UINT64_MAX;

public:
  Large count = 0;
  explicit Blocks(const Path &file)
      : fd(::open(file.c_str(), O_RDONLY)),
        length(std::filesystem::file_size(file)) {
    check(fd >= 0 && !(length % sizeof(Id)));
    check(::posix_fadvise(fd, 0, 0, POSIX_FADV_RANDOM) == 0);
  }
  ~Blocks() { ::close(fd); }
  Id get(Id site) {
    check(site < length / sizeof(Id));
    Large first = (site / words) * words;
    if (first != active) {
      check(!count || active < first);
      Large offset = first * sizeof(Id),
            need = std::min(Large(sizeof(page)), length - offset);
      size_t done = 0;
      while (done < need) {
        ssize_t n = ::pread(fd, reinterpret_cast<char *>(page.data()) + done,
                            need - done, offset + done);
        if (n < 0 && errno == EINTR)
          continue;
        check(n > 0);
        done += n;
      }
      active = first;
      ++count;
    }
    return page[site - first];
  }
};

class Choices {
  std::vector<Change> filed;
  std::vector<Bundle> answers;
  std::vector<Need> needs;
  Large cached = 0, unresolved = 0;

public:
  Choices(const Path &rows, const Path &primary, const Path &work)
      : filed(read<Change>(primary)), answers(filed.size()) {
    auto prior = known(work);
    std::ifstream in(rows, std::ios::binary);
    check(bool(in));
    Row r;
    Id i = 0;
    while (i < filed.size() &&
           in.read(reinterpret_cast<char *>(&r), sizeof(r))) {
      const auto &change = filed[i];
      if (r.n < change.n)
        continue;
      check(r.n == change.n && (!i || filed[i - 1].n < change.n));
      auto &out = answers[i];
      out.original = r;
      out.words.fill(silence);
      for (Id k = 0; k < methods.size(); ++k) {
        Id site = r.votes[k].address;
        if (!site)
          continue;
        auto p = prior.find(site);
        if (p != prior.end()) {
          ++cached;
          out.words[k] = p->second;
        } else {
          needs.push_back({site, i, k});
        }
      }
      check(out.words[main_rule] == change.y[0] && change.y[0] != silence);
      ++i;
    }
    check(i == filed.size());
    std::sort(needs.begin(), needs.end());
    unresolved = needs.size();
  }
  void resolve(const Path &text, const Path &work) {
    Blocks query(text);
    std::ifstream intervals(work / "contexts", std::ios::binary);
    check(bool(intervals));
    Excerpt current{};
    bool ready = bool(
        intervals.read(reinterpret_cast<char *>(&current), sizeof(current)));
    Id last = 0, answer = 0;
    Large from_intervals = 0, from_text = 0;
    for (auto [p, i, k] : needs) {
      if (last != p) {
        while (ready && Large(current.at) + 13 < p) {
          auto prior = current.at;
          ready = bool(intervals.read(reinterpret_cast<char *>(&current),
                                      sizeof(current)));
          check(!ready || current.at > prior);
        }
        if (ready && current.at <= Large(p) + 7) {
          answer = current.words.at(Large(p) + 7 - current.at);
          ++from_intervals;
        } else {
          answer = query.get(p);
          ++from_text;
        }
        last = p;
      }
      check(answer != silence);
      answers[i].words[k] = answer;
    }
    std::cout << filed.size() << " changes, " << cached
              << " addresses from activated choices, " << unresolved
              << " other requests\n"
              << from_intervals << " distinct from intervals, " << from_text
              << " distinct from text, " << query.count << " training blocks\n";
  }
  void write(const Path &out) {
    std::ofstream evidence(out / "confirmed", std::ios::binary);
    evidence.write(reinterpret_cast<const char *>(answers.data()),
                   answers.size() * sizeof(Bundle));
    evidence.close();
    check(bool(evidence));
    for (Id k = 0; k < methods.size(); ++k) {
      std::ofstream ledger(out / (std::string("with_") + methods[k]),
                           std::ios::binary);
      for (size_t i = 0; i < answers.size(); ++i)
        if (answers[i].words[k] == filed[i].y[0])
          ledger.write(reinterpret_cast<const char *>(&filed[i]),
                       sizeof(Change));
      ledger.close();
      check(bool(ledger));
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  check(argc == 6);
  Choices accepted(argv[2], argv[3], argv[4]);
  accepted.resolve(argv[1], argv[4]);
  accepted.write(argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
