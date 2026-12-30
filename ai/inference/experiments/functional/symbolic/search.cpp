// Bounded bottom-up synthesis from SR01 four-bit ranks. The evaluator only
// executes bytecodes emitted here. Every emitted representation is replayed.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <map>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

using U = uint32_t;
using Bytes = std::vector<uint8_t>;
constexpr int sample = 256, budget = 5, keep = 8;
using Trace = std::array<U, sample>;
using Candidate = std::pair<U, std::string>;

U word(const Bytes &v, size_t i) {
  return U(v[i]) | U(v[i + 1]) << 8 | U(v[i + 2]) << 16 | U(v[i + 3]) << 24;
}
void append(Bytes &v, U x) {
  for (int i = 0; i < 4; i++)
    v.push_back(x >> (8 * i));
}
U index_of(U n, U a, U b) { return a * (2 * n - a - 1) / 2 + b - a - 1; }
U rank_at(const Bytes &v, U i) { return v[10 + i / 2] >> (4 * (i % 2)) & 15; }

struct Input {
  U n, a, b, i;
};
U atom(char op, Input p) {
  switch (op) {
  case 'a':
    return p.a;
  case 'b':
    return p.b;
  case 'i':
    return p.i;
  case 'n':
    return p.n;
  case 'F':
    return 15;
  case 'H':
    return 64;
  case 'G':
    return 16;
  default:
    return op - '0';
  }
}
U apply_op(char op, U x, U y) {
  switch (op) {
  case 'p':
    return std::popcount(x);
  case 'l':
    return std::bit_width(x);
  case '+':
    return x + y;
  case '*':
    return x * y;
  case '^':
    return x ^ y;
  case '-':
    return std::max(x, y) - std::min(x, y);
  case '/':
    return y ? x / y : 0;
  case '%':
    return y ? x % y : 0;
  default:
    throw std::logic_error("bad operator");
  }
}
U eval(const std::string &code, Input p) {
  U stack[budget];
  int top = 0;
  for (char c : code) {
    if (c == 'p' || c == 'l')
      stack[top - 1] = apply_op(c, stack[top - 1], 0);
    else if (std::string_view("abi01248FGHn").find(c) != std::string_view::npos)
      stack[top++] = atom(c, p);
    else {
      --top;
      stack[top - 1] = apply_op(c, stack[top - 1], stack[top]);
    }
  }
  if (top != 1)
    throw std::logic_error("invalid bytecode");
  return stack[0] & 15;
}

// Keep the first expression for every intermediate trace. At the output,
// score by actual sampled disagreement, with shorter programs breaking ties.
std::vector<Candidate> shortlist(const Bytes &src, U n, U &tried) {
  std::mt19937 random(892);
  std::array<Input, sample> inputs;
  for (auto &p : inputs) {
    U a = random() % n, b = random() % (n - 1);
    b += b >= a;
    if (a > b)
      std::swap(a, b);
    p = {n, a, b, index_of(n, a, b)};
  }
  std::map<Trace, std::string> bank;
  std::array<std::vector<decltype(bank)::const_iterator>, budget + 1> by_length;
  std::map<Trace, Candidate> outputs;
  auto add = [&](const std::string &code, Trace trace) {
    ++tried;
    if (code.size() < budget) {
      auto [it, fresh] = bank.emplace(trace, code);
      if (!fresh)
        return;
      by_length[code.size()].push_back(it);
    }
    U errors = 0;
    for (int i = 0; i < sample; i++) {
      if ((trace[i] & 15) != eval(code, inputs[i]))
        throw std::logic_error("search and evaluator differ");
      trace[i] &= 15;
      errors += trace[i] != rank_at(src, inputs[i].i);
    }
    outputs.try_emplace(trace, errors, code);
  };
  for (char c : std::string("abi01248FGHn")) {
    Trace t;
    for (int i = 0; i < sample; i++)
      t[i] = atom(c, inputs[i]);
    add(std::string(1, c), t);
  }
  for (int k = 2; k <= budget; k++) {
    for (auto x : by_length[k - 1]) {
      for (char c : std::string("pl")) {
        Trace t;
        for (int i = 0; i < sample; i++)
          t[i] = apply_op(c, x->first[i], 0);
        add(x->second + c, t);
      }
    }
    for (int j = 1; j < k - 1; j++) {
      for (auto x : by_length[j]) {
        for (auto y : by_length[k - 1 - j]) {
          for (char c : std::string("+*^-/%")) {
            if (c != '/' && c != '%' && x->second > y->second)
              continue;
            Trace t;
            for (int i = 0; i < sample; i++)
              t[i] = apply_op(c, x->first[i], y->first[i]);
            add(x->second + y->second + c, t);
          }
        }
      }
    }
  }
  std::vector<Candidate> selected;
  for (auto &[trace, p] : outputs)
    selected.push_back(p);
  std::partial_sort(selected.begin(), selected.begin() + keep, selected.end(),
                    [](auto &x, auto &y) {
                      if (x.first == y.first &&
                          x.second.size() != y.second.size())
                        return x.second.size() < y.second.size();
                      return x < y;
                    });
  selected.resize(keep);
  return selected;
}

