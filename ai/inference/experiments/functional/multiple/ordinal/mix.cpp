// Combine differently scaled dot products with a score learned from earlier
// corrections. Four-bit SR01 word and holdout tables only.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

constexpr int Q = 1 << 20, width = 8;
using Bytes = vector<uint8_t>;
void require(bool x) {
  if (!x)
    throw runtime_error("invalid input or different reconstruction");
}
int entities(const Bytes &data) {
  require(data.size() >= 10 &&
          string(data.begin(), data.begin() + 4) == "SR01" && !data[6] &&
          !data[7] && data[8] == 16 && data[9] == 4);
  int n = data[4] + 256 * data[5];
  require(n == 6119 || n == 767);
  return n;
}
Bytes readall(const string &name) {
  ifstream file(name, ios::binary);
  require(file.good());
  return Bytes(istreambuf_iterator<char>(file), {});
}
void writeall(const string &name, const Bytes &data) {
  ofstream f(name, ios::binary);
  f.write((const char *)data.data(), data.size());
  f.close();
  require(f.good());
}
// Binary adaptive arithmetic coding, following ../../ordinal/codec.cpp.
// Each context uses a separate binary tree for the symbols.
struct Coder {
  uint64_t lo = 0, hi = 0xffffffffu, current = 0;
  int pending = 0;
  size_t pos = 0;
  Bytes &buf;
  bool enc;
  using Counts = array<int, 2>;
  vector<array<Counts, 256>> count;
  Coder(Bytes &b, bool e) : buf(b), enc(e), count(256) {
    if (!enc)
      for (int j = 0; j < 32; ++j)
        read();
  }
  void read() {
    current = 2 * current +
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
  int bit(int ctx, int node, int target) {
    auto &c = count[ctx][node];
    uint64_t mid = lo + (hi - lo + 1) * (c[0] + 1) / (c[0] + c[1] + 2);
    int x = enc ? target : current >= mid;
    if (x)
      lo = mid;
    else
      hi = mid - 1;
    if (++c[x] >= 1000000) {
      c[0] /= 2;
      c[1] /= 2;
    }
    constexpr uint64_t q = 1u << 30;
    for (;;) {
      uint64_t d;
      if (hi < 2 * q) {
        d = 0;
        if (enc)
          emit(0);
      } else if (lo >= 2 * q) {
        d = 2 * q;
        if (enc)
          emit(1);
      } else if (lo >= q && hi < 3 * q) {
        d = q;
        ++pending;
      } else
        break;
      lo = 2 * (lo - d);
      hi = 2 * (hi - d) + 1;
      if (!enc) {
        current -= d;
        read();
      }
    }
    return x;
  }
  int symbol(int ctx, int bits, int value) {
    int node = 1;
    for (int j = bits - 1; j >= 0; --j)
      node = 2 * node + bit(ctx, node, (value >> j) & 1);
    return node - (1 << bits);
  }
  void finish() {
    if (enc) {
      ++pending;
      emit(lo >= (1u << 30));
    }
  }
};

struct Model {
  int n, k, shift;
  vector<int> x, b, cut, scale;
  Model(int n, int k, int shift)
      : n(n), k(k), shift(shift), x(n * k), b(n), cut(15), scale(k / width) {
    require(k >= 8 && k <= 512 && k % width == 0 && shift >= 0 && shift <= 39);
  }
  void fit(const string &file, int base, int power) {
    ifstream f(file, ios::binary);
    f.exceptions(ios::badbit | ios::failbit);
    vector<float> raw(n * k);
    f.read((char *)raw.data(), 4 * raw.size());
    for (int z = 0; z < k; z += width) {
      double sq = 0, peak = 0;
      for (int i = 0; i < n; ++i)
        for (int d = z; d < z + width; ++d) {
          double v = raw[i * k + d];
          sq += v * v;
          peak = max(peak, abs(v));
        }
      double rms = sqrt(sq / (n * width));
      scale[z / width] =
          clamp<int>(round(base * pow(rms / .2, max(power, 0) / 2.)), 4, 120);
      if (power > 0 && peak > 0)
        scale[z / width] =
            min<int>(scale[z / width], max(4., floor(127. / peak)));
    }
    for (int p = 0; p < n * k; ++p)
      x[p] = clamp<int>(round(raw[p] * scale[(p % k) / width]), -127, 127);
    for (auto vec : {&b, &cut})
      for (int &val : *vec) {
        float v;
        f.read((char *)&v, 4);
        val = power < 0 ? int(round(v * 32 * 32)) * (Q / (32 * 32))
                        : round(v * Q);
      }
  }
  void parameters(Coder &c) {
    for (int &s : scale) {
      s = c.symbol(0, 8, s);
      require(s >= 4 && s <= 120);
    }
    for (int p = 0; p < n * k; ++p)
      x[p] = c.symbol(1 + (p % k) / width, 8, x[p] + 128) - 128;
    for (auto vec : {&b, &cut})
      for (int &v : *vec) {
        unsigned z = 0;
        for (int j = 0; j < 4; ++j)
          z |= unsigned(c.symbol(80 + j, 8, unsigned(v) >> (8 * j))) << (8 * j);
        v = int32_t(z);
      }
    c.finish();
  }
  int corrections(Coder &c, Bytes &list) const {
    vector<int> weight(k / width), features(n * k), state(n * k);
    for (int i = 0; i < k / width; ++i) {
      int s = scale[i] * scale[i];
      weight[i] = (Q + s / 2) / s;
    }
    // Integer features are computable from the archive at both ends.
    for (int p = 0; p < n * k; ++p) {
      int s = scale[(p % k) / width];
      int unit = shift >= 10 ? 32 * 32 : 32;
      if (shift >= 10)
        s *= s;
      features[p] =
          clamp((x[p] * unit + (x[p] > 0 ? s / 2 : -s / 2)) / s, -32, 32);
    }
    // Shift codes 10+d, 20+d and 30+d use the same extra precision
    // weighting and step 1/2^d but consult the correction at different margins.
    int gate = shift < 20 ? Q / 2 : shift < 30 ? Q / 8 : Q + 1;
    int wrong = 0, p = 0;
    for (int i = 0; i < n; ++i)
      for (int j = i + 1; j < n; ++j, ++p) {
        // Sum the independently rounded eight-coordinate contributions.
        int64_t score = int64_t(b[i]) + b[j];
        for (int t = 0; t < k; t += width) {
          int sum = 0;
          for (int d = t; d < t + width; ++d)
            sum += x[i * k + d] * x[j * k + d];
          score += int64_t(sum) * weight[t / width];
        }
        auto nearest = [&](int64_t v) {
          int r = 0;
          while (r < 15 && v < cut[r])
            ++r;
          int64_t up = r ? cut[r - 1] - v : INT64_MAX,
                  down = r < 15 ? v - cut[r] : INT64_MAX;
          return array<int, 3>{r, up < down ? -1 : 1,
                               int(min<int64_t>(min(up, down), Q))};
        };
        bool learn = shift && nearest(score)[2] < gate;
        if (learn) {
          int64_t delta = 0;
          for (int d = 0; d < k; ++d)
            delta += state[i * k + d] * features[j * k + d] +
                     state[j * k + d] * features[i * k + d];
          score += clamp<int64_t>(delta >> (shift % 10), -Q / 4, Q / 4);
        }
        auto [r, sign, margin] = nearest(score);
        int ctx = min(47, margin * 64 / Q) + (r <= 3 || r >= 14 ? 48 : 0);
        int offset = 4 * (p & 1), address = 10 + p / 2;
        int value = c.enc ? (((list[address] >> offset) - r) * sign) & 15 : 0;
        int error = c.bit(ctx, 0, value != 0) ? c.symbol(ctx, 4, value) : 0;
        wrong += error != 0;
        if (!c.enc)
          list[address] |= uint8_t(((r + sign * error) & 15) << offset);
        // Update after the true symbol is known. Farther misses are outliers.
        if (learn && error <= 1) {
          int g = sign * (max(0, 8 - (40 * margin + Q / 2) / Q) - 16 * error);
          if (g)
            for (int d = 0; d < k; ++d) {
              state[i * k + d] += g * features[j * k + d];
              state[j * k + d] += g * features[i * k + d];
            }
        }
      }
    c.finish();
    return wrong;
  }
};
Bytes decode(const string &file) {
  Bytes saved = readall(file);
  require(saved.size() >= 21 &&
          string(saved.begin(), saved.begin() + 4) == "MS01");
  int k = saved[14] + 256 * saved[15];
  size_t size = 0;
  for (int j = 0; j < 4; ++j)
    size |= size_t(saved[17 + j]) << (8 * j);
  require(size <= saved.size() - 21);
  Bytes out(saved.begin() + 4, saved.begin() + 14),
      par(saved.begin() + 21, saved.begin() + 21 + size),
      stream(saved.begin() + 21 + size, saved.end());
  int n = entities(out);
  Model m(n, k, saved[16]);
  out.resize(10 + (n * (n - 1) + 3) / 4);
  Coder params(par, false), tail(stream, false);
  m.parameters(params);
  m.corrections(tail, out);
  return out;
}

int main(int argc, char **argv) {
  if (argc == 4 && string(argv[1]) == "decode") {
    writeall(argv[3], decode(argv[2]));
    return 0;
  }
  if (argc != 8)
    throw runtime_error("ranks.bin fit k scale power shift archive");
  Bytes data = readall(argv[1]);
  int n = entities(data);
  require(data.size() == 10 + (n * (n - 1) + 3) / 4);
  int k = stoi(argv[3]), scale = stoi(argv[4]), power = stoi(argv[5]),
      shift = stoi(argv[6]);
  require(scale > 0 && scale <= 120 && power >= -1 && power <= 2 &&
          (power != -1 || scale == 32));
  Model m(n, k, shift);
  m.fit(argv[2], scale, power);
  Bytes header = {'M', 'S', '0', '1'}, par, stream;
  header.insert(header.end(), data.begin(), data.begin() + 10);
  header.push_back(k);
  header.push_back(k >> 8);
  header.push_back(shift);
  Coder params(par, true), tail(stream, true);
  m.parameters(params);
  int misses = m.corrections(tail, data);
  for (int j = 0; j < 4; ++j)
    header.push_back(par.size() >> (8 * j));
  header.insert(header.end(), par.begin(), par.end());
  header.insert(header.end(), stream.begin(), stream.end());
  writeall(argv[7], header);
  require(decode(argv[7]) == data);
  cout << k << ',' << scale << ',' << power << ',' << shift << ',' << par.size()
       << ',' << misses << ',' << stream.size() << ',' << header.size() << endl;
}
