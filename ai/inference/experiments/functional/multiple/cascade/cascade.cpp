// Input: SR01, 16 ranks, one archive experiment per input. Self-check all
// selected layouts.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
#include <zstd.h>
using namespace std;
using U = uint32_t;
using B = vector<uint8_t>;
using Count = array<U, 16>;
void check(bool ok) {
  if (!ok)
    throw runtime_error("invalid data or failed replay");
}
void put(B &b, U value) {
  for (int k = 0; k < 4; k++)
    b.push_back(value >> (8 * k));
}
U read(const B &b, size_t &p) {
  U v = 0;
  for (int k = 0; k < 4; k++)
    v |= U(b.at(p++)) << (8 * k);
  return v;
}
void cat(B &b, const B &x) { b.insert(b.end(), x.begin(), x.end()); }
B pack(const B &x, int bits) {
  U per = 8 / bits;
  B y((x.size() + per - 1) / per);
  for (U i = 0; i < x.size(); i++)
    y[i / per] |= x[i] << (bits * (i % per));
  return y;
}
B unpack(const B &y, U n, int bits) {
  U per = 8 / bits;
  check(y.size() == (n + per - 1) / per);
  B x(n);
  for (U i = 0; i < n; i++)
    x[i] = y[i / per] >> (bits * (i % per)) & ((1 << bits) - 1);
  return x;
}
B store(const B &y) {
  B z(ZSTD_compressBound(y.size()));
  auto size = ZSTD_compress(z.data(), z.size(), y.data(), y.size(), 1);
  check(!ZSTD_isError(size));
  z.resize(size);
  B out;
  put(out, min(y.size(), size) * 2 + (size < y.size()));
  cat(out, size < y.size() ? z : y);
  return out;
}
B restore(const B &in, size_t &p) {
  U tag = read(in, p), bytes = tag / 2;
  check(p + bytes <= in.size());
  auto data = in.data() + p;
  p += bytes;
  if (!(tag & 1))
    return B(data, data + bytes);
  B out(ZSTD_getFrameContentSize(data, bytes));
  check(ZSTD_decompress(out.data(), out.size(), data, bytes) == out.size());
  return out;
}
struct Data {
  U n;
  B v;
  U index(U a, U b) const { return a * (2 * n - 1 - a) / 2 + b - a - 1; }
};
Data load(const string &path) {
  ifstream f(path, ios::binary);
  B s(istreambuf_iterator<char>(f), {});
  check(s.size() >= 10 && string(s.begin(), s.begin() + 4) == "SR01" &&
        s[8] == 16 && s[9] == 4);
  size_t p = 4;
  U n = read(s, p);
  check(n >= 32 && n <= 8192);
  return {n, unpack(B(s.begin() + 10, s.end()), n * (n - 1) / 2, 4)};
}
struct Point {
  U a, b, i;
};
template <class Op> void each(U n, Op op) {
  U i = 0;
  for (U a = 0; a + 1 < n; a++)
    for (U b = a + 1; b < n; b++, i++)
      op(Point{a, b, i});
}
// Integer features of the pair.
U feature(U k, Point p) {
  auto [a, b, i] = p;
  switch (k) {
  case 0:
    return 0;
  case 1:
    return a;
  case 2:
    return b;
  case 3:
    return i;
  case 4:
    return a + b;
  case 5:
    return b - a;
  case 6:
    return a * b;
  case 7:
    return a ^ b;
  case 8:
    return popcount(a ^ b);
  case 9:
    return popcount(a) + popcount(b);
  case 10:
    return bit_width(a ^ b);
  case 11:
    return bit_width(b - a);
  case 12:
    return b * b - a * a;
  case 13:
    return i * i;
  case 14:
    return (a & 31) * 32 + (b & 31);
  case 15:
    return (a & 15) * 16 + (b & 15);
  default:
    throw logic_error("feature");
  }
}
B averages(const Data &d) {
  vector<U> sums(d.n);
  each(d.n, [&](Point p) {
    sums[p.a] += d.v[p.i];
    sums[p.b] += d.v[p.i];
  });
  auto [lo, hi] = minmax_element(sums.begin(), sums.end());
  B t;
  for (U x : sums)
    t.push_back(15 * (x - *lo) / max(1u, *hi - *lo));
  return t;
}
// kinds: affine, 16/32-period residue grid, or rounded-mean labels.
struct Formula {
  U kind = 0, term = 0, mul = 0, offset = 0, shift = 0;
  B lut, labels;
  U operator()(Point p) const {
    if (kind == 2)
      return lut[16 * labels[p.a] + labels[p.b]];
    U x = feature(term, p);
    return kind == 1 ? lut[x] : (((x >> shift) * mul + offset) & 15);
  }
  string name() const {
    if (kind == 2)
      return "means";
    if (kind == 1)
      return "grid" + to_string(term);
    return to_string(mul) + "x" + to_string(term) + "s" + to_string(shift) +
           "+" + to_string(offset);
  }
  B bytes() const {
    B b{uint8_t(kind), uint8_t(term), uint8_t(mul), uint8_t(offset),
        uint8_t(shift)};
    cat(b, pack(lut, 4));
    cat(b, pack(labels, 4));
    return b;
  }
  static Formula from(const B &s, size_t &p, U n) {
    Formula f;
    f.kind = s.at(p++);
    f.term = s.at(p++);
    f.mul = s.at(p++);
    f.offset = s.at(p++);
    f.shift = s.at(p++);
    auto array = [&](U cnt) {
      U len = (cnt + 1) / 2;
      check(p + len <= s.size());
      p += len;
      return unpack(B(s.begin() + p - len, s.begin() + p), cnt, 4);
    };
    if (f.kind)
      f.lut = array(f.term == 14 ? 1024 : 256);
    if (f.kind == 2)
      f.labels = array(n);
    return f;
  }
};
U mode(const Count &c) { return max_element(c.begin(), c.end()) - c.begin(); }
Formula learn(const Data &d, const B &guess, U pending, const B &labels) {
  vector<Point> sample;
  mt19937 rng(8461 + pending);
  // Reservoir sample of the remaining errors, including all of them if small.
  U seen = 0;
  each(d.n, [&](Point p) {
    if (guess[p.i] == d.v[p.i])
      return;
    if (++seen <= 8192)
      sample.push_back(p);
    else if (U j = rng() % seen; j < 8192)
      sample[j] = p;
  });
  check(seen == pending);
  Formula best;
  double score = -1e12;
  auto use = [&](const Formula &f, U hits) {
    double benefit =
        double(hits) * pending / sample.size() - 2.0 * f.bytes().size();
    if (benefit > score) {
      best = f;
      score = benefit;
    }
  };
  for (U k = 0; k < 14; ++k) {
    for (U shift = 0; shift <= (k >= 1 && k <= 7 ? 8u : 0u); shift++) {
      array<Count, 16> h{};
      for (Point p : sample)
        h[(feature(k, p) >> shift) & 15][d.v[p.i]]++;
      for (U mul = k ? 1 : 0; mul <= (k ? 15u : 0u); ++mul) {
        Count c{};
        for (U x = 0; x < 16; x++)
          for (U y = 0; y < 16; y++)
            c[(y - mul * x) & 15] += h[x][y];
        Formula f;
        f.term = k;
        f.mul = mul;
        f.shift = shift;
        f.offset = mode(c);
        use(f, c[f.offset]);
      }
    }
  }
  // Fit flexible tables on one half of the sample, score on the other.
  for (U k : {14u, 15u, 16u}) {
    Formula f;
    f.kind = k == 16 ? 2 : 1;
    f.term = k;
    f.lut.resize(k == 14 ? 1024 : 256);
    if (k == 16)
      f.labels = labels;
    auto slot = [&](Point p) {
      return k == 16 ? 16 * labels[p.a] + labels[p.b] : feature(k, p);
    };
    vector<Count> stats(f.lut.size());
    for (U j = 0; j < sample.size(); j += 2)
      stats[slot(sample[j])][d.v[sample[j].i]]++;
    for (U j = 0; j < stats.size(); j++)
      f.lut[j] = mode(stats[j]);
    U hits = 0;
    for (U j = 1; j < sample.size(); j += 2)
      hits += f(sample[j]) == d.v[sample[j].i];
    if (double(2 * hits) * pending / sample.size() > score + 0.01 * pending)
      use(f, 2 * hits);
  }
  if (best.kind) {
    vector<Count> stats(best.lut.size());
    each(d.n, [&](Point p) {
      if (guess[p.i] != d.v[p.i])
        stats[best.kind == 2 ? 16 * labels[p.a] + labels[p.b]
                             : feature(best.term, p)][d.v[p.i]]++;
    });
    for (U j = 0; j < stats.size(); j++)
      best.lut[j] = mode(stats[j]);
  }
  return best;
}
B predict(U n, const Formula &f) {
  B v(n * (n - 1) / 2);
  each(n, [&](Point p) { v[p.i] = f(p); });
  return v;
}
// A learned Boolean selector uses one address residue. Equal outputs are free
// choices.
B selector(const Data &d, const B &current, const B &next, bool wild,
           const B *late = nullptr) {
  U size = d.v.size();
  B actual(size);
  for (U i = 0; i < size; i++)
    actual[i] = current[i] != d.v[i] && next[i] == d.v[i];
  auto optional = [&](U i) {
    return wild && (current[i] == next[i] || (late && (*late)[i]));
  };
  auto encode = [&](const B &mask, U term, U period, const B &pattern) {
    B b;
    b.reserve(16);
    b.push_back(term);
    b.push_back(period);
    cat(b, pack(pattern, 1));
    if (find(mask.begin(), mask.end(), 1) == mask.end())
      put(b, 0);
    else
      cat(b, store(pack(mask, 1)));
    return b;
  };
  B best = encode(actual, 0, 0, {});
  if (wild) {
    B filled = actual;
    for (U i = 1; i < size; i++)
      if (optional(i))
        filled[i] = filled[i - 1];
    B b = encode(filled, 0, 0, {});
    if (b.size() < best.size())
      best = move(b);
  }
  mt19937 rng(1349);
  vector<Point> pts;
  for (U j = 0; j < 8192; j++) {
    U a = rng() % d.n, b = rng() % (d.n - 1);
    b += b >= a;
    if (a > b)
      swap(a, b);
    pts.push_back({a, b, d.index(a, b)});
  }
  int minErrors = 8192;
  U key = 0, period = 0;
  B bits;
  for (U term = 1; term <= 9; term++)
    for (U mod = 2; mod <= 64; mod++) {
      array<array<int, 2>, 64> hist{};
      for (auto p : pts)
        if (!optional(p.i))
          hist[feature(term, p) % mod][actual[p.i]]++;
      int cost = mod / 8;
      B pattern(mod);
      for (U j = 0; j < mod; j++) {
        pattern[j] = hist[j][1] > hist[j][0];
        cost += min(hist[j][0], hist[j][1]);
      }
      if (cost < minErrors) {
        minErrors = cost;
        key = term;
        period = mod;
        bits = pattern;
      }
    }
  if (count(bits.begin(), bits.end(), 1) > 0) {
    each(d.n, [&](Point p) {
      actual[p.i] =
          optional(p.i) ? 0 : actual[p.i] ^ bits[feature(key, p) % period];
    });
    B b = encode(actual, key, period, bits);
    if (b.size() < best.size())
      best = move(b);
  }
  return best;
}
B tail(const B &v, const B &guess, U &missing) {
  B errors, mask(v.size()), diff(v.size());
  for (U i = 0; i < v.size(); i++) {
    if ((diff[i] = (v[i] - guess[i]) & 15)) {
      errors.push_back(v[i]);
      mask[i] = 1;
    }
  }
  missing = errors.size();
  if (!missing)
    return {0};
  B dense{1};
  cat(dense, store(pack(diff, 4)));
  B sparse{2};
  cat(sparse, store(pack(mask, 1)));
  cat(sparse, store(pack(errors, 4)));
  return dense.size() < sparse.size() ? dense : sparse;
}
struct Size {
  U formulas = 0, masks = 0, tail = 0, errors = 0;
};
struct Archive {
  B code;
  Size stats;
  string names;
  void save(const B &body, const B &end, Size st, string rule) {
    if (!code.empty() && code.size() <= body.size() + end.size())
      return;
    code = body;
    cat(code, end);
    stats = st;
    names = rule;
  }
};

