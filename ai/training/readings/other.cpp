// Negative and wider controls, over ALL training positions. No reference data.
// For each query, use the same disjoint cues as "near" and count the same
// intersections, changing only what constitutes an eligible place.
#include "compare.hpp"
#include <bit>

struct Pairs {
  std::uint64_t number[uses][uses] = {};
  using Hist = std::array<Word, 16>;
  void append(const Hist &h) {
    for (int m = 0; m < 16; ++m)
      for (int i = 0; i < uses; ++i)
        for (int j = i; j < uses; ++j)
          if ((m >> i) & (m >> j) & 1)
            number[i][j] += h[m];
  }
  void show(std::ostream &out) const {
    for (int i = 0; i < uses; ++i)
      out << number[i][i] << ' ';
    for (int i = 0; i < uses; ++i)
      for (int j = i + 1; j < uses; ++j)
        out << number[i][j] << ' ';
    out << '\n';
  }
};

// At a cue at p, bit 0 denotes center p-6 and bit 12 denotes p+6.
// Remember the last 13 centers of each use so each set member and each
// common center is counted exactly once. No cue belongs to two uses.
struct Recent {
  Word last[uses] = {}, positions[uses] = {};
  Word seen(int i, Word p) const {
    return positions[i] >> std::min(p - last[i], Word(width));
  }
  void add(Pairs &counts, int i, Word p, Word centers) {
    Word old = seen(i, p), fresh = centers & ~old;
    if (!fresh)
      return;
    positions[i] = old | centers;
    last[i] = p;
    counts.number[i][i] += std::popcount(fresh);
    for (int j = 0; j < uses; ++j)
      if (j != i)
        counts.number[std::min(i, j)][std::max(i, j)] +=
            std::popcount(fresh & seen(j, p));
  }
};

struct Result {
  Pairs all, signed_all, paragraphs, with_word, around, away, articles,
      containing;
  void show(std::ostream &out) const {
    for (auto counts : {all, signed_all, paragraphs, with_word, around, away,
                        articles, containing})
      counts.show(out);
  }
};

struct Probe {
  // One shard of a single question.
  Recent any, signed_any;
  Pairs::Hist doc{}, same{}, middle{}, shifted{}, whole{}, included{};
  Word seen = 0, origin = 0;
  Word last = UINT32_MAX, article = 0;
  bool present = false;
  static constexpr Word duplicate = UINT32_MAX;

  Lookup tags;
  Word read(const Word *p) const {
    Word mask = 0;
    for (int i = 1; i <= radius; ++i)
      mask |= tags[p[i]] | tags[p[-i]];
    return mask;
  }
  // Exactly one W in the training paragraph. Both windows must be full and
  // disjoint. Where possible balance the direction by source position parity.
  void compare(const Word *text, Word a, Word b) {
    if (origin < a + radius || origin + radius >= b)
      return;
    bool right = origin + width + radius < b,
         left = origin >= a + width + radius;
    if (!right && !left)
      return;
    Word other =
        right && (!left || (origin & 1)) ? origin + width : origin - width;
    ++middle[read(text + origin)];
    ++shifted[read(text + other)];
  }
  void conclude() {
    ++whole[article];
    if (present)
      ++included[article];
    article = 0;
    present = false;
  }
  void finish(const Word *data, Word a, Word b, Word page) {
    if (last != page) {
      conclude();
      last = page;
    }
    article |= seen;
    present |= origin != 0;
    ++doc[seen];
    if (origin) {
      ++same[seen];
      if (origin != duplicate)
        compare(data, a, b);
    }
    origin = seen = 0;
  }
  void append(Result &r) {
    conclude();
    r.paragraphs.append(doc);
    r.with_word.append(same);
    r.around.append(middle);
    r.away.append(shifted);
    r.articles.append(whole);
    r.containing.append(included);
  }
};

struct Cue {
  Word question, use, exact_centers, next;
};

struct Scan {
  std::vector<Word> head;
  std::vector<Cue> links;
  std::vector<Probe> table;
  std::vector<Word> active;
  std::vector<Word> ends;
  Word page = 0;

