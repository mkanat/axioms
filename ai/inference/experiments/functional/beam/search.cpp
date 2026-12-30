// Search for one arithmetic expression giving either ranks or prediction
// classes.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>
using namespace std;
using U = uint32_t;
using B = vector<uint8_t>;
constexpr int width = 24, depth = 17, sampleSize = 1024;
constexpr string_view vars = "abin1248GHxy", unary = "plh", binary = "+^-*mM/%";
using Trace = array<U, sampleSize>;
using Counts = array<array<U, 16>, 16>;
struct Pair {
  U a, b, i;
};
U indexOf(U a, U b, U n) { return a * (2 * n - a - 1) / 2 + b - a - 1; }
U atom(char c, Pair p, U n, const B &row) {
  switch (c) {
  case 'a':
    return p.a;
  case 'b':
    return p.b;
  case 'i':
    return p.i;
  case 'n':
    return n;
  case 'x':
    return row[p.a];
  case 'y':
    return row[p.b];
  case 'G':
    return 16;
  case 'H':
    return 64;
  default:
    return c - '0';
  }
}
U op(char c, U a, U b) {
  switch (c) {
  case 'p':
    return popcount(a);
  case 'l':
    return bit_width(a);
  case 'h':
    return a >> 4;
  case '+':
    return a + b;
  case '^':
    return a ^ b;
  case '-':
    return max(a, b) - min(a, b);
  case '*':
    return a * b;
  case 'm':
    return min(a, b);
  case 'M':
    return max(a, b);
  case '/':
    return b ? a / b : 0;
  case '%':
    return b ? a % b : 0;
  default:
    throw logic_error("unknown operator");
  }
}
constexpr auto arity = [] {
  array<U, 256> kinds{};
  for (char c : unary)
    kinds[U(c)] = 1;
  for (char c : binary)
    kinds[U(c)] = 2;
  return kinds;
}();
U eval(const string &code, Pair p, U n, const B &row) {
  U stack[depth];
  int top = 0;
  for (unsigned char c : code) {
    if (arity[c] == 0)
      stack[top++] = atom(c, p, n, row);
    else if (arity[c] == 1)
      stack[top - 1] = op(c, stack[top - 1], 0);
    else {
      --top;
      stack[top - 1] = op(c, stack[top - 1], stack[top]);
    }
  }
  if (top != 1)
    throw logic_error("invalid expression");
  return stack[0];
}
struct List {
  U n;
  B ranks;
  B rowMeans() const {
    vector<U> sums(n);
    U i = 0;
    for (U a = 0; a < n; a++)
      for (U b = a + 1; b < n; b++, i++) {
        sums[a] += ranks[i];
        sums[b] += ranks[i];
      }
    auto [lo, hi] = minmax_element(sums.begin(), sums.end());
    B row(n);
    for (U a = 0; a < n; a++)
      row[a] = 255 * (sums[a] - *lo) / max(1u, *hi - *lo);
    return row;
  }
  vector<Pair> sample(U size, U seed) const {
    mt19937 gen(seed);
    vector<Pair> out(size);
    for (auto &p : out) {
      U a = gen() % n, b = gen() % (n - 1);
      b += b >= a;
      if (a > b)
        swap(a, b);
      p = {a, b, indexOf(a, b, n)};
    }
    return out;
  }
};
List readFile(const string &path) {
  ifstream f(path, ios::binary);
  B data(istreambuf_iterator<char>(f), {});
  if (data.size() < 10 || string(data.begin(), data.begin() + 4) != "SR01" ||
      data[8] != 16 || data[9] != 4)
    throw runtime_error("expected SR01");
  U n = 0;
  for (int j = 0; j < 4; ++j)
    n |= U(data[4 + j]) << (8 * j);
  if (n < 2 || n > 8192)
    throw runtime_error("unsupported entity count");
  U size = n * (n - 1) / 2;
  if (data.size() != 10 + (size + 1) / 2 || (size % 2 && data.back() > 15))
    throw runtime_error("invalid packing");
  B rank(size);
  for (U i = 0; i < size; i++)
    rank[i] = data[10 + i / 2] >> (4 * (i % 2)) & 15;
  return {n, move(rank)};
}

