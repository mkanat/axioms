// Read answers after generation. An evaluated article never becomes evidence.
#include "prefix.hpp"
#include <map>
#include <set>
#include <tuple>

using U64 = std::uint64_t;
using Key = std::tuple<Id, Id, Id>;
U64 address(Id channel, Id x) { return U64(channel) << 32 | x; }

struct Forecast {
  Id channel, gap, x, exact, eligible, earlier, joint, other;
  Words reply;
};

struct Plans {
  Candidates candidates;
  std::set<Key> prior;
  std::vector<std::string> names;
  std::unordered_map<U64, Forecast> choices;
  std::map<std::string, Id> index;

  explicit Plans(const std::string &root) : candidates(root) {
    std::ifstream input(root + "/forecast");
    std::string line;
    if (!std::getline(input, line))
      throw std::runtime_error("Missing table");
    std::istringstream fields(line);
    std::string word;
    for (auto key : {"channel", "gap", "x", "exact", "eligible", "earlier",
                     "joint_support", "other_support"})
      if (!(fields >> word) || word != key)
        throw std::runtime_error("Table changed shape");
    while (fields >> word) {
      if (!index.emplace(word, names.size()).second)
        throw std::runtime_error("Repeated method");
      names.push_back(word);
    }
    if (names.empty() || names.front() != "visible")
      throw std::runtime_error("No literal comparison");
    while (std::getline(input, line)) {
      std::istringstream row(line);
      Forecast f;
      if (!(row >> f.channel >> f.gap >> f.x >> f.exact >> f.eligible >>
            f.earlier >> f.joint >> f.other))
        throw std::runtime_error("Partial table");
      f.reply.resize(names.size());
      for (auto &x : f.reply)
        if (!(row >> x))
          throw std::runtime_error("Partial forecast");
      if (row >> word ||
          !choices.emplace(address(f.channel, f.x), std::move(f)).second)
        throw std::runtime_error("Ambiguous opening");
    }
    if (!input.eof() || choices.empty())
      throw std::runtime_error("Missing forecasts");
    std::ifstream known(root + "/offered");
    Id c, x, y, count, position;
    while (known >> c >> x >> y >> count >> position)
      if (!count || !prior.emplace(c, x, y).second)
        throw std::runtime_error("Invalid observed ending");
    if (!known.eof() || prior.empty())
      throw std::runtime_error("Missing endings");
  }
  const Forecast &at(const Event &e) const {
    const auto &v =
        choices.at(address(e.marker ? 2 * e.marker + 1 : 2 * e.gap, e.x));
    if (v.gap != 2 * e.gap)
      throw std::runtime_error("Wrong interior");
    return v;
  }
};

struct Accum {
  U64 n = 0, pages = 0;
  std::vector<U64> correct, changed, wins, losses, plus, minus;
  std::vector<int> page;
  U64 last = UINT64_MAX;
  void close() {
    for (size_t j = 0; j < page.size(); ++j) {
      plus[j] += page[j] > 0;
      minus[j] += page[j] < 0;
      page[j] = 0;
    }
  }
  void enter(U64 doc, const Forecast &v, Id y) {
    if (!n) {
      for (auto *c : {&correct, &changed, &wins, &losses, &plus, &minus})
        c->resize(v.reply.size());
      page.resize(v.reply.size());
    }
    if (doc != last) {
      if (n)
        close();
      ++pages;
      last = doc;
    }
    ++n;
    bool base = v.reply.front() == y;
    for (size_t i = 0; i < v.reply.size(); ++i) {
      bool hit = v.reply[i] == y;
      correct[i] += hit;
      changed[i] += v.reply[i] != v.reply[0];
      wins[i] += hit && !base;
      losses[i] += base && !hit;
      page[i] += int(hit) - int(base);
    }
  }
  void show(std::ostream &f, const std::string &name, const Plans &p) {
    close();
    for (size_t i = 0; i < correct.size(); ++i) {
      if (correct[0] + wins[i] != correct[i] + losses[i])
        throw std::runtime_error("Inconsistent score");
      f << name << ' ' << p.names[i] << ' ' << n << ' ' << pages << ' '
        << correct[i] << ' ' << changed[i] << ' ' << wins[i] << ' ' << losses[i]
        << ' ' << plus[i] << ' ' << minus[i] << '\n';
    }
  }
};

