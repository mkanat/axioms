#pragma once
// Derive and evaluate a piecewise function on a finite list of uint64_t.
// Comparisons include the same 24-byte file header in the packed fallback.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using U = uint64_t;
using Bytes = std::vector<uint8_t>;
using Values = std::span<const U>;
using Data = std::span<const uint8_t>;
constexpr size_t header = 24, block = 4096, leaf = 16;
enum Mode : uint8_t { literal, tree, formula };
enum Tag : uint8_t { frame, periodic, polynomial, split };

void put(Bytes &out, U x, unsigned bytes) {
  for (unsigned i = 0; i < bytes; ++i)
    out.push_back(x >> (8 * i));
}
U get(Data in, size_t offset, unsigned bytes) {
  if (offset > in.size() || bytes > in.size() - offset)
    throw std::runtime_error("truncated");
  U x = 0;
  for (unsigned i = 0; i < bytes; ++i)
    x |= U(in[offset + i]) << (8 * i);
  return x;
}
void append(Bytes &out, Data in) {
  out.insert(out.end(), in.begin(), in.end());
}
size_t byte_count(size_t n, unsigned w) { return (n * w + 7) / 8; }
void pack(Bytes &out, Values x, unsigned w, U base = 0) {
  if (!w)
    return;
  size_t pos = out.size();
  out.resize(pos + byte_count(x.size(), w));
  unsigned shift = 0;
  for (U v : x) {
    U delta = v - base;
    for (unsigned used = 0; used < w;) {
      unsigned step = std::min(8 - shift, w - used);
      out[pos] |= (delta & ((1u << step) - 1)) << shift;
      delta >>= step;
      used += step;
      shift += step;
      if (shift == 8) {
        ++pos;
        shift = 0;
      }
    }
  }
}
U extract(Data bytes, size_t i, unsigned w) {
  size_t pos = i * w / 8;
  unsigned shift = i * w % 8;
  U v = 0;
  for (unsigned used = 0; used < w;) {
    unsigned step = std::min(w - used, 8 - shift);
    v |= U((get(bytes, pos++, 1) >> shift) & ((1u << step) - 1)) << used;
    used += step;
    shift = 0;
  }
  return v;
}

