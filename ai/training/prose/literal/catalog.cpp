// Prepare every sufficiently frequent ending from training alone.
#include "catalog.hpp"
#include <atomic>
#include <chrono>
#include <iostream>
#include <memory>
#include <mutex>
#include <numeric>
#include <thread>

namespace literal::live {
using Clock = std::chrono::steady_clock;
struct Part {
  Id word, worker = 0, start = 0, count = 0;
  std::vector<Entry> nodes;
  explicit Part(Id k) : word(k) {}
};

template <class Work> void parallel(Id workers, Work run) {
  std::vector<std::jthread> threads;
  std::mutex mutex;
  std::exception_ptr error;
  for (Id i = 0; i < workers; ++i)
    threads.emplace_back([&, i]() {
      try {
        run(i);
      } catch (...) {
        std::lock_guard guard(mutex);
        error = std::current_exception();
      }
    });
  for (auto &thread : threads)
    thread.join();
  if (error)
    std::rethrow_exception(error);
}

Entry pending(Id word, Id width, Id begin, Id size) {
  Entry e;
  e.word = word;
  e.begin = begin;
  e.choice = {width, size};
  return e;
}

template <class T> void append(std::ostream &out, std::span<const T> data) {
  if (data.size())
    out.write(reinterpret_cast<const char *>(data.data()), data.size_bytes());
}

class Build {
  const Training &t;
  Id minimum;
  check::Recount count;
  std::vector<Id> sites;
  std::vector<std::pair<Id, Id>> scratch;

  void order(std::span<Id> group, Id width) {
    scratch.clear();
    for (Id p : group)
      scratch.emplace_back(t.text[p - width], p);
    std::sort(scratch.begin(), scratch.end());
    for (size_t i = 0; i < group.size(); ++i)
      group[i] = scratch[i].second;
  }

