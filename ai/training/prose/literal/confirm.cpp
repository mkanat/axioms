// Reconstruct every published claim by independent backward range searches.
// No writing procedure or vote counter from write.cpp is called.
#include "recount.hpp"
#include <atomic>
#include <chrono>
#include <cstring>
#include <iostream>
#include <mutex>
#include <thread>

namespace literal::check {
constexpr Id flag = 1u << 31;
using Clock = std::chrono::steady_clock;

void require(bool ok, const char *why) {
  if (!ok)
    throw std::runtime_error(why);
}

bool same(const Reply &a, const Reply &b) {
  return std::memcmp(&a, &b, sizeof(a)) == 0;
}

// A complete claim can be recovered from its last matching training position.
// Store the visible Mass just before it to test whether it could extend.
struct Ticket {
  std::array<Id, 3> key{};
  Id width, anchor, previous, number;
  auto operator<=>(const Ticket &) const = default;
};
using Batch = std::span<const Ticket>;

struct Source {
  const Training &t;
  Map<Reply> one, three;
  Map<Extra> extra;
  Source(const Training &train, const Path &dir, const std::string &split,
         const Path &out)
      : t(train), one(dir / (split + ".one")), three(dir / (split + ".three")),
        extra(out, true, one.n) {
    require(one.n == three.n && one.n < flag, "Inconsistent sizes");
  }

  std::vector<Ticket> prepare(const Path &dir, const std::string &split) const {
    Map<Id> prompts(dir / split / "text"), starts(dir / split / "starts");
    Map<Id> a(dir / "literal" / (split + ".one.witnesses")),
        b(dir / "literal" / (split + ".three.witnesses"));
    require(starts.n && starts.base[0] == 2 &&
                starts.data().back() == prompts.n &&
                one.n == prompts.n - starts.n - 1,
            "Bad request count");
    View text = prompts.data();
    std::vector<Ticket> out;
    out.reserve(one.n * 2);
    size_t u = 0, v = 0;
    for (Id r = 0; r + 1 < starts.n; ++r) {
      Id start = starts.base[r], z = starts.base[r + 1];
      require(start < z && z <= text.size() && !text[z - 1], "Bad row");
      for (Id p = start; p + 1 < z; ++p) {
        Id i = p - r - 2, visible = p + 1 - start;
        require(text[p] != 0, "Interior End");
        auto &high = one.base[i];
        auto &low = three.base[i];
        auto inspect = [&](const Reply &c, View origins, size_t &k,
                           bool lower) {
          Id w = c.width;
          require(w <= visible, "Origin beyond visible prefix");
          if (!w)
            require(same(c, Reply{}), "Bad silent answer");
          else {
            require(c.pages >= (lower ? 3u : 1u) && c.sites >= c.pages,
                    "Insufficient witnesses");
            auto matches = [&](Id site) {
              return site > w && site < t.text.size() &&
                     !std::memcmp(t.text.data() + site + 1 - w,
                                  text.data() + p + 1 - w, w * sizeof(Id));
            };
            require(matches(c.whole) && matches(c.column), "Wrong origin");
            if (c.compact()) {
              require(k + c.sites <= origins.size(), "Truncated witnesses");
              Id previous = 0;
              for (Id x : origins.subspan(k, c.sites)) {
                require(x > previous && matches(x),
                        "Disordered or wrong witness");
                previous = x;
              }
              k += c.sites;
            }
          }
          if (!high.width || (lower && w == high.width))
            return;
          out.push_back(
              {{text[p], w >= 2 ? text[p - 1] : 0, w >= 3 ? text[p - 2] : 0},
               w,
               c.whole,
               w < visible ? text[p - w] : 0,
               lower ? i | flag : i});
        };
        inspect(high, a.data(), u, false);
        inspect(low, b.data(), v, true);
        if (high.width == low.width)
          require(same(high, low), "Different replies at the same width");
        else
          require(low.width < high.width && high.pages < 3,
                  "Contradictory widths");
        if (!high.width)
          require(t.occurrences(text[p]).empty(), "Unnecessary silence");
      }
    }
    require(u == a.n && v == b.n, "Extra witnesses");
    std::cerr << "Checked " << u << " + " << v
              << " individual witness positions\n";
    return out;
  }
};

class Reader {
  const Source &src;
  const Training &t;
  Recount check;
  std::vector<Id> sorted;

