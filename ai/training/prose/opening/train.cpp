// Learn frames on all training paragraphs, then collect all sites per frame.
#include "training.hpp"
#include <memory>
using namespace opening;

// Blocks are internal to a single invocation. The final order is independent
// of the hash and of how the intermediate observations were divided.
template <class T> struct Partitions {
  static constexpr Id parts = 128;
  Path work;
  std::vector<std::unique_ptr<Binary>> outputs;
  Path path(Id i) const { return work / ("part" + std::to_string(i)); }
  explicit Partitions(const Path &dir) : work(dir) {
    for (Id i = 0; i < parts; ++i)
      outputs.push_back(std::make_unique<Binary>(path(i)));
  }
  void add(size_t i, const T &x) { outputs[i % parts]->add(x); }
  void close() {
    for (auto &file : outputs)
      file->close();
  }
};
struct Example {
  Key k;
  Site s;
};
using Examples = Partitions<Example>;

void find(const Training &t, Examples &set) {
  Count total[2] = {};
  for (Id r = 0; r < t.rows.rows(); ++r) {
    Span a = t.rows.row(r);
    Widths valid(t, a, t.letters.view());
    for (Id i = 0; i < valid.n; ++i) {
      auto [w, tier] = valid.list[i];
      // For each cut keep the earliest full recurrence that begins in
      // the next six positions. Later recurrences supply only later cuts.
      Id unused = w + 5;
      for (Id j = unused; j + w <= a.size(); ++j) {
        if (a[j] != a[0] ||
            !std::equal(a.begin(), a.begin() + w, a.begin() + j))
          continue;
        for (Id q = std::max(unused, j - horizon + 1); q <= j; ++q) {
          auto k = key(a, q, w);
          set.add(KeyHash{}(k), {k, {r, q, w, Byte(j - q), tier}});
          ++total[tier];
        }
        unused = j + 1;
      }
    }
    if ((r + 1) % 5000000 == 0)
      std::cerr << "Positive search " << r + 1 << " " << total[0] << " "
                << total[1] << "\n";
  }
  set.close();
  std::cout << "paragraphs " << t.rows.rows() << "\ntokens " << t.rows.tokens()
            << "\nstrict_positive " << total[0] << "\nscaled_positive "
            << total[0] + total[1] << "\n";
}
std::vector<Frame> discover(const Training &t, const Examples &set) {
  std::vector<Frame> result;
  for (Id b = 0; b < set.parts; ++b) {
    File<Example> raw(set.path(b));
    std::vector<Example> v(raw.view().begin(), raw.view().end());
    std::sort(v.begin(), v.end(), [](const Example &a, const Example &d) {
      if (a.k != d.k)
        return a.k < d.k;
      return a.s.row < d.s.row;
    });
    for (size_t i = 0; i < v.size();) {
      size_t j = i;
      Support small, large;
      while (j < v.size() && v[j].k == v[i].k) {
        auto s = v[j++].s;
        if (s.tier == strict && !small.enough())
          small.add(t, s);
        if (!large.enough())
          large.add(t, s);
      }
      if (large.enough())
        result.push_back({v[i].k, small.enough() ? strict : scaled, 0, 0});
      i = j;
    }
  }
  std::sort(result.begin(), result.end(),
            [](const Frame &a, const Frame &b) { return a.k < b.k; });
  std::cout << "strict_frames "
            << std::count_if(result.begin(), result.end(),
                             [](Frame f) { return f.tier == strict; })
            << "\nscaled_frames " << result.size() << "\n";
  return result;
}
struct Match {
  Id index;
  Site s;
};
using Matches = Partitions<Match>;
void assign(const Training &t, Matches &out, std::vector<Frame> &frames) {
  Directory directory(frames);
  Count all = 0, base = 0, positive = 0;
  for (Id r = 0; r < t.rows.rows(); ++r) {
    Span a = t.rows.row(r);
    Widths valid(t, a, t.letters.view());
    if (!valid.n)
      continue;
    for (Id q = valid.list[0].w + 5; q <= a.size(); ++q) {
      directory.matches(a, q, valid, [&](Id index, Width x) {
        auto &[k, ft, first, n] = frames[index];
        (void)k;
        (void)first;
        Byte h = horizon;
        for (Id j = q; j < q + horizon && j + x.w <= a.size(); ++j)
          if (a[j] == a[0] &&
              std::equal(a.begin(), a.begin() + x.w, a.begin() + j)) {
            h = Byte(j - q);
            break;
          }
        out.add(index, {index, {r, q, x.w, h, x.tier}});
        ++n;
        ++all;
        if (ft == strict && x.tier == strict)
          ++base;
        if (h != horizon)
          ++positive;
      });
    }
    if ((r + 1) % 5000000 == 0)
      std::cerr << "Site search " << r + 1 << " " << all << "\n";
  }
  out.close();
  std::cout << "strict_sites " << base << "\nscaled_sites " << all
            << "\nscaled_returns " << positive << "\n";
}
void order(const Matches &source, std::vector<Frame> &frames, const Path &out) {
  Count offset = 0, largest = 0, buffer = 0;
  Binary sites(out / "sites");
  // Each partition is independent. Counted offsets retain source order for
  // every training frame, which also fixes how we resolve ties.
  for (Id b = 0; b < source.parts; ++b) {
    File<Match> raw(source.path(b));
    std::vector<Site> data(raw.size());
    buffer = std::max<Count>(data.size(), buffer);
    Count at = 0;
    for (Id k = b; k < frames.size(); k += source.parts) {
      Frame &f = frames[k];
      largest = std::max(largest, f.n);
      f.first = at;
      at += f.n;
    }
    require(at == data.size(), "Miscounted site partition");
    for (auto [i, s] : raw.view())
      data.at(frames.at(i).first++) = s;
    for (Id k = b; k < frames.size(); k += source.parts) {
      Frame &f = frames[k];
      f.first = offset + f.first - f.n;
    }
    for (auto &s : data)
      sites.add(s);
    offset += data.size();
  }
  sites.close();
  Binary complete(out / "frames");
  for (auto &f : frames)
    complete.add(f);
  complete.close();
  std::cout << "largest_frame " << largest << "\nlargest_partition " << buffer
            << "\n";
}
int main(int argc, char **argv) try {
  require(argc == 4, "Expected root destination scratch");
  std::cout << std::unitbuf;
  Path dest = argv[2];
  Training t({argv[1], "train"}, dest);
  Examples positives(argv[3]);
  find(t, positives);
  auto frames = discover(t, positives);
  Matches all(argv[3]);
  assign(t, all, frames);
  order(all, frames, dest);
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