  Scan(const std::string &work, const std::vector<Panel> &panels)
      : table(panels.size()), ends(read_words(work + ".pages")) {
    auto common = read_words(work + ".ids");
    std::vector<Word> local(*std::max_element(common.begin(), common.end()) +
                            1);
    for (Word i = 0; i < common.size(); ++i)
      local[common[i]] = i;
    head.resize(common.size());
    links.push_back({});
    for (Word q = 0; q < panels.size(); ++q) {
      auto &panel = panels[q];
      auto &probe = table[q];
      Columns c(panel, View::both);
      for (Word u = 0; u < uses; ++u)
        for (int j = 0; j < width; ++j) {
          Word mass = panel[u][j].mass;
          if (mass >= local.size() || !local[mass])
            continue;
          Word w = local[mass], code = 1 + u * width + j;
          if (j == radius && !u) {
            // Use index 4 marks the center W itself.
            links.push_back({q, uses, 0, head[w]});
            head[w] = links.size() - 1;
          }
          if (!part(c.match[j][code], near))
            continue;
          if (!probe.tags.add(w, 1u << u))
            continue;
          Word centers = 0;
          for (int d = -radius; d <= radius; ++d)
            if (panel[u][radius + d].mass == mass)
              centers |= 1u << (radius - d);
          links.push_back({q, u, centers, head[w]});
          head[w] = links.size() - 1;
        }
    }
  }

  void paragraph(const Word *text, Word base, Word a, Word b,
                 std::vector<Result> &result) {
    for (Word p = a; p < b; ++p) {
      auto k = head[text[p]];
      if (!k)
        continue;
      Word first = radius - std::min(p - a, Word(radius));
      Word end = radius + std::min(b - p, Word(radius + 1));
      Word possible = ((1u << end) - (1u << first)) & ~(1u << radius);
      for (; k; k = links[k].next) {
        auto &cue = links[k];
        auto q = cue.question;
        auto &probe = table[q];
        if (!probe.seen && !probe.origin)
          active.push_back(q);
        if (cue.use == uses) {
          probe.origin = probe.origin ? Probe::duplicate : p;
          continue;
        }
        probe.seen |= 1u << cue.use;
        probe.any.add(result[q].all, cue.use, base + p, possible);
        probe.signed_any.add(result[q].signed_all, cue.use, base + p,
                             possible & cue.exact_centers);
      }
    }
    while (base + a >= ends[page])
      ++page;
    for (Word q : active)
      table[q].finish(text, a, b, page);
    active.clear();
  }

  void scan(const std::string &folder, std::vector<Result> &result) {
    auto starts = read_words(folder + "/starts");
    if (ends.back() != starts.back())
      throw std::runtime_error("Article and paragraph boundaries disagree");
    std::ifstream file(folder + "/text", std::ios::binary);
    // Keep the two leading zeros at the start of the first block and two
    // empty slots at the start of every later block (zero denotes no origin).
    file.seekg(starts.front() * sizeof(Word));
    for (Word i = 0; i + 1 < starts.size();) {
      Word j = i + 1;
      while (j + 1 < starts.size() && starts[j] - starts[i] < (1u << 21))
        ++j;
      Word n = starts[j] - starts[i], base = starts[i] - 2;
      std::vector<Word> data(n + 2);
      if (!file.read(reinterpret_cast<char *>(data.data() + 2),
                     n * sizeof(Word)))
        throw std::runtime_error("Missing paragraphs");
      while (i < j) {
        paragraph(data.data(), base, starts[i] - base, starts[i + 1] - base - 1,
                  result);
        ++i;
      }
    }
    for (Word q = 0; q < table.size(); ++q)
      table[q].append(result[q]);
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error("Expected folder, split.seed, index folders...");
  std::string root = std::string(argv[1]) + "/", batch = root + argv[2];
  auto panels = load(batch);
  std::vector<Result> result(panels.size());
  for (int i = 3; i < argc; ++i) {
    std::cout << argv[i] << std::endl;
    Scan part(root + "0" + std::to_string(i - 3), panels);
    part.scan(argv[i], result);
  }
  std::ofstream out(batch + ".other");
  for (auto &r : result)
    r.show(out);
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete controls");
}
