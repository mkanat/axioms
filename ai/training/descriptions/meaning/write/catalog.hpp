// Keep only observed pairs that won a ballot. A request supplies a
// paragraph and the opening of its short description, possibly empty.
#pragma once
#include "context.hpp"
namespace describe {
using Letters = std::span<const uint8_t>;
struct Catalogue {
  Table table;
  std::vector<uint8_t> lengths;
  uint64_t represented = 0;
  Catalogue(const Path &folder, size_t names, Id ratio, bool donors = true)
      : lengths(names) {
    require(ratio > 0 && ratio <= widest,
            "Need a ratio bound in 1 through 128");
    std::map<Link, Id> amount;
    for (auto e : read<Entry>(folder / "entries")) {
      if (ratio && (uint64_t(e.pages_at_shape) * ratio < e.x + e.y))
        continue;
      auto &link = e.role;
      amount.try_emplace(link, 0);
      lengths.at(link.x[0]) |= 1u << width(link.x);
      auto &all = table[link.x];
      auto it = std::ranges::find_if(
          all, [&link](auto &r) { return r.choices.front().role == link; });
      if (it == all.end())
        it = all.emplace(all.end());
      it->choices.push_back(e);
    }
    if (!donors)
      return;
    // Count first to reserve exactly the space needed. Sorting the
    // examples would change the tie breaker on writing.
    read_examples(folder / "examples", [&](const Example &e) {
      if (auto it = amount.find(e.role); it != amount.end())
        ++it->second;
    });
    std::map<Link, Candidate *> places;
    for (auto &[key, options] : table)
      for (auto &c : options) {
        auto role = c.choices.front().role;
        c.donors.reserve(amount.at(role));
        places[role] = &c;
      }
    read_examples(folder / "examples", [&](const Example &e) {
      if (auto it = places.find(e.role); it != places.end()) {
        auto &donors = it->second->donors;
        require(donors.empty() || donors.back().page < e.page,
                "Repeated or unordered example");
        donors.push_back(e);
        ++represented;
      }
    });
    std::cout << amount.size() << " roles with " << represented
              << " writing examples\n";
  }
  template <class F> static void read_examples(const Path &file, F receive) {
    Example e;
    std::ifstream f(file, std::ios::binary);
    while (f.read(reinterpret_cast<char *>(&e), sizeof(e)))
      receive(e);
    require(f.eof() && !f.gcount(), "Missing or truncated examples");
  }
  template <class F> void inspect(Cells p, F use) const {
    for (Id i = 0; i < p.size(); ++i) {
      Id valid = lengths.at(p[i]);
      for (Id n = 1; n <= limit && i + n <= p.size(); ++n) {
        if (!(valid & (1u << n)))
          continue;
        auto x = part(p, i, n);
        auto it = table.find(x);
        if (it == table.end() || unique(p, x) != i)
          continue;
        for (const auto &role : it->second)
          if (absent(p, role.choices.front().role.y))
            use(role, i);
      }
    }
  }
};

struct Reader {
  std::ifstream requests;
  std::vector<Id> row;
  std::vector<uint8_t> letters;
  Words words;
  Cells paragraph, known;
  Id page = 0, seen = 0, learned;
  Reader(const Path &training, const Path &dir)
      : requests(dir / "requests", std::ios::binary),
        letters(read<uint8_t>(dir / "letters")), words(training),
        learned(words.names.size()) {
    std::ifstream f(dir / "additional");
    std::string s;
    words.names.reserve(letters.size());
    while (std::getline(f, s))
      words.names.push_back(s);
    require(f.eof() && !!requests && words.names.size() == letters.size() &&
                letters.size() < marker,
            "Missing requests or vocabulary");
  }
  bool next() {
    Id header[3];
    if (!requests.read(reinterpret_cast<char *>(header), sizeof header)) {
      require(requests.eof() && !requests.gcount(), "Unfinished request");
      return false;
    }
    page = header[0];
    require(header[1] <= 10000000 && header[2] <= 10000000,
            "Excessive request length");
    row.resize(header[1] + header[2]);
    if (!requests.read(reinterpret_cast<char *>(row.data()),
                       row.size() * sizeof(Id)))
      throw std::runtime_error("Missing request words");
    paragraph = Cells(row).first(header[1]);
    known = Cells(row).subspan(header[1]);
    ++seen;
    return true;
  }
  void begin(std::ostream &out) const {
    out << page << '\t' << known.size() << '\t';
  }
  void pass(std::ostream &out) const {
    begin(out);
    out << "pass\t\n";
  }
  void answer(std::ostream &out, Cells words_to_write) const {
    begin(out);
    out << "end\t";
    for (size_t j = known.size(); j < words_to_write.size(); ++j) {
      if (j != known.size())
        out << ' ';
      out << words.names.at(words_to_write[j]);
    }
    out << '\n';
  }
};
} // namespace describe