B readMask(const B &s, size_t &p, U n) {
  U m = n * (n - 1) / 2;
  B chosen(m);
  U term = s.at(p++), period = s.at(p++);
  size_t len = (period + 7) / 8;
  check(p + len <= s.size());
  B bits = unpack(B(s.begin() + p, s.begin() + p + len), period, 1);
  p += len;
  B toggle(m);
  if (s.at(p) || s.at(p + 1) || s.at(p + 2) || s.at(p + 3))
    toggle = unpack(restore(s, p), m, 1);
  else
    p += 4;
  each(n, [&](Point t) {
    if (toggle[t.i] ^ (period ? bits[feature(term, t) % period] : 0))
      chosen[t.i] = 1;
  });
  return chosen;
}
// Earlier switches can do anything at entries already replaced farther
// downstream.
B backward(const Data &d, B header, const vector<B> &predictions,
           const vector<B> &descriptors) {
  U depth = predictions.size();
  header[8] = depth;
  B late(d.v.size());
  vector<B> masks(depth);
  B first(d.v.size(), depth);
  for (U j = depth; j-- > 0;)
    for (U i = 0; i < d.v.size(); i++)
      if (predictions[j][i] == d.v[i])
        first[i] = j;
  for (U j = depth - 1; j > 0; j--) {
    B earlier = predictions[0];
    for (U i = 0; i < d.v.size(); i++)
      if (first[i] < j)
        earlier[i] = d.v[i];
    masks[j] = selector(d, earlier, predictions[j], true, &late);
    size_t p = 0;
    auto chosen = readMask(masks[j], p, d.n);
    for (U i = 0; i < chosen.size(); i++)
      late[i] |= chosen[i];
  }
  for (U j = 0; j < depth; j++) {
    cat(header, descriptors[j]);
    cat(header, masks[j]);
  }
  return header;
}
void verify(const Data &d, const B &s) {
  size_t p = 0;
  check(s.size() > 7 && s[p++] == 'C' && s[p++] == 'S' && s[p++] == '0' &&
        s[p++] == '1');
  U n = read(s, p), steps = s.at(p++), m = n * (n - 1) / 2;
  check(n == d.n);
  auto block = [&](U count, int bits) {
    if (!s.at(p) && !s.at(p + 1) && !s.at(p + 2) && !s.at(p + 3)) {
      p += 4;
      return B(count);
    }
    return unpack(restore(s, p), count, bits);
  };
  B guess(m);
  for (U j = 0; j < steps; j++) {
    B next = predict(n, Formula::from(s, p, n));
    if (j == 0) {
      guess = move(next);
      continue;
    }
    auto chosen = readMask(s, p, n);
    for (U i = 0; i < m; i++)
      if (chosen[i])
        guess[i] = next[i];
  }
  U type = s.at(p++);
  if (type == 1) {
    B diff = block(m, 4);
    for (U i = 0; i < m; i++)
      guess[i] = (guess[i] + diff[i]) & 15;
  } else if (type == 2) {
    B mask = block(m, 1), errors = block(count(mask.begin(), mask.end(), 1), 4);
    U j = 0;
    for (U i = 0; i < m; i++)
      if (mask[i])
        guess[i] = errors.at(j++);
  } else
    check(type == 0);
  check(p == s.size() && guess == d.v);
}
void study(const string &name, const Data &d) {
  B header;
  header.reserve(9);
  for (char c : string("CS01"))
    header.push_back(c);
  put(header, d.n);
  header.push_back(0);
  auto plain = pack(d.v, 4);
  Archive raw;
  B body{1};
  cat(body, store(plain));
  raw.save(header, body, {0, 0, U(body.size()), U(d.v.size())}, "direct");
  verify(d, raw.code);
  Archive single = raw, strict = raw, wild = raw;
  auto labels = averages(d);
  Size stat;
  U pending = d.v.size();
  B current(pending, 255), prefix = header, base = header;
  string rules;
  vector<B> predictions, descriptors;
  for (U depth = 1; depth <= 5 && pending >= 16; depth++) {
    auto f = learn(d, current, pending, labels);
    B candidate = predict(d.n, f);
    B desc = f.bytes(), shead = header;
    predictions.push_back(candidate);
    descriptors.push_back(desc);
    shead.back() = 1;
    cat(shead, desc);
    U count;
    B solo = tail(d.v, candidate, count);
    single.save(shead, solo, {U(desc.size()), 0, U(solo.size()), count},
                f.name());
    prefix[8] = base[8] = depth;
    cat(prefix, desc);
    cat(base, desc);
    rules += (depth == 1 ? "" : "|") + f.name();
    stat.formulas += desc.size();
    if (depth == 1) {
      pending = count;
      current = move(candidate);
      stat.tail = solo.size();
      stat.errors = count;
      wild.save(prefix, solo, stat, rules);
      strict.save(base, solo, stat, rules);
      continue;
    }
    B hard = selector(d, current, candidate, false);
    B soft = selector(d, current, candidate, true);
    cat(base, hard);
    cat(prefix, soft.size() < hard.size() ? soft : hard);
    for (U k = 0; k < current.size(); k++)
      if (candidate[k] == d.v[k])
        current[k] = candidate[k];
    U previous = pending;
    B correction = tail(d.v, current, pending);
    stat.tail = correction.size();
    stat.errors = pending;
    stat.masks = base.size() - header.size() - stat.formulas;
    strict.save(base, correction, stat, rules);
    stat.masks = prefix.size() - header.size() - stat.formulas;
    wild.save(prefix, correction, stat, rules);
    if (depth >= 3 &&
        (pending < d.v.size() / 10 ||
         prefix.size() + correction.size() < single.code.size())) {
      auto other = backward(d, header, predictions, descriptors);
      stat.masks = other.size() - header.size() - stat.formulas;
      wild.save(other, correction, stat, rules);
    }
    if (previous == pending)
      break;
  }
  verify(d, single.code);
  verify(d, strict.code);
  verify(d, wild.code);
  if (single.code.size() <= strict.code.size())
    strict = single;
  if (single.code.size() <= wild.code.size())
    wild = single;
  check(9 + wild.stats.formulas + wild.stats.masks + wild.stats.tail ==
        wild.code.size());
  if (plain.size() + 10 <= wild.code.size()) {
    check(unpack(plain, d.v.size(), 4) == d.v);
    cout << name << ',' << d.n << ',' << plain.size() + 10;
    for (int k = 0; k < 4; k++)
      cout << ',' << plain.size() + 10;
    cout << ",0,0,0," << plain.size() << ',' << d.v.size() << ",packed" << endl;
    return;
  }
  cout << name << ',' << d.n << ',' << plain.size() + 10 << ','
       << min(raw.code.size(), plain.size() + 10) << ','
       << min(single.code.size(), plain.size() + 10) << ','
       << min(strict.code.size(), plain.size() + 10) << ',' << wild.code.size()
       << ',' << U(wild.code[8]) << ',' << wild.stats.formulas << ','
       << wild.stats.masks << ',' << wild.stats.tail << ',' << wild.stats.errors
       << ',' << wild.names << endl;
}
int main(int argc, char **argv) {
  cout << "input,n,packed,direct,single,strict,final,depth,formulas,selectors,"
          "tail,remaining,programs"
       << endl;
  for (int i = 1; i < argc; i++)
    study(argv[i], load(argv[i]));
  if (argc == 1) {
    for (int test = 0; test < 4; test++) {
      U n = 1536;
      Data d{n, {}};
      mt19937 g(317);
      each(n, [&](Point p) {
        U y = (p.b - p.a) & 15;
        bool middle = test == 2 ? g() % 7 == 0 : (p.a + p.b) % 7 == 0;
        bool last = test == 2 ? g() % 23 == 0 : p.i % 23 == 0;
        if (middle)
          y = p.a * p.b & 15;
        if (last)
          y = popcount(p.a ^ p.b);
        if (test == 1 && g() % 1000 == 0)
          y = (y + 1) & 15;
        if (test == 3)
          y = g() % 16;
        d.v.push_back(y);
      });
      study(vector<string>{"periodic", "damaged", "dispersed", "noise"}[test],
            d);
    }
  }
}