  // Given all sites that add one position to Three, any further gain must
  // be supported within this set. Expand as far as the longer One permits.
  void middle(View longer, const Reply &one, const Reply &three, Extra &out) {
    require(!longer.empty(), "Missing extension to One");
    Id page = t.pages.at(longer.front()), other = UINT32_MAX;
    Id left = 0, right = 0;
    std::vector<Id> widths;
    widths.reserve(longer.size());
    auto extent = [&](Id p) {
      Id n = three.width + 1;
      while (n < one.width && t.text[p - n] == t.text[one.whole - n])
        ++n;
      return n;
    };
    for (Id p : longer) {
      Id j = t.pages.at(p), w = extent(p);
      widths.push_back(w);
      if (j == page)
        left = std::max(left, w);
      else {
        require(other == UINT32_MAX || j == other,
                "Third page allows extension");
        other = j;
        right = std::max(right, w);
      }
    }
    require(std::max(left, right) == one.width, "One not present in Three");
    Id two = std::min(left, right), sites = 0;
    if (widths.size() >= 3) {
      std::nth_element(widths.begin(), widths.begin() + 2, widths.end(),
                       std::greater<Id>{});
      sites = widths[2];
    }
    auto select = [&](Id width) {
      if (!width)
        return Pair(three);
      if (width == one.width)
        return Pair(one);
      std::vector<Id> subset;
      for (Id p : longer)
        if (extent(p) >= width)
          subset.push_back(p);
      return Pair(check.vote(subset, width).basic);
    };
    out.two = select(two);
    out.sites = two == sites ? out.two : select(sites);
  }

  void verify(Batch requests, View origins) {
    Id w = requests.front().width;
    Verified fresh{};
    if (w) {
      fresh = check.vote(origins, w);
      ++ballots;
      votes += origins.size();
    }
    for (const auto &q : requests) {
      Id i = q.number & ~flag;
      auto &out = src.extra.base[i];
      auto &one = src.one.base[i];
      auto &three = src.three.base[i];
      bool lower = q.number & flag;
      require(same(fresh.basic, lower ? three : one),
              "Different vote or support");
      View longer{};
      if (!w)
        longer = origins;
      else if (q.previous)
        longer = View(std::ranges::equal_range(
            origins, q.previous, {}, [&](Id p) { return t.text[p - w]; }));
      if (lower) {
        out.three = fresh.ties;
        middle(longer, one, three, out);
      } else {
        require(longer.empty(), "One can extend further");
        out.one = fresh.ties;
        if (one.width == three.width) {
          out.three = out.one;
          out.two = out.sites = Pair(one);
        }
      }
    }
  }