struct Cell {
  U64 doc = UINT64_MAX;
  std::array<Id, 2> n{};
  std::array<Words, 2> hits;
};

struct Matches {
  std::map<U64, Cell> records;
  Words ids;
  explicit Matches(const Plans &p) {
    for (auto label : {"joint", "inside", "other", "other_inside", "near",
                       "slots", "last", "direction"})
      ids.push_back(p.index.at(label));
  }
  void enter(U64 doc, const Event &e, const Forecast &v, const Plans &p) {
    auto key = address(v.gap, e.x);
    auto &c = records[key];
    if (c.doc == doc)
      return;
    if (c.doc == UINT64_MAX)
      for (auto &w : c.hits)
        w.resize(ids.size());
    c.doc = doc;
    const Forecast &bare = e.marker ? p.choices.at(key) : v;
    auto k = e.marker != 0;
    ++c.n[k];
    for (size_t j = 0; j < ids.size(); ++j) {
      Id method = ids[j];
      if (bare.reply[method] != v.reply[method])
        throw std::runtime_error("Exposure changed a fixed partner");
      c.hits[k][j] += v.reply[method] == e.answer;
    }
  }
  void show(std::ostream &f, const Plans &p) const {
    f << "gap x present absent support other_support";
    for (auto i : ids)
      f << ' ' << p.names[i] << "_present " << p.names[i] << "_absent";
    f << '\n';
    for (auto &[key, c] : records) {
      const auto &v = p.choices.at(key);
      f << v.gap / 2 << ' ' << v.x << ' ' << c.n[1] << ' ' << c.n[0] << ' '
        << v.joint << ' ' << v.other;
      for (size_t i = 0; i < ids.size(); ++i)
        f << ' ' << c.hits[1][i] << ' ' << c.hits[0][i];
      f << '\n';
    }
  }
};

struct Study {
  const Plans &plans;
  Matches matched;
  std::map<std::string, Accum> totals;
  U64 previous = UINT64_MAX, first = UINT64_MAX, first_switch = UINT64_MAX;
  explicit Study(const Plans &p) : plans(p), matched(p) {}
  void observe(const Event &e, Id shard) {
    const auto &v = plans.at(e);
    U64 doc = address(shard, e.document);
    if (previous != UINT64_MAX && doc < previous)
      throw std::runtime_error("Changed order");
    previous = doc;
    matched.enter(doc, e, v, plans);
    if (!e.marker)
      return;
    auto add = [&](const std::string &name) {
      totals[name].enter(doc, v, e.answer);
    };
    add("all");
    add("marker_" + std::to_string(e.marker));
    if (doc != first) {
      add("first");
      first = doc;
    }
    add(v.exact ? "seen" : "new_prefix");
    if (!v.earlier)
      add("no_earlier");
    if (!v.earlier && v.joint >= 2) {
      add("apply");
      if (doc != first_switch) {
        add("first_apply");
        first_switch = doc;
      }
    }
    if (v.joint >= 2)
      add("supported");
    if (v.other >= 2)
      add("other_known");
    if (plans.candidates.admit(e.x, e.answer)) {
      add("possible");
      if (!plans.prior.contains(Key{v.channel, e.x, e.answer}))
        add("new");
      if (!plans.prior.contains(Key{v.gap, e.x, e.answer}))
        add("new_gap");
    }
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error(
        "Expected work directory, output prefix and events");
  Plans p(argv[1]);
  Study study(p);
  for (int i = 3; i < argc; ++i) {
    std::ifstream f(argv[i], std::ios::binary);
    Event e;
    while (f.read(reinterpret_cast<char *>(&e), sizeof e))
      study.observe(e, i - 3);
    if (!f.eof() || f.gcount())
      throw std::runtime_error("Incomplete events");
  }
  std::string root = argv[2];
  std::ofstream score(root + ".txt"), pairs(root + ".paired");
  score << "panel method total pages hits changed gains losses plus minus\n";
  for (auto &[key, t] : study.totals)
    t.show(score, key, p);
  study.matched.show(pairs, p);
  score.close();
  pairs.close();
  if (!score || !pairs)
    throw std::runtime_error("Incomplete output");
}