Bytes encode(const Bytes &src, U n, const std::string &code) {
  Bytes out = {'S', 'F', '0', '1'};
  append(out, n);
  out.push_back(code.size());
  out.insert(out.end(), code.begin(), code.end());
  U i = 0;
  for (U a = 0; a < n; a++) {
    for (U b = a + 1; b < n; b++, i++) {
      U target = rank_at(src, i);
      if (eval(code, {n, a, b, i}) != target)
        append(out, (i << 4) | target);
    }
  }
  return out;
}

// A complete binary cube has d unit neighbors at the origin. The coordinate
// for one neighbor is set exactly when that neighbor is closer than the origin.
U vertex(const Bytes &out, U bits, U x) {
  U shift = bits * x, offset = 8 + shift / 8;
  U window = out[offset];
  if (shift % 8 + bits > 8)
    window |= U(out[offset + 1]) << 8;
  if (shift % 8 + bits > 16)
    window |= U(out[offset + 2]) << 16;
  return (window >> (shift % 8)) & ((1u << bits) - 1);
}
Bytes cube(const Bytes &src, U n) {
  if (!std::has_single_bit(n))
    return {};
  U bits = std::bit_width(n) - 1;
  auto dist = [&](U a, U b) -> U {
    if (a == b)
      return 0;
    if (a > b)
      std::swap(a, b);
    return rank_at(src, index_of(n, a, b));
  };
  std::vector<U> basis;
  for (U i = 1; i < n; i++)
    if (dist(0, i) == 1)
      basis.push_back(i);
  if (basis.size() != bits)
    return {};
  Bytes out = {'S', 'H', '0', '1'};
  append(out, n);
  out.resize(8 + n * bits / 8);
  for (U i = 0; i < n; i++)
    for (U j = 0; j < bits; j++) {
      U h = i * bits + j;
      if (dist(i, basis[j]) < dist(i, 0))
        out[8 + h / 8] |= 1u << (h % 8);
    }
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++)
      if (U(std::popcount(vertex(out, bits, a) ^ vertex(out, bits, b))) !=
          dist(a, b))
        return {};
  return out;
}

// If errors begin at zero and repeat with constant spacing and additive
// change, the whole exception list can itself be replaced by a short rule.
Bytes regular(const Bytes &best, U n) {
  size_t first = 9 + best[8];
  if (best.size() < first + 8 || word(best, first) >> 4 != 0)
    return {};
  U step = word(best, first + 4) >> 4;
  if ((best.size() - first) / 4 != (n * (n - 1) / 2 + step - 1) / step)
    return {};
  Bytes out(best.begin(), best.begin() + first);
  out[1] = 'P';
  std::string code(best.begin() + 9, best.begin() + first);
  U delta = (word(best, first) - eval(code, {n, 0, 1, 0})) & 15;
  U a = 0;
  for (size_t p = first; p < best.size(); p += 4) {
    U i = word(best, p) >> 4;
    if (i != (p - first) / 4 * step)
      return {};
    while (a + 1 < n - 1 && index_of(n, a + 1, a + 2) <= i)
      ++a;
    U b = a + 1 + i - index_of(n, a, a + 1);
    if (((word(best, p) - eval(code, {n, a, b, i})) & 15) != delta)
      return {};
  }
  append(out, step);
  out.push_back(delta);
  return out;
}

