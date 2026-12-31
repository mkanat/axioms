// Transform the Simple side of each independently ordered pool, once.
// Never consult a pairing key or target even for training alternatives.
#include "align.hpp"
namespace {
using namespace articles;
struct Link {
  std::vector<Id> translate;
  Id n = 0;
  Link(Id count, const Path &p) : translate(count) {
    std::ifstream f(p);
    Id x, y;
    while (f >> x >> y) {
      require(x > 0 && x < count && y > 0 && y < count && !translate[y],
              "Invalid mapping");
      translate[y] = x;
      ++n;
    }
    require(f.eof(), "Malformed correspondence file");
  }
  Wide apply(Rows &source) const {
    std::vector<Id> seen(translate.size(), none);
    Wide changes = 0;
    for (Id j = 0; j < source.size(); ++j) {
      auto &row = source.data[j];
      row.first.clear();
      for (Id k = 0; k < row.size(); ++k) {
        Id w = row[k];
        if (!w)
          continue;
        if (translate[w]) {
          row.text[k] = Id(row.text[k] & ~form) | translate[w];
          source.vocabulary = std::max(source.vocabulary, row[k]);
          changes += row[k] != w;
        }
        if (seen[row[k]] != j) {
          row.first.push_back({row.text[k], k});
          seen[row[k]] = j;
        }
      }
    }
    return changes;
  }
};

void save(const Path &p, const std::vector<Vote> &items) {
  std::ofstream f(p, std::ios::binary);
  f.exceptions(std::ios::failbit | std::ios::badbit);
  f.write(reinterpret_cast<const char *>(items.data()),
          items.size() * sizeof(Vote));
  f.close();
}

void run(const Rows &en, Rows s, const Path &m, const Path &out,
         const std::string &mode) {
  std::vector<Id> pos(1u << word_bits, none), touched;
  Link links(pos.size(), m);
  auto changes = links.apply(s);
  std::vector<Vote> first(en.size()), second(s.size());
  Origins origins(en, s);
  std::vector<Features> count(en.size());
  Wide offered = 0;
  for (Id j = 0; j < s.size(); ++j) {
    const auto &row = s[j];
    for (auto a : row.first)
      pos[a.value & form] = a.at;
    touched.clear();
    origins.collect(j, count, [&](Id i) { touched.push_back(i); });
    for (Id i : touched) {
      auto &x = count[i];
      Id best = Displacements(en[i], row, pos).rank(x)[places];
      first[i].add(best, j);
      second[j].add(best, i);
      x = {};
      ++offered;
    }
    for (auto a : row.first)
      pos[a.value & form] = none;
  }
  auto label = mode + "." + m.filename().string();
  save(out / (label + ".en"), first);
  save(out / (label + ".simple"), second);
  std::cout << label << '\t' << links.n << '\t' << changes << '\t' << offered
            << '\n'
            << std::flush;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc >= 4,
          "Expected public input folder, output folder and mappings");
  Path folder = argv[1];
  for (bool hidden : {true, false}) {
    Rows en(folder / "en", hidden), s(folder / "simple", hidden);
    for (int i = 3; i < argc; ++i)
      run(en, s, argv[i], argv[2], hidden ? "hidden" : "visible");
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
