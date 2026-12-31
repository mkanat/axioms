// The donor ballot and all admissible openings can be specified without
// reading or storing a single position beyond the cut being considered.
#include "common.hpp"

namespace partners {
struct ReadSites {
  // Request only positions used by at least one opening. Scan them in the
  // training order. A compact order-statistics table restores request order.
  std::vector<Wide> bits;
  std::vector<Id> index;
  struct Site {
    Id page;
    std::array<Id, 7> following;
  };
  std::vector<Site> data;

  explicit ReadSites(size_t n) : bits((n + 63) / 64) {}
  void mark(Id p) {
    if (p)
      bits.at(p / 64) |= Wide(1) << (p % 64);
  }
  void gather(const Layout &layout) {
    Id count = 0;
    index.resize(bits.size());
    for (size_t i = 0; i < bits.size(); ++i) {
      index[i] = count;
      count += std::popcount(bits[i]);
    }
    std::cout << count << " training origins\n" << std::flush;
    data.resize(count);
    Map<Id> starts(layout.train / "starts");
    Map<Id> pages(layout.prose / "train" / "pages");
    require(starts.n == pages.n + 1, "Mismatched page table");
    Id row = 0, at = 0;
    // Read at most one slab of training prose at a time, plus seven tokens
    // that can complete a response crossing the physical slab boundary.
    constexpr Id slab = 1 << 23;
    std::vector<Id> buffer(slab + 7);
    std::ifstream input(layout.train / "text", std::ios::binary);
    for (Wide base = 0, n = starts.data().back(); base < n; base += slab) {
      Id amount = std::min<Wide>(slab + 7, n - base);
      input.seekg(base * sizeof(Id));
      input.read(reinterpret_cast<char *>(buffer.data()), amount * sizeof(Id));
      require(bool(input), "Unexpected training EOF");
      for (Wide i = 0; i < slab / 64 && base / 64 + i < bits.size(); ++i) {
        Wide mask = bits[base / 64 + i];
        while (mask) {
          Id j = 64 * i + std::countr_zero(mask);
          mask &= mask - 1;
          Wide p = base + j;
          require(p < n && buffer[j], "Invalid training origin");
          while (starts.data()[row + 1] <= p)
            ++row;
          auto &s = data.at(at++);
          s.page = pages.data()[row];
          for (Id k = 0; k < s.following.size(); ++k) {
            require(j + k + 1 < amount, "Missing next position");
            if (!(s.following[k] = buffer[j + k + 1]))
              break;
          }
        }
      }
    }
    require(at == count, "Missing support");
  }

  const Site &get(Id p) const {
    Wide bit = Wide(1) << (p % 64);
    Wide mask = bits.at(p / 64);
    require(p && (mask & bit), "Unrequested site");
    return data.at(index[p / 64] + std::popcount(mask & (bit - 1)));
  }