void verify(const Bytes &out, const Bytes &src, U n) {
  if (out[1] == 'R') {
    if (src != out)
      throw std::logic_error("literal mismatch");
    return;
  }
  if (word(out, 4) != n)
    throw std::logic_error("length mismatch");
  size_t pos = 9 + out[8];
  std::string code(out.begin() + 9, out.begin() + pos);
  U step = 0, delta = 0;
  if (out[1] == 'P') {
    step = word(out, pos);
    delta = out[pos + 4];
    pos += 5;
  }
  U i = 0;
  for (U a = 0; a < n; a++)
    for (U b = a + 1; b < n; b++, i++) {
      U result = eval(code, {n, a, b, i});
      if (step && i % step == 0)
        result = (result + delta) & 15;
      if (pos < out.size() && word(out, pos) >> 4 == i) {
        result = word(out, pos) & 15;
        pos += 4;
      }
      if (result != rank_at(src, i))
        throw std::logic_error("rank mismatch");
    }
  if (pos != out.size())
    throw std::logic_error("trailing data");
}

void solve(const std::string &label, const Bytes &src) {
  if (src.size() < 10 || std::string(src.begin(), src.begin() + 4) != "SR01" ||
      src[8] != 16 || src[9] != 4)
    throw std::runtime_error("expected SR01 cap 16");
  U n = word(src, 4);
  if (n < 32 || n > 23000 || src.size() != 10 + (n * (n - 1) / 2 + 1) / 2)
    throw std::runtime_error("size out of range");
  U tried = 0, errors = 0;
  auto selected = shortlist(src, n, tried);
  Bytes best;
  std::string expression;
  for (auto &[sample_errors, code] : selected) {
    Bytes current = encode(src, n, code);
    if (best.empty() || current.size() < best.size()) {
      expression = code;
      best = std::move(current);
      errors = sample_errors;
    }
  }
  verify(best, src, n);
  auto &winner = src.size() < best.size() ? src : best;
  verify(winner, src, n);
  Bytes coordinates = cube(src, n);
  size_t encoded = coordinates.empty()
                       ? winner.size()
                       : std::min(winner.size(), coordinates.size());
  auto periodic = regular(best, n);
  if (!periodic.empty()) {
    verify(periodic, src, n);
    encoded = std::min(encoded, periodic.size());
  }
  if (label == "perturbed" && periodic.empty())
    throw std::logic_error("missed regular errors");
  if (label == "shuffled" && coordinates.empty())
    throw std::logic_error("missed permuted cube");
  if ((label == "hamming" || label == "period" || label == "block") &&
      best.size() != 9 + expression.size())
    throw std::logic_error("missed exact formula");
  std::cout << label << ',' << n << ',' << tried << ',' << expression << ','
            << errors << ',' << (best.size() - 9 - expression.size()) / 4 << ','
            << best.size() << ',' << src.size() << ',' << coordinates.size()
            << ',' << periodic.size() << ',' << encoded << '\n'
            << std::flush;
}

int main(int argc, char **argv) {
  std::cout << "case,n,enumerated,expression,sample_errors,errors,formula_"
               "bytes,literal_bytes,cube_bytes,periodic_bytes,selected_bytes\n";
  constexpr U n = 1024;
  std::mt19937 rng(2421), noise(3195);
  std::array<U, n> permutation;
  std::iota(permutation.begin(), permutation.end(), 0u);
  std::mt19937 shuffle(101);
  for (U k = n; k > 1; --k)
    std::swap(permutation[k - 1], permutation[shuffle() % k]);
  for (std::string name : {"period", "hamming", "perturbed", "noise",
                           "shuffled", "block", "random"}) {
    Bytes data = {'S', 'R', '0', '1'};
    append(data, n);
    data.insert(data.end(), {16, 4});
    for (U a = 0; a < n; a++)
      for (U b = a + 1; b < n; b++) {
        U i = index_of(n, a, b);
        U v = std::popcount(a ^ b);
        if (name == "shuffled")
          v = std::popcount(permutation[a] ^ permutation[b]);
        if (name == "period")
          v = (i * i + i) % 16;
        if ((name == "perturbed" && i % 100 == 0) ||
            (name == "noise" && noise() % 100 == 0))
          v = (v + 1) % 16;
        if (name == "block")
          v = (b - a) / 64;
        if (name == "random")
          v = rng() % 16;
        if (i % 2 == 0)
          data.push_back(v);
        else
          data.back() |= v << 4;
      }
    solve(name, data);
  }
  for (int i = 1; i < argc; i++) {
    std::ifstream input(argv[i], std::ios::binary);
    Bytes data(std::istreambuf_iterator<char>{input}, {});
    solve(argv[i], data);
  }
}