// Integer approximation to total conditional code length in millionths of a
// bit.
struct Score {
  vector<int64_t> terms;
  Score(U n) : terms(n + 1) {
    for (U i = 1; i <= n; i++)
      terms[i] = llround(1e6 * i * log2(i));
  }
  int64_t operator()(const Counts &c) const {
    int64_t cost = 0;
    for (const auto &hist : c) {
      U sum = 0;
      for (U x : hist) {
        sum += x;
        cost -= terms[x];
      }
      cost += terms[sum];
    }
    return cost;
  }
};
struct Node {
  string code;
  Trace value;
};
struct Result {
  string code;
  U count = 0;
  int64_t cost = INT64_MAX;
};
array<Result, 2> search(const List &list, const B &row,
                        const string &initial = "", char join = '+') {
  auto train = list.sample(sampleSize, 892), test = list.sample(32768, 397);
  Score training(train.size()), validation(test.size());
  bool repair = !initial.empty();
  vector<U> labels(train.size());
  for (U k = 0; k < train.size(); k++) {
    Pair p = train[k];
    U y = list.ranks[p.i];
    if (repair) {
      U guess = eval(initial, p, list.n, row);
      y = (join == '+' ? y - guess : y ^ guess) & 15;
    }
    labels[k] = y;
  }
  array<vector<Node>, depth + 1> levels;
  unordered_set<uint64_t> seen;
  array<Result, 2> best;
  int limit = repair ? min<int>(11, depth - 1 - int(initial.size())) : depth;
  for (int s = 1; s <= limit; s++) {
    auto &result = best[!repair && s > 5];
    vector<Node> &pool = levels[s];
    struct Item {
      int64_t score;
      string code;
    };
    vector<Item> candidates;
    auto offer = [&](const string &code, Trace &value) {
      ++result.count;
      uint64_t hash = 0;
      for (U v : value)
        hash = (hash ^ v) * 1099511628211ull;
      if (!seen.insert(hash).second)
        return;
      Counts hist{};
      int misses = 0;
      for (int j = 0; j < sampleSize; j++) {
        hist[value[j] & 15][labels[j]]++;
        misses += ((value[j] & 15) != labels[j]);
      }
      candidates.push_back({training(hist) + (repair ? misses : 0), code});
    };
    Trace buf;
    if (s == 1)
      for (char c : vars) {
        if (row.empty() && (c == 'x' || c == 'y'))
          continue;
        for (int j = 0; j < sampleSize; j++)
          buf[j] = atom(c, train[j], list.n, row);
        offer(string(1, c), buf);
      }
    for (auto &left : levels[s - 1])
      for (char c : unary) {
        for (int j = 0; j < sampleSize; j++)
          buf[j] = op(c, left.value[j], 0);
        offer(left.code + c, buf);
      }
    for (int t = 1; t < s - 1; t++)
      for (auto &left : levels[t])
        for (auto &right : levels[s - 1 - t])
          for (char c : binary) {
            if (c != '/' && c != '%' && left.code > right.code)
              continue;
            for (int j = 0; j < sampleSize; j++)
              buf[j] = op(c, left.value[j], right.value[j]);
            offer(left.code + right.code + c, buf);
          }
    auto less = [](auto &a, auto &b) {
      return a.score != b.score ? a.score < b.score : a.code < b.code;
    };
    partial_sort(candidates.begin(),
                 candidates.begin() + min<size_t>(candidates.size(), width),
                 candidates.end(), less);
    for (int k = 0; k < width && k < int(candidates.size()); k++) {
      auto &code = candidates[k].code;
      // Preserve all 32 bits for use by longer programs.
      pool.push_back({code, {}});
      auto &values = pool.back().value;
      for (int j = 0; j < sampleSize; j++)
        values[j] = eval(code, train[j], list.n, row);
      string finalCode = repair ? initial + code + join : code;
      Counts hist{};
      for (Pair p : test)
        hist[eval(finalCode, p, list.n, row) & 15][list.ranks[p.i]]++;
      auto cost = validation(hist);
      if (cost < result.cost) {
        result.cost = cost;
        result.code = finalCode;
      }
    }
  }
  return best;
}

