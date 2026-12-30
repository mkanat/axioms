// Selection of decision IDs for exact inference. No solver or distance graph.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using IDs = std::vector<U>;
using Triple = std::array<U, 3>;
using Triples = std::vector<Triple>;
constexpr U labels = 6119, rows = 34691, copies = 164, n = labels * copies;
using Clock = std::chrono::steady_clock;
auto nanos(Clock::time_point start) {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() -
                                                              start)
      .count();
}

// One posting list per Entity. Scratch space is reused across queries.
struct CSR {
  IDs offsets, postings;
  size_t bytes() const { return 4 * (offsets.size() + postings.size()); }
  explicit CSR(const Triples &input)
      : offsets(n + 1), postings(3 * input.size()) {
    for (auto &t : input)
      for (auto x : t)
        ++offsets[x + 1];
    std::partial_sum(offsets.begin(), offsets.end(), offsets.begin());
    IDs pos = offsets;
    for (U i = 0; i < input.size(); ++i)
      for (auto x : input[i])
        postings[pos[x]++] = i;
  }
};

struct Traversal {
  IDs seen, stack, touched;
  std::vector<uint64_t> marks;
  U epoch = 0;
  explicit Traversal(size_t m) : seen(n), marks((m + 63) / 64) {}
  U gather(const CSR &index, const Triples &input, Triple asked, IDs &out) {
    ++epoch;
    U entities = 0;
    auto visit = [&](U v) {
      if (seen[v] != epoch) {
        seen[v] = epoch;
        stack.push_back(v);
        ++entities;
      }
    };
    for (U v : asked)
      visit(v);
    while (!stack.empty()) {
      U v = stack.back();
      stack.pop_back();
      for (U j = index.offsets[v]; j < index.offsets[v + 1]; ++j) {
        U id = index.postings[j], w = id / 64;
        auto bit = uint64_t(1) << (id % 64);
        if (marks[w] & bit)
          continue;
        if (!marks[w])
          touched.push_back(w);
        marks[w] |= bit;
        for (auto x : input[id])
          visit(x);
      }
    }
    auto emit = [&](U w) {
      auto bits = marks[w];
      while (bits) {
        out.push_back(w * 64 + std::countr_zero(bits));
        bits &= bits - 1;
      }
      marks[w] = 0;
    };
    if (touched.size() * 12 < marks.size()) {
      std::sort(touched.begin(), touched.end());
      for (U w : touched)
        emit(w);
    } else {
      for (U w = 0; w < marks.size(); ++w)
        if (marks[w])
          emit(w);
    }
    touched.clear();
    return entities;
  }
};

// The header costs 16 bytes per component, including a count for sizing the
// geometric problem. 'runs' is zero for explicit row IDs.
struct Entry {
  U offset = 0, count = 0, entities = 0, runs = 0;
};

