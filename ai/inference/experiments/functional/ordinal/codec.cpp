// Encode fixed point parameters and signed ordinal corrections.
// This file format targets little-endian machines and the frozen four-bit list.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <zstd.h>
using namespace std;
using Bytes = vector<uint8_t>;
using Ints = vector<int>;
constexpr int n = 6119;

// Binary arithmetic coder. One adaptive context per margin band and error bit.
struct Coder {
  uint64_t lo = 0, hi = 0xffffffffu, current = 0;
  int pending = 0;
  size_t pos = 0;
  Bytes &buf;
  bool encode;
  int count[96][16][2] = {};
  Coder(Bytes &b, bool enc) : buf(b), encode(enc) {
    if (!encode)
      for (int i = 0; i < 32; ++i)
        read();
  }
  void read() {
    current = current * 2 +
              (pos / 8 < buf.size() ? ((buf[pos / 8] >> (pos % 8)) & 1) : 0);
    ++pos;
  }
  void write(int x) {
    if (pos % 8 == 0)
      buf.push_back(0);
    buf.back() |= x << (pos++ % 8);
  }
  void emit(int x) {
    write(x);
    while (pending > 0) {
      write(1 - x);
      --pending;
    }
  }
  int bit(int ctx, int state, int target) {
    auto &c = count[ctx][state];
    uint64_t mid = lo + (hi - lo + 1) * (c[0] + 1) / (c[0] + c[1] + 2);
    int x = encode ? target : current >= mid;
    if (x)
      lo = mid;
    else
      hi = mid - 1;
    if (++c[x] >= 1000000) {
      c[0] /= 2;
      c[1] /= 2;
    }
    constexpr uint64_t Q = 1u << 30;
    for (;;) {
      uint64_t d;
      if (hi < 2 * Q) {
        d = 0;
        if (encode)
          emit(0);
      } else if (lo >= 2 * Q) {
        d = 2 * Q;
        if (encode)
          emit(1);
      } else if (lo >= Q && hi < 3 * Q) {
        d = Q;
        ++pending;
      } else
        break;
      lo = 2 * (lo - d);
      hi = 2 * (hi - d) + 1;
      if (!encode) {
        current -= d;
        read();
      }
    }
    return x;
  }
  int value(int ctx, int symbol) {
    if (!bit(ctx, 0, symbol != 0))
      return 0;
    int state = 1;
    for (int b = 3; b >= 0; --b)
      state = 2 * state + bit(ctx, state, (symbol >> b) & 1);
    return state - 16;
  }
  void finish() {
    if (encode) {
      ++pending;
      emit(lo >= (1u << 30));
    }
  }
};

int dot(const int *a, const int *b, int k) {
  int out = 0;
  for (int d = 0; d < k; ++d)
    out += a[d] * b[d];
  return out;
}

struct Layout {
  int k, scale;
  Ints x, b, cut;
  Layout(int k, int scale) : k(k), scale(scale), x(n * k), b(n), cut(15) {}
  void load(const string &file) {
    ifstream f(file, ios::binary);
    f.exceptions(ios::badbit | ios::failbit);
    for (int i = 0; i < n * k; ++i) {
      float v;
      f.read((char *)&v, 4);
      x[i] = clamp(int(round(v * scale)), -127, 127);
    }
    for (auto *group : {&b, &cut})
      for (int &q : *group) {
        float v;
        f.read((char *)&v, 4);
        q = round(v * scale * scale);
      }
  }
  Bytes encode() const {
    Bytes out;
    for (int a : x)
      out.push_back(uint8_t(a + 128));
    for (auto *group : {&b, &cut})
      for (int a : *group)
        for (int j = 0; j < 4; ++j)
          out.push_back(unsigned(a) >> (j * 8));
    return out;
  }
  void decode(const Bytes &data) {
    size_t i = 0;
    for (int &a : x)
      a = int(data[i++]) - 128;
    for (auto *group : {&b, &cut})
      for (int &a : *group) {
        uint32_t v = 0;
        for (int j = 0; j < 4; ++j)
          v |= uint32_t(data[i++]) << (j * 8);
        a = int32_t(v);
      }
  }
  int process(Coder &coder, Bytes &list) const {
    int wrong = 0, p = 0;
    for (int i = 0; i < n; ++i)
      for (int j = i + 1; j < n; ++j) {
        int z = dot(&x[i * k], &x[j * k], k) + b[i] + b[j];
        int r = 0;
        while (r < 15 && z < cut[r])
          ++r;
        int top = r > 0 ? cut[r - 1] - z : 10000000,
            bot = r < 15 ? z - cut[r] : 10000000;
        int sign = top < bot ? -1 : 1;
        int ctx = min(47, (min(top, bot) * 64) / (scale * scale)) +
                  (r <= 3 || r >= 14 ? 48 : 0);
        int shift = 4 * (p & 1), pos = 10 + p / 2;
        int sym = coder.encode ? (((list[pos] >> shift) - r) * sign) & 15 : 0;
        int e = coder.value(ctx, sym);
        wrong += e != 0;
        if (!coder.encode)
          list[pos] |= uint8_t(((r + sign * e) & 15) << shift);
        ++p;
      }
    coder.finish();
    return wrong;
  }
};