// The two representations share a postfix expression and any row bytes it uses.
// The first uses a 16-entry modal table and sparse corrections, the second
// codes all answers given the expression with a byte-normalized rANS stream.
constexpr U scale = 1 << 14, lower = 1 << 23;
using Table = array<array<U, 17>, 16>;
void write(B &out, U value, int len) {
  while (len--) {
    out.push_back(value & 255);
    value >>= 8;
  }
}
U read(const B &in, size_t &pos, int len) {
  U value = 0;
  for (int i = 0; i < len; i++)
    value |= U(in.at(pos++)) << (8 * i);
  return value;
}
struct Data {
  B archive;
  U errors;
};
Data encode(const List &list, const B &row, const string &code) {
  U n = list.n;
  B out = {'B', 'E', 'A', 'M'};
  write(out, n, 2);
  out.push_back(code.size());
  out.push_back(0);
  out.insert(out.end(), code.begin(), code.end());
  if (code.find_first_of("xy") != string::npos)
    out.insert(out.end(), row.begin(), row.end());
  B classes(list.ranks.size());
  Counts hist{};
  U i = 0;
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++, i++) {
      U c = eval(code, {a, b, i}, n, row) & 15;
      classes[i] = c;
      hist[c][list.ranks[i]]++;
    }
  Table table{};
  array<U, 16> modal{};
  U errors = 0;
  for (int c = 0; c < 16; c++) {
    auto &h = hist[c];
    U sum = accumulate(h.begin(), h.end(), 0u);
    modal[c] = max_element(h.begin(), h.end()) - h.begin();
    errors += sum - h[modal[c]];
    for (int j = 0; j <= 16; j++)
      table[c][j] =
          sum ? j + uint64_t(accumulate(h.begin(), h.begin() + j, 0u)) *
                        (scale - 16) / sum
              : j * (scale / 16);
  }
  B sparse;
  if (8 + 4 * errors < 480 + 4 + list.ranks.size()) {
    sparse = out;
    for (int k = 0; k < 16; k += 2)
      sparse.push_back(modal[k] + 16 * modal[k + 1]);
    for (U k = 0; k < classes.size(); k++)
      if (list.ranks[k] != modal[classes[k]])
        write(sparse, k * 16 + list.ranks[k], 4);
  }
  out[7] = 1;
  for (auto &h : table)
    for (int j = 1; j < 16; j++)
      write(out, h[j], 2);
  U state = lower;
  for (size_t k = classes.size(); k-- > 0;) {
    auto &h = table[classes[k]];
    U y = list.ranks[k], start = h[y], length = h[y + 1] - start;
    while (state >= ((lower / scale) << 8) * length) {
      out.push_back(state & 255);
      state >>= 8;
    }
    state = (state / length) * scale + start + state % length;
  }
  write(out, state, 4);
  if (!sparse.empty() && sparse.size() < out.size())
    out = move(sparse);
  return {move(out), errors};
}
// Only reads archives produced by encode here.
List decode(const B &in) {
  size_t pos = 4;
  U n = read(in, pos, 2), tokens = read(in, pos, 1), dense = read(in, pos, 1);
  string code(in.begin() + pos, in.begin() + pos + tokens);
  pos += tokens;
  B row;
  if (code.find_first_of("xy") != string::npos) {
    row.assign(in.begin() + pos, in.begin() + pos + n);
    pos += n;
  }
  B result(n * (n - 1) / 2);
  U i = 0;
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++, i++)
      result[i] = eval(code, {a, b, i}, n, row) & 15;
  if (dense == 0) {
    for (auto &v : result)
      v = (in[pos + v / 2] >> (4 * (v % 2))) & 15;
    pos += 8;
    while (pos < in.size()) {
      U entry = read(in, pos, 4);
      result.at(entry / 16) = entry % 16;
    }
  } else {
    Table table{};
    for (auto &h : table) {
      for (int j = 1; j < 16; j++)
        h[j] = read(in, pos, 2);
      h[16] = scale;
    }
    size_t tail = in.size() - 4, last = tail;
    U state = read(in, last, 4);
    for (auto &v : result) {
      auto &h = table[v];
      U rem = state % scale, y = 0;
      while (h[y + 1] <= rem)
        y++;
      v = y;
      state = (state / scale) * (h[y + 1] - h[y]) + rem - h[y];
      while (state < lower)
        state = (state << 8) + in.at(--tail);
    }
    if (state != lower || pos != tail)
      throw logic_error("rANS state mismatch");
  }
  return {n, move(result)};
}
void study(const string &name, const List &list, bool words = false) {
  auto check = [&](string method, const B &row, Result r) {
    auto [archive, errors] = encode(list, row, r.code);
    List result = decode(archive);
    if (result.n != list.n || result.ranks != list.ranks)
      throw logic_error("round trip failed");
    cout << name << ',' << method << ',' << r.count << ',' << r.code << ','
         << r.code.size() << ',' << errors << ','
         << (archive[7] ? "dense" : "sparse") << ',' << archive.size() << ','
         << 10 + (list.ranks.size() + 1) / 2 << endl;
  };
  check("global", {}, {"1"});
  auto raw = search(list, {});
  check("ids-short", {}, raw[0]);
  if (!raw[1].code.empty())
    check("ids-long", {}, raw[1]);
  // Can a second arithmetic rule predict the mistakes of the short winner?
  auto plus = search(list, {}, raw[0].code, '+')[0];
  auto flip = search(list, {}, raw[0].code, '^')[0];
  auto combined = plus.cost <= flip.cost ? plus : flip;
  combined.count = plus.count + flip.count;
  check("ids-repair", {}, combined);
  if (words) {
    B row = list.rowMeans();
    check("means-sum", row, {"xy+h"});
    auto means = search(list, row);
    check("means-short", row, means[0]);
    if (!means[1].code.empty())
      check("means-long", row, means[1]);
  }
}
// Control: generate another list by applying the same permutation to each
// axis of the symmetric rank table. This list itself is the new target.
List permute(List input) {
  vector<U> order(input.n);
  iota(order.begin(), order.end(), 0u);
  shuffle(order.begin(), order.end(), mt19937(602));
  List result{input.n, {}};
  result.ranks.reserve(input.ranks.size());
  for (U a = 0; a < input.n; ++a)
    for (U b = a + 1; b < input.n; ++b) {
      auto [x, y] = minmax(order[a], order[b]);
      result.ranks.push_back(input.ranks[indexOf(x, y, input.n)]);
    }
  return result;
}
int main(int argc, char **argv) {
  cout << "list,method,tried,postfix,tokens,modal_errors,layout,bytes,packed"
       << endl;
  if (argc == 4 && string_view(argv[1]) == "--permute") {
    study("graph", permute(readFile(argv[2])), true);
    study("vectors", permute(readFile(argv[3])), true);
    return 0;
  }
  if (argc >= 3 && string_view(argv[1]) == "--files") {
    for (int i = 2; i < argc; ++i)
      study(argv[i], readFile(argv[i]), true);
    return 0;
  }
  auto synthetic = [](string name, auto rule) {
    List list{1024, {}};
    for (U a = 0; a < list.n; a++)
      for (U b = a + 1; b < list.n; b++)
        list.ranks.push_back(rule(a, b) & 15);
    study(name, list);
  };
  synthetic("shifted",
            [](U a, U b) { return popcount(a / 4) + popcount(b / 4); });
  synthetic("offset", [](U a, U b) { return popcount(a ^ b) + (b - a) / 128; });
  synthetic("mixed",
            [](U a, U b) { return ((a / 16 + b / 16) ^ (a / 2 % 2)); });
  synthetic("carry", [](U a, U b) { return (b - a) / 64 + popcount(a) % 4; });
  if (argc == 3) {
    study("graph", readFile(argv[1]), true);
    study("vectors", readFile(argv[2]), true);
  } else if (argc != 1)
    throw runtime_error("supply both word lists or neither");
}
