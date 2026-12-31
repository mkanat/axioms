// The two projected spelling lists have empty intersection. Every link
// must therefore be made through an earlier exchange of distinct Masses.
#include "align.hpp"
using namespace articles;
namespace {
enum Rule {
  word,
  unordered,
  ordered,
  opposite_order,
  signed_distance,
  reverse_distance,
  joint,
  count
};
struct Table {
  std::vector<Id> left, right;
  Id n = 1;
  Table(const Path &path, Id vocabulary) : left(vocabulary), right(vocabulary) {
    std::ifstream in(path);
    Id x, y;
    while (in >> x >> y) {
      require(x && y && x != y && x < vocabulary && y < vocabulary &&
                  !left[x] && !left[y] && !right[x] && !right[y],
              "Overlapping spellings");
      left[x] = right[y] = n++;
    }
    require(in.eof() && n <= 1024, "Bad correspondence list");
  }
};
struct Item {
  Id row;
  int step;
};
struct Edition {
  std::vector<std::vector<Id>> shared;
  std::vector<std::vector<Item>> posting;
  Edition(const Rows &rows, const std::vector<Id> &link, Id n)
      : shared(rows.size()), posting(n * n) {
    for (Id i = 0; i < rows.size(); ++i) {
      std::array<At, width> first;
      Id k = 0;
      for (auto point : rows[i].first) {
        Id x = link[point.value & form];
        if (!x)
          continue;
        shared[i].push_back(x);
        posting[x].push_back({i, 0});
        for (Id p = k; p > 0; --p) {
          auto a = first[p - 1];
          int d = point.at - a.at;
          if (d > 3)
            break;
          require(x != a.value, "Repeated projected spelling");
          Id key = std::min(x, a.value) * n + std::max(x, a.value);
          posting[key].push_back({i, a.value < x ? d : -d});
        }
        first[k++] = {x, point.at};
      }
    }
  }
};
struct Presence {
  std::array<Id, count> total{}, peak{};
  void add(Rule method, Id strength) {
    ++total[method];
    peak[method] = std::max(peak[method], strength);
  }
  void include(int left, int right, Id strength) {
    if (!left) {
      require(!right, "Invalid singleton");
      add(word, strength);
      add(joint, strength);
    } else {
      require(right, "Invalid pair");
      add(unordered, strength);
      add((left > 0) == (right > 0) ? ordered : opposite_order, strength);
      if (left == right) {
        add(signed_distance, strength);
        add(joint, strength);
      }
      if (left == -right)
        add(reverse_distance, strength);
    }
  }
};
struct Pick {
  Vote vote;
  Id n = 0;
};
struct Ballot {
  std::array<Pick, count> methods{};
  void update(Id choice, Id common, const Presence &evidence) {
    for (Id k = 0; k < count; ++k) {
      Id value = evidence.total[k];
      if (!value)
        continue;
      require(value < (1u << 16), "Too many origins");
      Id rank = (value << 16) | (evidence.peak[k] << 8) | common;
      methods[k].vote.add(rank, choice);
      ++methods[k].n;
    }
  }
};
std::vector<uint8_t> active(const Path &file, Id n) {
  std::vector<uint8_t> q(n);
  std::ifstream in(file, std::ios::binary);
  require(bool(in.read(reinterpret_cast<char *>(q.data()), n)) &&
              in.peek() == EOF,
          "Invalid blinded question flags");
  return q;
}
void save(const Path &path, const std::vector<uint8_t> &mask,
          const std::vector<Ballot> &source, const std::vector<Ballot> &other) {
  std::ofstream out(path, std::ios::binary);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  for (Id i = 0; i < mask.size(); ++i)
    if (mask[i]) {
      out.write(reinterpret_cast<const char *>(&i), 4);
      for (Id k = 0; k < count; ++k) {
        auto &pick = source[i].methods[k];
        auto &v = pick.vote;
        Id mutual = v.ties == 1 && other[v.row].methods[k].vote.unique_for(i);
        std::array<Id, 5> fields{v.best, v.row, v.ties, pick.n, mutual};
        out.write(reinterpret_cast<const char *>(fields.data()), 20);
      }
    }
  out.close();
}
void run(const Rows &en, const Rows &simple, const Path &out, const Path &map,
         const std::vector<uint8_t> &first, const std::vector<uint8_t> &second,
         const std::string &mode) {
  std::string label = mode + "." + map.filename().string() + ".";
  Table table(map, 1u << word_bits);
  Edition a(en, table.left, table.n), b(simple, table.right, table.n);
  std::vector<Ballot> ordinary(en.size()), small(simple.size());
  std::vector<std::vector<Item>> offers(simple.size());
  std::vector<Id> strengths(a.posting.size(), 0);
  std::ofstream support(out / (label + "support"));
  support.exceptions(std::ios::failbit | std::ios::badbit);
  for (Id key = 1; key < a.posting.size(); ++key) {
    Id x = a.posting[key].size(), y = b.posting[key].size();
    if (!x || !y || x > common_limit || y > common_limit)
      continue;
    strengths[key] = 2 * common_limit + 1 - x - y;
    support << key << '\t' << x << '\t' << y << '\n';
    for (auto s : b.posting[key])
      offers[s.row].push_back({key, s.step});
  }
  support.close();
  std::vector<Id> seen(table.n, none), touched;
  std::vector<Presence> pending(en.size());
  for (Id j = 0; j < simple.size(); ++j) {
    if (offers[j].empty())
      continue;
    touched.clear();
    for (auto p : offers[j]) {
      for (auto q : a.posting[p.row]) {
        auto &record = pending[q.row];
        if (!record.total[word] && !record.total[unordered])
          touched.push_back(q.row);
        record.include(q.step, p.step, strengths[p.row]);
      }
    }
    for (Id k : b.shared[j])
      seen[k] = j;
    for (Id i : touched) {
      Id same = 0;
      for (Id k : a.shared[i])
        same += seen[k] == j;
      ordinary[i].update(j, same, pending[i]);
      small[j].update(i, same, pending[i]);
      pending[i] = {};
    }
  }
  save(out / (label + "en"), first, ordinary, small);
  save(out / (label + "simple"), second, small, ordinary);
}
} // namespace
int main(int argc, char **argv) try {
  require(argc >= 5, "Expected blinded positions, output, active masks and "
                     "correspondence lists");
  for (bool hidden : {false, true}) {
    Path input = argv[1], masks = argv[3];
    Rows en(input / "en", hidden), simple(input / "simple", hidden);
    auto first = active(masks / "en", en.size()),
         second = active(masks / "simple", simple.size());
    for (int k = 4; k < argc; ++k)
      run(en, simple, argv[2], argv[k], first, second,
          hidden ? "hidden" : "visible");
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