// Direct index over the same predictor. Each group of 4,096 pairs gets
// a start offset and a list of (12-bit position, 4-bit replacement) records.
// Build it in memory and exhaustively test independent lookups.
size_t index_size(const Layout &model, const Bytes &list) {
  vector<uint16_t> patches;
  vector<uint32_t> starts;
  auto predict = [&](int i, int j) {
    const auto &x = model.x;
    int k = model.k;
    int z = dot(&x[i * k], &x[j * k], k) + model.b[i] + model.b[j];
    int r = 0;
    while (r < 15 && z < model.cut[r])
      ++r;
    return r;
  };
  auto gold = [&](int p) { return (list[10 + p / 2] >> (4 * (p & 1))) & 15; };
  int p = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++p) {
      if (!(p % 4096))
        starts.push_back(patches.size());
      if (predict(i, j) != gold(p))
        patches.push_back(((p % 4096) << 4) | gold(p));
    }
  starts.push_back(patches.size());
  auto query = [&](int i, int j) {
    int pos = i * (2 * n - i - 1) / 2 + j - i - 1;
    int group = pos / 4096, target = (pos % 4096) << 4;
    auto end = patches.begin() + starts[group + 1];
    auto it = lower_bound(patches.begin() + starts[group], end, target);
    return it != end && (*it >> 4) == target / 16 ? (*it & 15) : predict(i, j);
  };
  p = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++p)
      if (gold(p) != query(i, j))
        throw runtime_error("index lookup");
  return starts.size() * 4 + patches.size() * 2;
}
void put(ofstream &f, int i) { f.write((char *)&i, 4); }
int get(ifstream &f) {
  int i;
  f.read((char *)&i, 4);
  return i;
}
Bytes decode(const string &file) {
  ifstream f(file, ios::binary);
  f.exceptions(ios::badbit | ios::failbit);
  Bytes out(10 + (n * (n - 1) / 2 + 1) / 2);
  f.read((char *)out.data(), 10);
  int k = get(f), scale = get(f), size = get(f), rest = get(f);
  Layout model(k, scale);
  Bytes zip(size), stream(rest), raw(n * k + 4 * (n + 15));
  f.read((char *)zip.data(), size);
  f.read((char *)stream.data(), rest);
  if (ZSTD_decompress(raw.data(), raw.size(), zip.data(), zip.size()) !=
      raw.size())
    throw runtime_error("zstd");
  model.decode(raw);
  Coder dec(stream, false);
  model.process(dec, out);
  return out;
}
int main(int argc, char **argv) {
  if (argc == 4 && string(argv[1]) == "decode") {
    auto data = decode(argv[2]);
    ofstream o(argv[3], ios::binary);
    o.exceptions(ios::badbit | ios::failbit);
    o.write((char *)data.data(), data.size());
    o.close();
    return 0;
  }
  if (argc != 6)
    throw runtime_error("ranks.bin checkpoint k scale archive");
  ifstream f(argv[1], ios::binary);
  Bytes list(10 + (n * (n - 1) / 2 + 1) / 2);
  if (!f.read((char *)list.data(), list.size()))
    throw runtime_error("ranks.bin");
  Layout model(stoi(argv[3]), stoi(argv[4]));
  model.load(argv[2]);
  Bytes raw = model.encode(), zip(ZSTD_compressBound(raw.size())), stream;
  size_t size =
      ZSTD_compress(zip.data(), zip.size(), raw.data(), raw.size(), 8);
  if (ZSTD_isError(size))
    throw runtime_error("zstd");
  Coder enc(stream, true);
  int wrong = model.process(enc, list);
  ofstream o(argv[5], ios::binary);
  o.exceptions(ios::badbit | ios::failbit);
  o.write((char *)list.data(), 10);
  put(o, model.k);
  put(o, model.scale);
  put(o, size);
  put(o, stream.size());
  o.write((char *)zip.data(), size);
  o.write((char *)stream.data(), stream.size());
  o.close();
  if (decode(argv[5]) != list)
    throw runtime_error("different output");
  cout << model.k << "," << model.scale << "," << wrong << "," << size << ","
       << stream.size() << "," << (size + stream.size() + 26) << ","
       << (26 + raw.size() + index_size(model, list)) << endl;
}