  void expand(std::vector<Entry> &nodes, size_t i) {
    auto e = nodes[i];
    Id width = e.choice.width, n = e.choice.sites;
    View positions;
    if (width < 3)
      positions = t.positions.subspan(e.begin, n);
    else {
      auto group = std::span(sites).subspan(e.begin, n);
      order(group, width);
      positions = group;
    }
    auto votes = count.vote(positions, width);
    e.choice = votes.basic;
    e.order = votes.ties;
    e.shorter = {e.choice.whole, e.choice.column, e.choice.whole};
    for (Id p : positions)
      e.ends += !t.text[p + 1];

    e.first_child = nodes.size();
    auto prior = [&](Id p) { return t.text[p - width]; };
    // Any qualifying run spans at least minimum positions. Jump directly
    // to the last spelling in each such window, skipping shorter runs.
    auto a = positions.begin(), z = positions.end();
    while (z - a >= minimum) {
      auto pivot = a + (minimum - 1);
      Id token = prior(*pivot);
      if (prior(*a) != token) {
        a = std::ranges::lower_bound(a, pivot, token, {}, prior);
        continue;
      }
      auto b = std::ranges::upper_bound(pivot, z, token, {}, prior);
      if (token) {
        Id begin = e.begin + Id(a - positions.begin());
        if (width == 2) {
          begin = sites.size();
          sites.insert(sites.end(), a, b);
        }
        nodes.push_back(pending(token, width + 1, begin, Id(b - a)));
      }
      a = b;
    }
    e.children = nodes.size() - e.first_child;
    if (!e.children)
      e.first_child = 0;
    nodes[i] = e;
  }

public:
  explicit Build(const Training &train, Id threshold)
      : t(train), minimum(threshold), count(t) {}
  void run(Part &part, Id worker, std::ofstream &out) {
    sites.clear();
    Id last = part.word, first = t.counts[last];
    auto &nodes = part.nodes;
    nodes.push_back(pending(last, 1, first, t.counts[last + 1] - first));
    // Breadth-first expansion avoids a depth limit even for long repeats.
    for (size_t i = 0; i < nodes.size(); ++i)
      expand(nodes, i);
    part.worker = worker;
    part.start = Wide(out.tellp()) / sizeof(Id);
    part.count = sites.size();
    append(out, View(sites));
  }
};

Path temporary(const Path &dir, Id id) {
  return dir.parent_path() / ("worker-" + std::to_string(id));
}

void make(const Path &base, const Path &out, Id workers, Id minimum) {
  auto start = Clock::now();
  auto elapsed = [&]() {
    return std::chrono::duration_cast<std::chrono::seconds>(Clock::now() -
                                                            start)
        .count();
  };
  Training t(base / "links" / "index", base / "prose" / "train" / "pages");
  std::vector<Part> parts;
  for (Id token = 1; token + 1 < t.counts.size(); ++token)
    if (t.occurrences(token).size() >= minimum)
      parts.emplace_back(token);
  std::vector<Id> jobs(parts.size());
  std::iota(jobs.begin(), jobs.end(), 0);
  std::sort(jobs.begin(), jobs.end(), [&](Id a, Id b) {
    return t.occurrences(parts[a].word).size() >
           t.occurrences(parts[b].word).size();
  });
  std::cerr << elapsed() << "s, " << jobs.size() << " words at " << minimum
            << " sites or more\n";
  std::atomic<size_t> next = 0;
  std::mutex mutex;
  Wide done = 0, observations = 0, last = 0, sizes = 1;
  parallel(workers, [&](Id id) {
    std::ofstream file(temporary(out, id), std::ios::binary);
    file.exceptions(std::ios::badbit | std::ios::failbit);
    Build build(t, minimum);
    for (;;) {
      auto j = next++;
      if (j >= jobs.size())
        break;
      auto &part = parts[jobs[j]];
      build.run(part, id, file);
      std::lock_guard guard(mutex);
      done += part.nodes[0].choice.sites;
      for (auto &e : part.nodes)
        observations += e.choice.sites;
      sizes += part.nodes.size();
      if (done - last >= 100000000) {
        last = done;
        std::cerr << elapsed() << "s, " << done << " training positions, "
                  << sizes - 1 << " endings, " << observations << " votes\n";
      }
    }
    file.close();
  });
  if (sizes >= UINT32_MAX)
    throw std::runtime_error("Too many ending nodes");
  // Assemble in token order, regardless of how the workers were scheduled.
  std::vector<Entry> nodes;
  nodes.reserve(sizes);
  nodes.resize(parts.size() + 1);
  nodes[0].first_child = 1;
  nodes[0].children = parts.size();
  {
    std::vector<std::unique_ptr<Map<Id>>> banks;
    for (Id i = 0; i < workers; ++i)
      banks.push_back(std::make_unique<Map<Id>>(temporary(out, i)));
    std::ofstream ordered(out / "sites", std::ios::binary);
    ordered.exceptions(std::ios::badbit | std::ios::failbit);
    Id base = 0;
    for (Id j = 0; j < parts.size(); ++j) {
      auto &part = parts[j];
      Id offset = nodes.size() - 1;
      for (Id i = 0; i < part.nodes.size(); ++i) {
        auto e = part.nodes[i];
        if (e.children)
          e.first_child += offset;
        if (e.choice.width >= 3)
          e.begin += base;
        if (!i)
          nodes[j + 1] = e;
        else
          nodes.push_back(e);
      }
      auto data = banks.at(part.worker)->data().subspan(part.start, part.count);
      append(ordered, data);
      base += part.count;
    }
    ordered.close();
  }
  parts.clear();
  Map<Id> sites(out / "sites");
  Layout view{t, nodes, sites.data(), minimum};
  std::cerr << elapsed() << "s, " << nodes.size() - 1 << " endings, " << sites.n
            << " sorted sites, " << observations << " votes\n";
  jobs.clear();
  std::vector<bool> seen(nodes.size());
  for (Id i = 0; i < nodes.size(); ++i) {
    auto &p = nodes[i];
    Id previous = 0;
    for (Id k = 0; k < p.children; ++k) {
      Id j = p.first_child + k;
      auto &child = nodes.at(j);
      if (seen[j] || child.word <= previous ||
          child.choice.width != p.choice.width + 1 ||
          child.choice.sites < minimum || view.next(i, child.word) != j)
        throw std::runtime_error("Inconsistent children");
      previous = child.word;
      seen[j] = true;
    }
    if (p.choice.width >= 2 && (p.choice.flags & 5))
      jobs.push_back(i);
  }
  if (std::count(seen.begin(), seen.end(), true) !=
      std::ptrdiff_t(nodes.size() - 1))
    throw std::runtime_error("Unreachable common ending");
  next = 0;
  parallel(workers, [&](Id) {
    for (;;) {
      size_t j = next++;
      if (j >= jobs.size())
        break;
      auto &e = nodes[jobs[j]];
      e.shorter = view.ties_at(view.sites(jobs[j]), e.choice);
    }
  });
  std::ofstream file(out / "entries", std::ios::binary);
  file.exceptions(std::ios::badbit | std::ios::failbit);
  append(file, std::span<const Entry>(nodes));
  file.close();
  Info detail{version,
              minimum,
              Id(t.text.size()),
              Id(t.counts.size() - 1),
              Id(t.positions.size()),
              Id(t.pages.begin.size() - 1),
              Id(nodes.size()),
              Id(sites.n)};
  std::ofstream published(out / "info", std::ios::binary);
  published.exceptions(std::ios::badbit | std::ios::failbit);
  append(published, std::span<const Info>(&detail, 1));
  published.close();
  std::cerr << elapsed() << "s, resolved ties at " << jobs.size()
            << " common endings\n";
}
} // namespace literal::live

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected base, output, workers and minimum");
  unsigned workers = std::stoul(argv[3]), minimum = std::stoul(argv[4]);
  if (!workers || workers > 4 || minimum < 2)
    throw std::runtime_error(
        "Use 1 to 4 workers and a minimum of at least two");
  literal::live::make(argv[1], argv[2], workers, minimum);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
