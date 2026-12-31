// Complete every nonempty prefix, retaining both support conditions.
#include "align.hpp"
#include <atomic>
#include <chrono>
#include <iostream>
#include <memory>
#include <mutex>
#include <thread>

namespace literal {
void publish(const Ledger &ledger, const Path &path, Id workers) {
  ledger.choices.flush();
  std::ofstream file(path, std::ios::binary);
  file.exceptions(std::ios::badbit | std::ios::failbit);
  std::vector<std::unique_ptr<Map<Id>>> archives;
  for (Id j = 0; j < workers; ++j)
    archives.push_back(
        std::make_unique<Map<Id>>(path.parent_path() / std::to_string(j)));
  Wide voted = 0, compact = 0, total = 0;
  for (Id i = 0; i < ledger.choices.n; ++i) {
    const auto &r = ledger.choices.base[i];
    if (!r.width)
      continue;
    ++voted;
    if (!r.whole || !r.column || !r.sites || !r.pages || !r.first_votes ||
        !r.votes || r.pages > r.sites || r.first_votes > r.sites ||
        r.votes > r.first_votes)
      throw std::runtime_error("Inconsistent count");
    if (!r.compact())
      continue;
    ++compact;
    total += r.sites;
    Wide at = ledger.addresses.base[i];
    auto data = archives.at(at >> 56)->data();
    at &= (Wide(1) << 56) - 1;
    if (at + r.sites > data.size())
      throw std::runtime_error("Missing witnesses");
    file.write(reinterpret_cast<const char *>(data.data() + at),
               r.sites * sizeof(Id));
  }
  file.close();
  std::cerr << path.filename() << " answers " << voted << " compact " << compact
            << " positions " << total << '\n';
}
struct Job {
  Batch q;
  View posts;
};

void run(const Path &train, const Path &page_file, const Path &sample,
         const Path &work, Id workers, Id limit) {
  if (!workers || workers > 4)
    throw std::runtime_error("Use one to four workers");
  auto start = std::chrono::steady_clock::now();
  auto elapsed = [&]() {
    return std::chrono::duration_cast<std::chrono::seconds>(
               std::chrono::steady_clock::now() - start)
        .count();
  };
  Training t(train, page_file);
  Queries x(sample, limit);
  Batch all = x.openings;
  Ledger one(work, "one", all.size()), three(work, "three", all.size());
  std::vector<Job> jobs;
  for (Id i = 0, j; i < all.size(); i = j) {
    Id token = x.text[all[i].pos];
    j = i + 1;
    while (j < all.size() && x.text[all[j].pos] == token)
      ++j;
    auto sites = t.occurrences(token);
    if (!sites.empty())
      jobs.push_back({all.subspan(i, j - i), sites});
  }
  std::sort(jobs.begin(), jobs.end(),
            [](auto &a, auto &b) { return a.posts.size() > b.posts.size(); });
  std::cerr << elapsed() << "s, " << all.size() << " openings in "
            << jobs.size() << " known last Masses\n";
  std::atomic<size_t> next = 0;
  std::mutex mutex;
  Wide completed = 0, looked = 0, ballots = 0, total = 0, last = 0;
  auto worker = [&](Id k) {
    Writer writer(t, x.text, one, three, work, k);
    for (;;) {
      size_t j = next++;
      if (j >= jobs.size())
        break;
      auto &job = jobs[j];
      writer.write(job.q, job.posts);
      std::lock_guard lock(mutex);
      completed += job.q.size();
      looked += job.posts.size();
      if (looked - last >= 100000000) {
        last = looked;
        std::cerr << elapsed() << "s, " << completed << " known requests, "
                  << looked << " original training positions processed\n";
      }
    }
    writer.log.out.close();
    std::lock_guard lock(mutex);
    ballots += writer.ballots;
    total += writer.sites;
  };
  std::vector<std::jthread> threads;
  for (Id i = 0; i < workers; ++i)
    threads.emplace_back(worker, i);
  for (auto &thread : threads)
    thread.join();
  std::cerr << elapsed() << "s, " << completed << " known openings, " << ballots
            << " counts with " << total << " votes\n";
  publish(one, work / "one.witnesses", workers);
  publish(three, work / "three.witnesses", workers);
  std::cerr << elapsed() << "s, finished\n";
}
} // namespace literal

int main(int argc, char **argv) {
  if (argc != 7)
    throw std::runtime_error(
        "Expected index, pages, prompts, output, workers and cut limit");
  literal::run(argv[1], argv[2], argv[3], argv[4], std::stoul(argv[5]),
               std::stoul(argv[6]));
}
