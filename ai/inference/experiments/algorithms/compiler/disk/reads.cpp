// Test two complete rank encodings at sampled logical offsets only.
// The scratch file is private, bounded and neither a graph nor a snapshot.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <sys/mman.h>
#include <unistd.h>
#include <unordered_map>
#include <vector>

using namespace std;
using Clock = chrono::steady_clock;
using U = uint64_t;
constexpr U n = 1 << 20, page = 4096, pages = 65536, bytes = pages * page;
constexpr U trials = 32, batch = 128, reps = 64;

void require(bool test) {
  if (!test)
    throw runtime_error("disk benchmark check failed");
}

U reads() {
  ifstream f("/proc/self/io");
  string key;
  U value;
  while (f >> key >> value)
    if (key == "read_bytes:")
      return value;
  throw runtime_error("missing IO counter");
}

U pair_id(U a, U b) {
  if (a > b)
    swap(a, b);
  return b * (b - 1) / 2 + a;
}

// One permutation defines a common strict ordering in both tables.
// For fixed a, pair_id(a,b) increases strictly with b (omitting b=a).
U perm(U a) { return (a * 751193 + 7789) % n; }

struct Lookup {
  U offset, rank;
};
struct Query {
  Lookup first, second;
};
struct Test {
  bool shared, triangular;
  vector<Query> queries;
};
struct Sample {
  // Same logical page maps to the same scratch page for all questions.
  unordered_map<U, U> slots;
  vector<U> order;
  struct Cell {
    U offset, rank, width;
  };
  vector<Cell> entries;
  explicit Sample(mt19937_64 &rng) : order(pages) {
    iota(order.begin(), order.end(), 0);
    shuffle(order.begin(), order.end(), rng);
  }
  Lookup assign(U a, U b, bool triangular) {
    U stride = triangular ? 5 : 3;
    U key = triangular ? pair_id(a, b) : a * (n - 1) + b - (b > a);
    U rank =
        triangular ? pair_id(perm(a), perm(b)) : perm(b) - (perm(b) > perm(a));
    U per = page / stride;
    U number = (key / per) * 2 + triangular;
    auto it = slots.try_emplace(number, slots.size()).first;
    U slot = order.at(it->second);
    Lookup l{page * slot + (key % per) * stride, rank};
    entries.push_back({l.offset, rank, stride});
    return l;
  }
  void populate(int fd, mt19937_64 &rng) {
    sort(entries.begin(), entries.end(),
         [](Cell x, Cell y) { return x.offset < y.offset; });
    U next = 0;
    array<U, page / 8> buf{};
    for (U i = 0; i < pages; i++) {
      for (auto &v : buf)
        v = rng();
      while (next < entries.size()) {
        auto [offset, rank, width] = entries[next];
        if (offset / page != i)
          break;
        for (U j = 0; j < width; j++)
          reinterpret_cast<unsigned char *>(buf.data())[offset % page + j] =
              rank >> (8 * j);
        next++;
      }
      require(write(fd, buf.data(), page) == page);
    }
    require(next == entries.size() && fdatasync(fd) == 0);
  }
};

template <int width, bool mapped>
U fetch(int fd, const unsigned char *base, U offset) {
  unsigned char tmp[width];
  if constexpr (!mapped)
    require(pread(fd, tmp, width, offset) == width);
  const unsigned char *p = mapped ? base + offset : tmp;
  U rank = 0;
  for (int j = 0; j < width; j++)
    rank |= U(p[j]) << (8 * j);
  return rank;
}

template <int width, bool mapped>
U run(int fd, const unsigned char *base, const vector<Query> &qs, U repeats) {
  U checksum = 0;
  for (U rep = 0; rep < repeats; rep++) {
    // Keep the compiler from reusing decoded ranks between passes.
    atomic_signal_fence(memory_order_seq_cst);
    for (auto q : qs) {
      U x = fetch<width, mapped>(fd, base, q.first.offset);
      U y = fetch<width, mapped>(fd, base, q.second.offset);
      checksum += x + 3 * y + (x < y);
    }
  }
  return checksum;
}

