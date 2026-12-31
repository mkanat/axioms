// For every request find the two longest jointly supported anchors.
#include "positions.hpp"
using namespace opening;

std::vector<Query> visible(const Study &s) {
  Directory directory(s.frames.view());
  auto &t = s.target;
  std::vector<Query> result;
  for (Id r = 0; r < t.rows(); ++r) {
    Id begin = t.starts[r];
    if (t.starts[r + 1] - begin <= 6)
      continue;
    // Even the shortest request with a frame has six visible positions.
    // All widths may inspect the first five. The frame checks positions
    // B and C only inside the prefix, as far as q-1 inclusive.
    auto first = t.words.view().subspan(begin, width_limit);
    Widths valid(s.train, first, s.alphabet.view());
    if (!valid.n)
      continue;
    for (Id q = 6; begin + q < t.starts[r + 1]; ++q) {
      Span prefix = t.words.view().subspan(begin, q);
      directory.matches(prefix, q, valid, [&](Id frame, Width x) {
        if (x.tier <= s.tier && s.frames[frame].tier <= s.tier)
          result.push_back({begin + q - 3 - r, r, q, frame, 0, x.w});
      });
    }
  }
  return result;
}

void run(const Study &s, const Path &output) {
  std::vector<Query> jobs = visible(s);
  std::cout << "requests " << s.target.tokens() << "\noptions " << jobs.size()
            << "\n";
  std::sort(jobs.begin(), jobs.end(),
            [&](auto &a, auto &b) { return earlier(s, a, b); });
  std::vector<Site> positives;
  Id last = missing, used = 0;
  Count effort = 0, work = 0;
  for (auto &x : jobs) {
    if (x.frame != last) {
      last = x.frame;
      ++used;
      positives.clear();
      auto lines = s.pool(last);
      for (auto y : lines)
        if (y.tier <= s.tier && y.step < horizon)
          positives.push_back(y);
    }
    effort += positives.size();
    work += s.frames[x.frame].n;
    anchors(s.train, s.middle(x), x, positives);
  }
  std::cout << "active_frames " << used << "\ncomparisons " << effort
            << "\nall_pairs " << work << "\n";
  std::sort(jobs.begin(), jobs.end(), [](auto &a, auto &b) {
    if (a.number != b.number)
      return a.number < b.number;
    return a.strength() > b.strength();
  });
  Binary chosen(output);
  Count issued = 0;
  last = missing;
  for (auto &x : jobs)
    if (x.number != last) {
      last = x.number;
      ++issued;
      chosen.add(x);
    }
  chosen.close();
  std::cout << "eligible " << issued << "\n";
}

int main(int argc, char **argv) try {
  require(argc == 6, "Expected root destination split tier output");
  std::cout << std::unitbuf;
  Study s({argv[1], argv[3]}, argv[2], std::stoul(argv[4]));
  run(s, argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