struct Components {
  IDs group, data;
  std::vector<Entry> table;
  size_t bytes() const {
    return 4 * (group.size() + data.size()) + sizeof(Entry) * table.size();
  }
  Components(const Triples &input, bool compact) : group(n) {
    std::iota(group.begin(), group.end(), 0);
    IDs sizes(n, 1);
    auto root = [&](U i) {
      while (group[i] != i) {
        group[i] = group[group[i]];
        i = group[i];
      }
      return i;
    };
    for (auto &t : input) {
      U a = root(t[0]);
      for (int j = 1; j < 3; ++j) {
        U b = root(t[j]);
        if (a == b)
          continue;
        if (sizes[a] < sizes[b])
          std::swap(a, b);
        group[b] = a;
        sizes[a] += sizes[b];
      }
    }
    for (U i = 0; i < n; ++i)
      group[i] = root(i);
    for (U i = 0; i < n; ++i)
      if (group[i] == i) {
        sizes[i] = table.size();
        table.push_back({});
      }
    for (U &g : group) {
      g = sizes[g];
      ++table[g].entities;
    }
    U last = n;
    for (auto &t : input) {
      U g = group[t[0]];
      auto &r = table[g];
      ++r.count;
      if (compact && g != last)
        ++r.runs;
      last = g;
    }
    U words = 0;
    IDs pos;
    for (auto &r : table) {
      if (2 * r.runs >= r.count)
        r.runs = 0;
      pos.push_back(r.offset = words);
      words += r.runs ? 2 * r.runs : r.count;
    }
    data.resize(words);
    last = n;
    for (U i = 0; i < input.size(); ++i) {
      U g = group[input[i][0]];
      if (!table[g].runs)
        data[pos[g]++] = i;
      else {
        if (g != last) {
          data[pos[g]] = i;
          pos[g] += 2;
        }
        ++data[pos[g] - 1];
      }
      last = g;
    }
  }
  // The benchmark uses 3 distinct Entities remaining after simplification.
  std::pair<U, U> gather(Triple asked, IDs *out) const {
    U entities = 0, rows = 0;
    Triple ids{group[asked[0]], group[asked[1]], group[asked[2]]};
    for (int j = 0; j < 3; ++j) {
      if (std::find(ids.begin(), ids.begin() + j, ids[j]) != ids.begin() + j)
        continue;
      auto r = table[ids[j]];
      entities += r.entities;
      rows += r.count;
      if (!out)
        continue;
      U split = out->size();
      if (!r.runs)
        out->insert(out->end(), data.begin() + r.offset,
                    data.begin() + r.offset + r.count);
      else {
        for (U i = r.offset; i < r.offset + 2 * r.runs; i += 2)
          for (U k = 0; k < data[i + 1]; ++k)
            out->push_back(data[i] + k);
      }
      if (split && split < out->size() && (*out)[split] < (*out)[split - 1])
        std::inplace_merge(out->begin(), out->begin() + split, out->end());
    }
    return {entities, rows};
  }
};

Triple shift(Triple t, U copy) {
  for (auto &x : t)
    x += copy * labels;
  return t;
}