// The polynomial coefficients are the first value and the first two
// forward differences. Divide by two before multiplying to avoid overflow.
U eval(U a, U b, U c, U i) {
  U pairs = (i & 1) ? i * ((i - 1) / 2) : (i / 2) * (i - 1);
  return a + b * i + c * pairs;
}
Bytes fit(Values x, unsigned w, bool allow_exceptions) {
  auto [low, high] = std::minmax_element(x.begin(), x.end());
  unsigned bits = std::bit_width(*high - *low), word = (w + 7) / 8;
  Bytes best{frame, uint8_t(bits)};
  put(best, *low, word);
  size_t cost = best.size() + byte_count(x.size(), bits);
  for (size_t period = 2; period <= 32 && period < x.size(); ++period) {
    if (2 + byte_count(period, w) >= cost)
      break;
    if (std::equal(x.begin() + period, x.end(), x.begin())) {
      best = {periodic, uint8_t(period)};
      pack(best, x.first(period), w);
      cost = best.size();
      break;
    }
  }
  if (x.size() >= 3 && cost > 4 + word + 8) {
    U a = x[0], b = x[1] - a, c = x[2] - x[1] - b;
    for (U curvature : {U(0), c}) {
      Bytes trial{polynomial, uint8_t(curvature != 0), 0, 0};
      put(trial, a, word);
      put(trial, b, 8);
      if (curvature)
        put(trial, curvature, 8);
      unsigned count = 0;
      for (size_t i = 0; i < x.size() && trial.size() < cost; ++i) {
        if (eval(a, b, curvature, i) == x[i])
          continue;
        if (!allow_exceptions) {
          trial.clear();
          break;
        }
        put(trial, i, 2);
        put(trial, x[i], word);
        ++count;
      }
      if (!trial.empty() && trial.size() < cost) {
        trial[2] = count;
        trial[3] = count >> 8;
        best = std::move(trial);
        cost = best.size();
      }
      if (!c)
        break;
    }
  }
  if (best[0] == frame)
    pack(best, x, bits, *low);
  return best;
}
Bytes choose(Values x, unsigned w) {
  auto best = fit(x, w, true);
  if (x.size() <= leaf || best.size() <= 3 + 2 * (2 + (w + 7) / 8))
    return best;
  size_t mid = x.size() / 2;
  auto left = choose(x.first(mid), w);
  auto right = choose(x.subspan(mid), w);
  if (3 + left.size() + right.size() < best.size()) {
    best = {split};
    put(best, left.size(), 2);
    append(best, left);
    append(best, right);
  }
  return best;
}
Bytes compile(Values x) {
  unsigned w = std::max(
      1u, unsigned(std::bit_width(*std::max_element(x.begin(), x.end()))));
  const size_t literal_size = byte_count(x.size(), w);
  auto whole = fit(x, w, false);
  Bytes out{'F', 'C', '0', '1', literal, uint8_t(w)};
  put(out, x.size(), 8);
  out.resize(header);
  const size_t pages = (x.size() + block - 1) / block;
  // No tree can beat a single formula already cheaper than its directory.
  Bytes index, body;
  if (8 * pages < std::min(literal_size, whole.size())) {
    for (size_t i = 0; i < x.size(); i += block) {
      put(index, header + 8 * pages + body.size(), 8);
      append(body, choose(x.subspan(i, std::min(block, x.size() - i)), w));
      if (8 * pages + body.size() >= std::min(literal_size, whole.size()))
        break;
    }
  }
  if (!index.empty() &&
      8 * pages + body.size() < std::min(literal_size, whole.size())) {
    out[4] = tree;
    append(out, index);
    append(out, body);
  } else if (whole.size() < literal_size) {
    out[4] = formula;
    append(out, whole);
  } else
    pack(out, x, w);
  return out;
}

// Input files are the trusted output of compile().
U at(Data data, size_t i) {
  size_t n = get(data, 6, 8);
  if (i >= n)
    throw std::out_of_range("index");
  unsigned w = data[5], word = (w + 7) / 8;
  if (data[4] == literal)
    return extract(data.subspan(header), i, w);
  size_t pos = header;
  if (data[4] == tree) {
    pos = get(data, header + 8 * (i / block), 8);
    n = std::min(block, n - i / block * block);
    i %= block;
  }
  while (data[pos] == split) {
    size_t mid = n / 2, left = get(data, pos + 1, 2);
    pos += 3;
    if (i < mid)
      n = mid;
    else {
      i -= mid;
      n -= mid;
      pos += left;
    }
  }
  if (data[pos] == frame)
    return get(data, pos + 2, word) +
           extract(data.subspan(pos + 2 + word), i, data[pos + 1]);
  if (data[pos] == periodic)
    return extract(data.subspan(pos + 2), i % data[pos + 1], w);
  if (data[pos] != polynomial)
    throw std::runtime_error("unknown instruction");
  unsigned curved = data[pos + 1];
  size_t count = get(data, pos + 2, 2);
  pos += 4;
  U a = get(data, pos, word), b = get(data, pos + word, 8);
  pos += word + 8;
  U c = curved ? get(data, pos, 8) : 0;
  pos += curved * 8;
  size_t lo = 0, hi = count;
  while (lo < hi) {
    size_t mid = (lo + hi) / 2, p = pos + (word + 2) * mid;
    U k = get(data, p, 2);
    if (k == i)
      return get(data, p + 2, word);
    if (k < i)
      lo = mid + 1;
    else
      hi = mid;
  }
  return eval(a, b, c, i);
}
