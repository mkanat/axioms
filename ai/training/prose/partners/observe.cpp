// Sample occurrences independently on two disjoint sets of training pages.
// The first occurrence on each page is eligible. Every +1 position, including
// End, is separately retained for rare spellings.
#include "common.hpp"

namespace partners {
struct Stream {
  Map<Id> starts, pages;
  Path source;
  explicit Stream(const Layout &data)
      : starts(data.train / "starts"), pages(data.prose / "train" / "pages"),
        source(data.train / "text") {
    require(starts.n == pages.n + 1 && starts.data()[0] == 2 &&
                starts.data().back() * sizeof(Id) ==
                    std::filesystem::file_size(source),
            "Bad training layout");
  }

  template <class Action> void visit(Action use) const {
    std::ifstream in(source, std::ios::binary);
    std::array<Id, 2> initial;
    require(consume(in, initial) && !initial[0] && !initial[1],
            "Missing leading boundaries");
    std::vector<Id> row;
    for (Id i = 0; i < pages.n; ++i) {
      Id p = starts.data()[i], n = starts.data()[i + 1] - p;
      require(n > 1 && (!i || pages.data()[i] >= pages.data()[i - 1]),
              "Unexpected page or empty paragraph");
      if (row.size() < n + 3)
        row.resize(n + 3);
      in.read(reinterpret_cast<char *>(&row[2]), n * sizeof(Id));
      row[n + 2] = 0;
      require(in && !row[n + 1], "Truncated paragraph");
      for (Id j = 0; j + 1 < n; ++j)
        use(pages.data()[i], p + j, &row[j + 2]);
    }
  }
};

// A deterministic reservoir draw, used only to cap the number of witnesses.
// Replacing the first occurrence policy or the page order changes the draw.
Id draw(Id position, Id pages) {
  Wide u = position + 0x9e3779b97f4a7c15ULL;
  u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
  u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;
  return ((u ^ (u >> 31)) >> 32) * pages >> 32;
}

void sample_articles(const Layout &data, const Frequencies &freq,
                     const Stream &source) {
  // Capacity follows observed totals. Rare words need fewer than 32 places.
  std::vector<Id> offsets(freq.words() + 1);
  for (Id x = 0; x < freq.words(); ++x) {
    Id n = freq.eligible(x) ? std::min(freq.count(x), sample) : 0;
    offsets[x + 1] = offsets[x] + n;
    require(offsets[x + 1] >= offsets[x], "Too many positions");
  }
  std::vector<Id> last(freq.words(), invalid);
  std::vector<std::array<Id, folds>> seen(freq.words());
  std::vector<Observation> evidence(Wide(folds) * offsets.back());
  std::cout << "Reserved " << evidence.size() << " positions\n" << std::flush;
  source.visit([&](Id page, Id p, const Id *here) {
    Id x = *here;
    if (x >= freq.words())
      throw std::runtime_error("Unknown training word");
    if (offsets[x + 1] == offsets[x] || last[x] == page)
      return;
    last[x] = page;
    Id side = page % folds;
    Id n = ++seen[x][side];
    Id at = n <= sample ? n - 1 : draw(p, n);
    if (at < sample) {
      Wide slot = Wide(side) * offsets.back() + offsets[x] + at;
      evidence[slot] = {p, here[-1], here[-2], here[1], here[2]};
    }
  });
  Wide pages = 0, kept = 0;
  for (Id x = 0; x < freq.words(); ++x) {
    for (Id side = 0; side < folds; ++side) {
      Id n = std::min(seen[x][side], sample);
      pages += seen[x][side];
      kept += n;
      Wide slot = Wide(side) * offsets.back() + offsets[x];
      require(offsets[x] + n <= offsets[x + 1], "Overflow in observations");
      for (Id i = 0; i < n; ++i)
        require(evidence[slot + i].position, "Missing witness");
    }
  }
  save(data.work / "profiles", evidence);
  save(data.work / "profiles.starts", offsets);
  save(data.work / "profiles.pages", seen);
  std::cout << pages << " spelling-page pairs, " << kept << " sampled\n"
            << std::flush;
}

void all_followers(const Layout &data, const Frequencies &freq,
                   const Stream &source) {
  std::vector<Id> offsets(freq.words() + 1);
  for (Id x = 0; x < freq.words(); ++x)
    offsets[x + 1] = offsets[x] + (freq.rare(x) ? freq.count(x) : 0);
  std::vector<Id> slot(offsets), values(offsets.back());
  source.visit([&](Id, Id, const Id *here) {
    Id x = *here;
    if (offsets[x] != offsets[x + 1]) {
      if (slot[x] >= offsets[x + 1])
        throw std::runtime_error("Too many followers");
      values[slot[x]++] = here[1];
    }
  });
  for (Id x = 0; x < freq.words(); ++x) {
    if (slot[x] != offsets[x + 1])
      throw std::runtime_error("Missing followers");
    std::sort(values.begin() + offsets[x], values.begin() + offsets[x + 1]);
  }
  save(data.work / "next.starts", offsets);
  save(data.work / "next.words", values);
  std::cout << values.size() << " followers of rare spellings\n";
}
} // namespace partners

int main(int argc, char **argv) {
  using namespace partners;
  require(argc == 2, "Expected the common root");
  Layout data(argv[1]);
  Frequencies freq(data);
  Stream source(data);
  sample_articles(data, freq, source);
  all_followers(data, freq, source);
}
