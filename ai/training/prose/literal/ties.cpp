// Keep all winners at the selected width. Break only exact ties among them.
#include "ties.hpp"
#include <atomic>
#include <chrono>
#include <cstring>
#include <iostream>
#include <mutex>
#include <thread>

namespace literal::ties {
constexpr Id flag = 1u << 31;
struct Claim {
  Id word, width, origin, index;
  Wide offset;
  auto operator<=>(const Claim &) const = default;
};
using Claims = std::span<const Claim>;

struct Inputs {
  const Training &train;
  Map<Reply> one, three;
  Map<Id> a, b;
  std::vector<Both> output;
  Inputs(const Training &t, const Path &dir, const std::string &split)
      : train(t), one(dir / (split + ".one")), three(dir / (split + ".three")),
        a(dir / (split + ".one.witnesses")),
        b(dir / (split + ".three.witnesses")), output(one.n) {
    if (one.n != three.n || one.n >= flag)
      throw std::runtime_error("Inconsistent choices");
  }

  std::vector<Claim> claims() {
    std::vector<Claim> all;
    all.reserve(one.n * 2);
    Wide i = 0, j = 0;
    for (Id k = 0; k < one.n; ++k) {
      auto include = [&](const Reply &c, Wide &offset, Id mask) {
        if (c.width >= 2 && (c.flags & 5))
          all.push_back(
              {train.text[c.whole], c.width, c.whole, k | mask, offset});
        if (c.compact())
          offset += c.sites;
        return Alternative{c.whole, c.column, c.whole};
      };
      output[k] = {include(one.base[k], i, 0), include(three.base[k], j, flag)};
    }
    if (i != a.n || j != b.n)
      throw std::runtime_error("Incomplete witnesses");
    std::sort(all.begin(), all.end());
    return all;
  }

  const Reply &decision(const Claim &q) const {
    return (q.index & flag ? three : one).base[q.index & ~flag];
  }

  View sites(const Claim &q, std::vector<Id> &scratch) const {
    auto &c = decision(q);
    if (c.compact())
      return (q.index & flag ? b : a).data().subspan(q.offset, c.sites);
    View t = train.text;
    auto found = train.occurrences(q.word);
    for (Id d = 1; d < 3 && d < q.width; ++d)
      found = View(std::ranges::equal_range(found, t[q.origin - d], {},
                                            [&](Id p) { return t[p - d]; }));
    if (q.width > 3) {
      scratch.clear();
      for (Id p : found)
        if (p > q.width && !std::memcmp(t.data() + p + 1 - q.width,
                                        t.data() + q.origin + 1 - q.width,
                                        q.width * sizeof(Id)))
          scratch.push_back(p);
      found = scratch;
    }
    if (found.size() != c.sites)
      throw std::runtime_error("Missing tie sites");
    return found;
  }

  Wide run(Claims all) {
    Wide n = 0;
    for (size_t start = 0; start < all.size();) {
      struct Group {
        size_t begin, end;
        Id first, last;
      };
      std::vector<Group> groups;
      Fewer work(train);
      std::vector<Id> scratch;
      while (start < all.size() && !work.full()) {
        auto &q = all[start];
        size_t stop = start + 1;
        while (stop < all.size() && all[stop].origin == q.origin &&
               all[stop].width == q.width)
          ++stop;
        Id first = work.size();
        work.collect(decision(q), sites(q, scratch));
        groups.push_back({start, stop, first, Id(work.size())});
        start = stop;
      }
      work.count(all.front().word);
      n += work.size();
      for (auto [i, j, a, b] : groups) {
        auto &q = all[i];
        auto choice = work.best(decision(q), a, b);
        if (choice.column != decision(q).column)
          choice.column =
              finish(train.text, sites(q, scratch), decision(q), choice.column);
        for (const auto &x : all.subspan(i, j - i)) {
          auto &pair = output[x.index & ~flag];
          (x.index & flag ? pair.three : pair.one) = choice;
        }
      }
    }
    return n;
  }
};

void resolve(const Path &base, const std::string &split, const Path &output,
             Id workers) {
  auto now = std::chrono::steady_clock::now;
  auto began = now();
  auto elapsed = [&]() {
    return std::chrono::duration_cast<std::chrono::seconds>(now() - began)
        .count();
  };
  Training t(base / "links" / "index", base / "prose" / "train" / "pages");
  Inputs source(t, base / "prose" / "literal", split);
  auto all = source.claims();
  std::vector<Claims> jobs;
  for (size_t i = 0, j; i < all.size(); i = j) {
    for (j = i + 1; j < all.size() && all[j].word == all[i].word; ++j) {
    }
    jobs.emplace_back(Claims(all).subspan(i, j - i));
  }
  std::sort(jobs.begin(), jobs.end(),
            [](Claims a, Claims b) { return a.size() > b.size(); });
  std::cerr << elapsed() << "s, " << all.size() << " tied records on "
            << jobs.size() << " last spellings\n";
  std::atomic<size_t> next = 0;
  std::mutex lock;
  std::exception_ptr failure;
  Wide done = 0, options = 0, last = 0;
  auto worker = [&]() {
    try {
      for (;;) {
        auto j = next++;
        if (j >= jobs.size())
          break;
        Wide n = source.run(jobs[j]);
        std::lock_guard guard(lock);
        done += jobs[j].size();
        options += n;
        if (done - last >= 1000000) {
          last = done;
          std::cerr << elapsed() << "s, " << done << " tied records, "
                    << options << " choices counted\n";
        }
      }
    } catch (...) {
      std::lock_guard guard(lock);
      failure = std::current_exception();
      next = jobs.size();
    }
  };
  std::vector<std::jthread> threads;
  for (Id i = 0; i < workers; ++i)
    threads.emplace_back(worker);
  for (auto &thread : threads)
    thread.join();
  if (failure)
    std::rethrow_exception(failure);
  std::ofstream out(output, std::ios::binary);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  out.write(reinterpret_cast<const char *>(source.output.data()),
            source.output.size() * sizeof(Both));
  out.close();
  std::cerr << elapsed() << "s, finished " << done << " tied records, "
            << options << " choices counted\n";
}
} // namespace literal::ties

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected base, split, output, and workers");
  unsigned n = std::stoul(argv[4]);
  if (n < 1 || n > 4)
    throw std::runtime_error("Use 1 to 4 workers");
  literal::ties::resolve(argv[1], argv[2], argv[3], n);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