void measure(int fd, const Test &test, bool mapped, U trial, U order) {
  auto &qs = test.queries;
  U expected = 0;
  vector<U> touched;
  for (auto q : qs) {
    auto x = q.first.rank, y = q.second.rank;
    expected += x + 3 * y + (x < y);
    touched.push_back(q.first.offset / page);
    touched.push_back(q.second.offset / page);
  }
  sort(touched.begin(), touched.end());
  touched.erase(unique(touched.begin(), touched.end()), touched.end());
  auto loop = test.triangular ? (mapped ? run<5, true> : run<5, false>)
                              : (mapped ? run<3, true> : run<3, false>);
  for (int phase = 0; phase < 2; phase++) {
    if (!phase)
      require(posix_fadvise(fd, 0, bytes, POSIX_FADV_DONTNEED) == 0);
    auto *base = static_cast<unsigned char *>(
        mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0));
    require(base != MAP_FAILED && madvise(base, bytes, MADV_RANDOM) == 0);
    vector<unsigned char> resident(pages);
    require(mincore(base, bytes, resident.data()) == 0);
    for (U p : touched)
      require((resident[p] & 1) == phase);
    for (int step = phase; step <= (phase ? 2 : 0); step++) {
      U repeats = step == 2 ? reps : 1;
      U before = reads();
      auto start = Clock::now();
      U checksum = loop(fd, base, qs, repeats);
      auto ns = chrono::duration_cast<chrono::nanoseconds>(Clock::now() - start)
                    .count();
      U fetched = reads() - before;
      require(checksum == expected * repeats);
      cout << trial << ',' << order << ','
           << (qs.size() == 1 ? "single"
               : test.shared  ? "subject"
                              : "random")
           << ',' << (test.triangular ? "global" : "local") << ','
           << (mapped ? "mmap" : "pread") << ','
           << array{"evicted", "cached", "repeated"}[step] << ','
           << touched.size() << ',' << fetched << ',' << repeats * qs.size()
           << ',' << ns << '\n';
    }
    require(munmap(base, bytes) == 0);
  }
}

int main() {
  require(sysconf(_SC_PAGESIZE) == page);
  // tmpfile() could put the benchmark in a tmpfs. Use a private file here.
  char path[] = "private-ranks-XXXXXX";
  int fd = mkstemp(path);
  require(fd >= 0 && unlink(path) == 0);
  require(posix_fadvise(fd, 0, 0, POSIX_FADV_RANDOM) == 0);
  mt19937_64 rng(182321);
  Sample sample(rng);
  vector<array<Test, 4>> blocks(trials);
  for (auto &block : blocks) {
    for (bool shared : {false, true}) {
      U a = rng() % n;
      for (U j = 0; j < batch; ++j) {
        if (!shared)
          a = rng() % n;
        U b, c;
        do {
          b = rng() % n;
          c = rng() % n;
        } while (a == b || b == c || a == c);
        for (bool triangular : {false, true}) {
          auto &test = block[shared * 2 + triangular];
          test.shared = shared;
          test.triangular = triangular;
          Query q{sample.assign(a, b, triangular),
                  sample.assign(a, c, triangular)};
          require((q.first.rank < q.second.rank) == (perm(b) < perm(c)));
          test.queries.push_back(q);
        }
      }
    }
  }
  sample.populate(fd, rng);
  cout << "trial,order,batch,rank,method,phase,pages,read_bytes,queries,"
          "elapsed_ns\n";
  for (U block = 0; block < trials; ++block) {
    array<U, 12> methods{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11};
    shuffle(methods.begin(), methods.end(), rng);
    for (U i = 0; i < methods.size(); ++i) {
      auto m = methods[i];
      Test test = blocks[block][(m % 8) / 2];
      if (m >= 8)
        test.queries.resize(1);
      measure(fd, test, m % 2, block, i);
    }
    cout.flush();
  }
  require(close(fd) == 0);
}