struct Input {
  Triples facts, tiny;
  IDs large;
  Input(std::string shape) {
    // Component numbers supplied by a reference traversal of the source.
    IDs first, second;
    std::array<U, labels> reference;
    std::array<IDs, 44> ids;
    for (U i = 0; i < labels; ++i) {
      U g;
      if (!(std::cin >> g) || g >= ids.size())
        throw std::runtime_error("labels");
      reference[i] = g;
      ids[g].push_back(i);
    }
    std::array<U, 44> counts{};
    Triples base(rows);
    for (auto &t : base) {
      for (auto &x : t)
        if (!(std::cin >> x) || x >= labels)
          throw std::runtime_error("rows");
      ++counts[reference[t[0]]];
    }
    for (U i = 0; i < ids.size(); ++i) {
      auto &v = ids[i];
      if (v.size() == 3 && counts[i] == 2)
        tiny.push_back({v[0], v[1], v[2]});
      if (v.size() == 5943 && counts[i] == 34419)
        large = v;
      first.push_back(v.at(0));
      second.push_back(v.at(1));
    }
    assert(tiny.size() == 20 && large.size() == 5943);
    facts.reserve(rows * copies + ids.size() * copies);
    if (shape == "striped") {
      for (auto t : base)
        for (U c = 0; c < copies; ++c)
          facts.push_back(shift(t, c));
    } else {
      for (U c = 0; c < copies; ++c)
        for (auto t : base)
          facts.push_back(shift(t, c));
      // A tie from an anchor to two Entities of each other component.
      if (shape == "joined")
        for (U c = 0; c < copies; ++c)
          for (U j = 0; j < ids.size(); ++j)
            if (c || j)
              facts.push_back(
                  {first[0], first[j] + c * labels, second[j] + c * labels});
    }
  }
  Triples make(std::string kind, U count, std::mt19937 &rng) const {
    Triples qs;
    for (U i = 0; i < count; ++i) {
      U c = rng() % copies;
      Triple q;
      if (kind == "tiny")
        q = shift(tiny[rng() % tiny.size()], c);
      else {
        for (U j = 0; j < 3; ++j) {
          do {
            q[j] = large[rng() % large.size()] + c * labels;
          } while (std::find(q.begin(), q.begin() + j, q[j]) != q.begin() + j);
        }
      }
      if (kind == "cross")
        q[2] = large[rng() % large.size()] +
               labels * ((c + 1 + rng() % (copies - 1)) % copies);
      qs.push_back(q);
    }
    return qs;
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  std::string shape = argv[1];
  if (shape != "copies" && shape != "striped" && shape != "joined")
    return 1;
  int blocks = std::stoi(argv[2]);
  Input input(shape);
  auto &facts = input.facts;
  std::mt19937 rng(84755);
  std::vector<std::string> methods{"csr", "groups", "compact"};
  std::vector<std::string> cases =
      shape == "joined" ? std::vector<std::string>{"joined"}
                        : std::vector<std::string>{"tiny", "large", "cross"};
  IDs out;
  out.reserve(facts.size());
  Traversal work(facts.size());
  std::cout << "shape,block,method,build_ns,bytes,peak_kib,request,queries,"
               "entities,facts,query_ns,plan_queries,plan_ns\n";
  for (int b = -1; b < blocks; ++b) {
    std::shuffle(methods.begin(), methods.end(), rng);
    std::vector<Triples> batches;
    for (auto &kind : cases)
      batches.push_back(input.make(kind,
                                   kind == "tiny"     ? 8192
                                   : kind == "joined" ? 1
                                                      : 16,
                                   rng));
    std::vector<IDs> references(cases.size());
    Triples plans = input.make("cross", 65536, rng);
    for (auto &method : methods) {
      auto t = Clock::now();
      std::optional<CSR> csr;
      std::optional<Components> components;
      if (method == "csr")
        csr.emplace(facts);
      else
        components.emplace(facts, method == "compact");
      auto build = nanos(t);
      auto bytes = csr ? csr->bytes() : components->bytes();
      if (components)
        assert(components->table.size() == (shape == "joined" ? 1 : 7216));
      for (U j = 0; j < cases.size(); ++j) {
        auto &kind = cases[j];
        auto &queries = batches[j];
        U e = kind == "joined"  ? n
              : kind == "tiny"  ? 3
              : kind == "large" ? 5943
                                : 11886;
        U m = kind == "joined"  ? facts.size()
              : kind == "tiny"  ? 2
              : kind == "large" ? 34419
                                : 68838;
        IDs result;
        result.reserve(m * queries.size());
        t = Clock::now();
        for (auto q : queries) {
          out.clear();
          if (csr) {
            U seen = work.gather(*csr, facts, q, out);
            assert(seen == e);
          } else {
            auto [seen, needed] = components->gather(q, &out);
            assert(seen == e && needed == m);
          }
          assert(out.size() == m);
          result.insert(result.end(), out.begin(), out.end());
        }
        auto elapsed = nanos(t);
        auto &reference = references[j];
        if (reference.empty())
          reference = std::move(result);
        else
          assert(result == reference);
        auto plan = 0LL;
        if (components && j == 0) {
          t = Clock::now();
          uint64_t sum = 0;
          for (auto q : plans) {
            auto [a, c] = components->gather(q, nullptr);
            sum += a + c;
          }
          plan = nanos(t);
          assert(sum == plans.size() * (shape == "joined" ? n + facts.size()
                                                          : 11886 + 68838));
        }
        rusage stats{};
        if (getrusage(RUSAGE_SELF, &stats))
          return 2;
        if (b >= 0)
          std::cout << shape << ',' << b << ',' << method << ',' << build << ','
                    << bytes << ',' << stats.ru_maxrss << ',' << kind << ','
                    << queries.size() << ',' << e << ',' << m << ',' << elapsed
                    << ',' << (plan ? plans.size() : 0) << ',' << plan << '\n';
      }
    }
    std::cout.flush();
  }
}