  Words direct(Id p) const {
    Words words;
    if (!p)
      words.fill(invalid);
    else
      std::copy_n(get(p).following.begin(), words.size(), words.begin());
    return words;
  }
};

struct Openings {
  Wide cuts = 0, rare = 0, short_one = 0, short_two = 0;
  Wide unseen = 0, supported_one = 0, supported_two = 0;
  Wide eligible_one = 0, eligible_two = 0, sites = 0;
  void report(std::ostream &out) const {
    out << "requests\trare\twidth_one\tunseen_pair\twidth_two\tprior_"
           "one\tprior_two"
           "\teligible_one\teligible_two\tsites\n"
        << cuts << '\t' << rare << '\t' << short_one << '\t' << unseen << '\t'
        << short_two << '\t' << supported_one << '\t' << supported_two << '\t'
        << eligible_one << '\t' << eligible_two << '\t' << sites << '\n'
        << std::flush;
  }
};

void select(const Layout &data, const std::string &split, ReadSites &need,
            const Path &plan) {
  Frequencies frequency(data);
  Map<Id> sequence(data.prose / split / "text");
  View text = sequence.data();
  auto literal = data.prose / "literal";
  std::ifstream a(literal / (split + ".one"), std::ios::binary);
  std::ifstream b(literal / (split + ".three"), std::ios::binary);
  std::ifstream w(literal / (split + ".three.witnesses"), std::ios::binary);
  std::ofstream out(plan, std::ios::binary);
  require(a && b && w && out, "Missing literal evidence");
  Reply pre{};
  std::array<Id, 256> previous{};
  Openings totals;
  Id number = 0;
  for (Id pos = 2; pos < text.size(); ++pos) {
    Id x = text[pos];
    if (!x) {
      pre = {};
      continue;
    }
    Reply one, three;
    require(consume(a, one) && consume(b, three), "Missing literal decision");
    ++totals.cuts;
    if (frequency.rare(x)) {
      ++totals.rare;
      require(one.width && one.whole && one.column, "Rare Mass not observed");
      totals.short_one += one.width == 1;
      totals.unseen += one.width == 1 && text[pos - 1] != 0;
      totals.short_two += one.width == 2;
      totals.supported_one += one.width == 1 && pre.width >= 3;
      totals.supported_two += one.width == 2 && pre.width >= 3;
      if (one.width <= 2 && pre.compact()) {
        totals.eligible_one += one.width == 1;
        totals.eligible_two += one.width == 2;
        totals.sites += pre.sites;
        require(pre.pages >= 3 && pre.sites >= pre.pages, "Too few donors");
        Request r{number, x, text[pos - 1], pre.width, pre.sites, one, three};
        emit(out, r);
        for (Id p : {one.whole, one.column, three.whole, three.column})
          need.mark(p);
        for (Id i = 0; i < pre.sites; ++i) {
          Id p = previous[i];
          require(p && (!i || p > previous[i - 1]), "Invalid donor order");
          need.mark(p);
          emit(out, p);
        }
      }
    }
    pre = three;
    if (pre.compact()) {
      w.read(reinterpret_cast<char *>(previous.data()), pre.sites * sizeof(Id));
      require(bool(w), "Truncated witnesses");
    }
    ++number;
  }
  require(a.peek() == EOF && b.peek() == EOF && w.peek() == EOF,
          "Extra entries in literal table");
  out.close();
  require(bool(out), "Cannot write request file");
  totals.report(std::cout);
  std::ofstream coverage(data.work / (split + ".coverage.tsv"));
  totals.report(coverage);
  coverage.close();
  require(bool(coverage), "Cannot save coverage");
}

void supply(const ReadSites &need, const Path &plan, const Path &output) {
  std::ifstream in(plan, std::ios::binary);
  std::ofstream out(output, std::ios::binary);
  require(in && out, "Cannot write panels");
  Request r;
  while (consume(in, r)) {
    Prompt prompt{r,
                  {need.direct(r.one.whole), need.direct(r.one.column),
                   need.direct(r.three.whole), need.direct(r.three.column)}};
    emit(out, prompt);
    for (Id i = 0; i < r.sites; ++i) {
      Id p;
      require(consume(in, p), "Missing training origin");
      auto &v = need.get(p);
      Donor d{p + 1, v.page, v.following[0], {}};
      std::copy_n(v.following.begin() + 1, d.words.size(), d.words.begin());
      emit(out, d);
    }
  }
  out.close();
  require(bool(out), "Truncated result");
}

} // namespace partners

int main(int argc, char **argv) {
  using namespace partners;
  require(argc == 3, "Expected common root and split");
  Layout data(argv[1]);
  std::string split = argv[2];
  auto plan = data.work / (split + ".requests");
  ReadSites need(std::filesystem::file_size(data.train / "text") / sizeof(Id));
  select(data, split, need, plan);
  need.gather(data);
  supply(need, plan, data.work / (split + ".panels"));
}
