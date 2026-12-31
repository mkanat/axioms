// Determine the earlier origins from visible positions alone for every cut.
#include "prefix.hpp"

struct Gather {
  Candidates candidates;
  Openings forms;
  std::uint64_t n = 0, active = 0;
  explicit Gather(const std::string &root) : candidates(root), forms(root) {}

  void apply(Id doc, Id start, const Words &t, std::ostream &out) {
    for (Id i = 0; i + 1 < t.size(); ++i) {
      auto first = t[i + 1];
      if (first >= forms.groups.size() || forms.groups[first].empty())
        continue;
      if (!candidates.contains(t[i]))
        continue;
      for (const auto &g : forms.groups[first]) {
        auto q = i + 1 + g.between.size();
        if (q >= t.size() ||
            !std::equal(g.between.begin(), g.between.end(), t.begin() + i + 1))
          continue;
        Id marker = 0;
        for (const auto &s : g.signs)
          if (i >= s.earlier && s.admits(t[i - 1], i > 1 ? t[i - 2] : 0)) {
            marker = s.id;
            break;
          }
        n++;
        active += marker != 0;
        store(out, Event{doc, start + i, t[i], g.number, marker, t[q]});
      }
    }
  }
};

int main(int argc, char **argv) {
  if (argc != 5 && argc != 6)
    throw std::runtime_error(
        "Expected work directory, text, ends, output and optional Mass map");
  Gather gather(argv[1]);
  std::ifstream text(argv[2], std::ios::binary),
      ends(argv[3], std::ios::binary);
  std::ofstream out(argv[4], std::ios::binary);
  Words ids;
  if (argc == 6) {
    std::ifstream f(argv[5], std::ios::ate | std::ios::binary);
    auto bytes = f.tellg();
    if (bytes <= 0 || bytes % sizeof(Id))
      throw std::runtime_error("Token map");
    ids.resize(bytes / sizeof(Id));
    if (!f.seekg(0).read(reinterpret_cast<char *>(ids.data()), bytes) ||
        ids.front())
      throw std::runtime_error("Incomplete token map");
  }
  Id doc = 0, start = 2;
  text.seekg(start * sizeof(Id));
  Words t;
  Pair entry;
  while (ends.read(reinterpret_cast<char *>(entry.data()), sizeof entry)) {
    auto [stop, use] = entry;
    if (stop <= start || use > 1)
      throw std::runtime_error("Document bounds");
    t.resize(stop - start);
    if (!text.read(reinterpret_cast<char *>(t.data()), t.size() * sizeof(Id)) ||
        t.back())
      throw std::runtime_error("Document text");
    if (use) {
      if (!ids.empty())
        for (auto &w : t)
          w = ids.at(w);
      gather.apply(doc, start, t, out);
    }
    ++doc;
    start = stop;
  }
  out.close();
  if (!ends.eof() || ends.gcount() || !out || text.peek() != EOF || !doc)
    throw std::runtime_error("Incomplete pass");
  std::cout << doc << " documents, " << gather.n << " openings, "
            << gather.active << " matched\n";
}
