// Group every current position by the last visible Mass, then by the
// preceding Masses alone, or jointly with the old positions still available.
// The second comparison uses the same old-to-prefix alignment at training time.
#include "position.hpp"
#include <chrono>
#include <iostream>
#include <numeric>

using namespace revision;

namespace {
using Clock = std::chrono::steady_clock;
auto start = Clock::now();

void progress(const std::string &message, Id n) {
  std::cerr << std::chrono::duration_cast<std::chrono::seconds>(Clock::now() -
                                                                start)
                   .count()
            << "s " << message << " " << n << '\n';
}

template <class T> class Output {
  std::span<T> cells;

public:
  explicit Output(const Path &path, size_t n) {
    int fd = open(path.c_str(), O_RDWR | O_CREAT | O_TRUNC, 0644);
    require(fd >= 0, "Cannot open output");
    require(ftruncate(fd, n * sizeof(T)) == 0, "Cannot allocate output");
    void *p =
        mmap(nullptr, n * sizeof(T), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    require(p != MAP_FAILED, "Cannot map output");
    cells = std::span(static_cast<T *>(p), n);
  }
  Output(const Output &) = delete;
  Output &operator=(const Output &) = delete;
  ~Output() { munmap(cells.data(), cells.size_bytes()); }
  std::span<T> data() { return cells; }
};

void pointers(const Path &folder, const Leads &leads) {
  Output<Id> next(folder / "next", leads.current.words.size());
  Output<Byte> states(folder / "states", leads.current.words.size());
  std::array<Id, horizon + 3> amount{};
  for (Id i = 0; i < leads.current.rows(); ++i) {
    auto old = leads.old.row(i);
    auto newer = leads.current.row(i);
    Trace trace(old);
    Id p = leads.current.starts[i], first = leads.old.starts[i];
    for (Id word : newer) {
      trace.add(word);
      next.data()[p] = first + trace.anchor().a;
      states.data()[p] = trace.state();
      ++amount.at(trace.state());
      ++p;
    }
    if ((i + 1) % 500000 == 0)
      progress("observed pages", i + 1);
  }
  for (Id k = 0; k < amount.size(); ++k)
    std::cout << "state " << k << " cuts " << amount[k] << '\n';
  progress("observed cuts", leads.current.tokens());
}

struct Past {
  Span text;
  // Backward comparison ends at the first boundary.
  bool operator()(Id a, Id b) const {
    auto i = a, j = b;
    do {
      --i;
      --j;
      if (text[i] != text[j])
        return text[i] < text[j];
    } while (text[i]);
    return a < b;
  }
};

struct Paired {
  Span current, old, next;
  std::span<const Byte> states;
  // The last Mass is already equal. Compare the observed state, then
  // alternate old-right and current-left positions until both give six.
  bool operator()(Id a, Id b) const {
    if (states[a] != states[b])
      return states[a] < states[b];
    Id i = a, j = b, x = next[a], y = next[b];
    for (Id k = 0; k < horizon; ++k) {
      if (k > 0) {
        if (current[i]) {
          --i;
          --j;
        }
        if (current[i] != current[j])
          return current[i] < current[j];
      }
      if (old[x] != old[y])
        return old[x] < old[y];
      if (old[x]) {
        ++x;
        ++y;
      }
    }
    return a < b;
  }
};

template <class Less>
void arrange(const Path &folder, const std::string &name, const Text &text,
             const Less &less) {
  Span words = text.words.view();
  Id vocab = *std::ranges::max_element(words) + 1;
  require(vocab < marker && vocab > 1, "Unexpected vocabulary");
  std::vector<Id> counts(vocab + 1);
  for (Id w : words)
    if (w)
      ++counts[w + 1];
  std::partial_sum(counts.begin(), counts.end(), counts.begin());
  require(counts.back() == text.tokens(), "Incorrect number of postings");
  {
    Binary file(folder / (name + ".counts"));
    for (Id n : counts)
      file.add(n);
    file.close();
  }
  Output<Id> table(folder / (name + ".positions"), text.tokens());
  auto positions = table.data();
  auto next = counts;
  for (Id i = 0; i < words.size(); ++i)
    if (Id w = words[i])
      positions[next[w]++] = i;
  progress(name + " bucketed", text.tokens());
  Id previous = 0;
  for (Id w = 1; w < vocab; ++w) {
    require(next[w] == counts[w + 1], "Incomplete group");
    auto group = positions.subspan(counts[w], counts[w + 1] - counts[w]);
    if (group.size() > 1)
      std::sort(group.begin(), group.end(), less);
    if (counts[w + 1] - previous >= 20000000) {
      progress(name + " sorted", counts[w + 1]);
      previous = counts[w + 1];
    }
  }
  progress(name + " finished", text.tokens());
}
} // namespace

int main(int argc, char **argv) try {
  require(argc >= 2 && argc <= 3, "Expected training folder [phase]");
  Path folder(argv[1]);
  std::string phase = argc == 3 ? argv[2] : "all";
  Leads train(folder);
  if (phase == "all" || phase == "next")
    pointers(folder, train);
  if (phase == "all" || phase == "pair") {
    File<Id> next(folder / "next");
    File<Byte> states(folder / "states");
    require(next.size() == train.current.words.size() &&
                next.size() == states.size(),
            "Invalid pointer table");
    arrange(folder, "pair", train.current,
            Paired{train.current.words.view(), train.old.words.view(),
                   next.view(), states.view()});
  }
  if (phase == "all" || phase == "current")
    arrange(folder, "current", train.current, Past{train.current.words.view()});
  if (phase == "all" || phase == "old")
    arrange(folder, "old", train.old, Past{train.old.words.view()});
  require(phase == "all" || phase == "next" || phase == "current" ||
              phase == "pair" || phase == "old",
          "Unknown phase");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