  void group(Batch claims) {
    auto key = claims.front().key;
    auto posts = t.occurrences(key[0]);
    for (Id d = 1; d <= 2 && key[d]; ++d)
      posts = View(std::ranges::equal_range(
          posts, key[d], {}, [&](Id p) { return t.text[p - d]; }));
    require(!posts.empty(), "Unwitnessed suffix");
    auto before = [&](Id width) {
      return [&, width](Id p, Id q) {
        for (Id d = 3; d < width; ++d) {
          Id a = t.text[p - d], b = t.text[q - d];
          if (a != b)
            return a < b;
          if (!a)
            break;
        }
        return false;
      };
    };
    // The index orders the two preceding Masses. For a longer match build
    // a temporary ordering of this triple by earlier spelling. Then retrieve
    // each claimed suffix and its one-word extension as two exact ranges.
    if (key[2] && posts.size() > 1) {
      sorted.assign(posts.begin(), posts.end());
      std::sort(sorted.begin(), sorted.end(), before(claims.back().width + 1));
      posts = sorted;
    }
    for (size_t i = 0, j; i < claims.size(); i = j) {
      auto &q = claims[i];
      for (j = i + 1; j < claims.size() && claims[j].width == q.width &&
                      claims[j].anchor == q.anchor;
           ++j) {
      }
      View origins =
          q.width > 3
              ? View(std::ranges::equal_range(posts, q.anchor, before(q.width)))
              : posts;
      verify(claims.subspan(i, j - i), origins);
    }
  }

public:
  Wide ballots = 0, votes = 0;
  explicit Reader(const Source &s) : src(s), t(s.t), check(t) {}
  void word(Batch claims) {
    for (size_t i = 0, j; i < claims.size(); i = j) {
      for (j = i + 1; j < claims.size() && claims[j].key == claims[i].key;
           ++j) {
      }
      group(claims.subspan(i, j - i));
    }
  }
};

// Independently test the block lookup shared by both readers against all
// paragraph boundaries and article IDs, including multiple rows per page.
void articles(const Path &base, const Training &t) {
  Map<Id> starts(base / "links" / "index" / "starts"),
      pages(base / "prose" / "train" / "pages");
  Id ordinal = 0;
  for (Id i = 0; i < pages.n; ++i) {
    ordinal += i && pages.base[i] != pages.base[i - 1];
    for (Id p = starts.base[i]; p < starts.base[i + 1]; ++p) {
      require(t.pages.at(p) == ordinal, "Wrong page lookup");
      require(!t.text[p] == (p + 1 == starts.base[i + 1]),
              "Unexpected boundary");
    }
  }
}

void run(const Path &base, const std::string &split, const Path &out,
         unsigned workers) {
  auto start = Clock::now();
  auto elapsed = [&]() {
    return std::chrono::duration_cast<std::chrono::seconds>(Clock::now() -
                                                            start)
        .count();
  };
  auto dir = base / "prose";
  Training t(base / "links" / "index", dir / "train" / "pages");
  articles(base, t);
  Source src(t, dir / "literal", split, out);
  auto claims = src.prepare(dir, split);
  std::cerr << elapsed() << "s, " << claims.size() << " claims in " << src.one.n
            << " paired decisions\n";
  std::sort(claims.begin(), claims.end());
  std::vector<Batch> jobs;
  for (size_t i = 0, j; i < claims.size(); i = j) {
    for (j = i + 1; j < claims.size() && claims[j].key[0] == claims[i].key[0];
         ++j) {
    }
    jobs.push_back(Batch(claims).subspan(i, j - i));
  }
  std::cerr << elapsed() << "s, ordered " << jobs.size() << " last Masses\n";
  std::atomic<size_t> next = 0;
  std::mutex mutex;
  Wide done = 0, votes = 0, ballots = 0, last = 0;
  std::exception_ptr failure;
  auto worker = [&]() {
    try {
      Reader reader(src);
      for (;;) {
        size_t i = next++;
        if (i >= jobs.size())
          break;
        reader.word(jobs[i]);
        std::lock_guard lock(mutex);
        done += jobs[i].size();
        votes += reader.votes;
        ballots += reader.ballots;
        reader.votes = reader.ballots = 0;
        if (votes - last >= 200000000) {
          last = votes;
          std::cerr << elapsed() << "s, " << done << " claims, " << ballots
                    << " ballots, " << votes << " individual votes\n";
        }
      }
    } catch (...) {
      std::lock_guard lock(mutex);
      failure = std::current_exception();
      next = jobs.size();
    }
  };
  std::vector<std::jthread> threads;
  for (unsigned i = 0; i < workers; ++i)
    threads.emplace_back(worker);
  for (auto &thread : threads)
    thread.join();
  if (failure)
    std::rethrow_exception(failure);
  src.extra.flush();
  require(done == claims.size(), "Incomplete verification");
  std::cerr << elapsed() << "s, verified " << 2 * src.one.n << " decisions via "
            << ballots << " ballots and " << votes << " votes\n";
}
} // namespace literal::check

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected base, split, output, and workers");
  unsigned n = std::stoul(argv[4]);
  if (n < 1 || n > 4)
    throw std::runtime_error("Use 1 to 4 workers");
  literal::check::run(argv[1], argv[2], argv[3], n);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
