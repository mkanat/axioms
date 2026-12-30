// A causal rank predictor and adaptive 16-way arithmetic code for SR01 files.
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
using Bytes = vector<uint8_t>;
extern "C" int LAPACKE_ssyevd(int, char, char, int, float *, int, float *);
extern "C" void cblas_sgemm(int, int, int, int, int, int, float, const float *,
                            int, const float *, int, float, float *, int);

struct Counts {
  array<uint16_t, 16> count;
  unsigned total = 16;
  Counts() { count.fill(1); }
  void add(int v) {
    ++count[v];
    if (++total == 16384) {
      total = 0;
      for (auto &c : count) {
        c = (c + 1) >> 1;
        total += c;
      }
    }
  }
};

struct Coder {
  static constexpr uint32_t half = 1u << 31, quarter = half / 2;
  uint32_t lo = 0, hi = UINT32_MAX, code = 0;
  unsigned pending = 0;
  Bytes &stream;
  size_t pos = 11 * 8;
  bool decode;
  bool readbit() {
    size_t index = pos++;
    return index / 8 < stream.size() &&
           ((stream[index / 8] >> (index % 8)) & 1);
  }
  void writebit(bool b) {
    if ((pos & 7) == 0)
      stream.push_back(0);
    stream.back() |= unsigned(b) << (pos++ % 8);
  }
  void emit(bool b) {
    writebit(b);
    while (pending) {
      writebit(!b);
      --pending;
    }
  }
  Coder(Bytes &s, bool d) : stream(s), decode(d) {
    if (d)
      for (int i = 0; i < 32; ++i)
        code = code * 2 + readbit();
  }
  int symbol(Counts &c, int v) {
    uint64_t width = uint64_t(hi) - lo + 1;
    unsigned base = 0;
    if (decode) {
      unsigned x = ((uint64_t(code) - lo + 1) * c.total - 1) / width;
      for (v = 0; x >= base + c.count[v]; ++v)
        base += c.count[v];
    } else
      for (int i = 0; i < v; ++i)
        base += c.count[i];
    hi = lo + width * (base + c.count[v]) / c.total - 1;
    lo += width * base / c.total;
    while (true) {
      if ((lo ^ hi) < half) {
        if (!decode)
          emit(lo >= half);
      } else if (lo >= quarter && hi < half + quarter) {
        lo -= quarter;
        hi -= quarter;
        code -= quarter;
        ++pending;
      } else
        break;
      lo *= 2;
      hi = hi * 2 + 1;
      if (decode)
        code = code * 2 + readbit();
    }
    c.add(v);
    return v;
  }
  void finish() {
    if (!decode) {
      ++pending;
      emit(lo >= quarter);
    }
  }
};

// Known leading square A and rectangle C. Predict a band of missing
// entries by the truncated spectral expansion of C' A^+ C.
struct Predictor {
  int n;
  vector<float> pred;
  explicit Predictor(int size) : n(size) {}
  void fit(const Bytes &rank, int k, int stop, bool curved) {
    int m = n - k, rows = stop - k;
    auto score = [&](int r) {
      int head = std::max(0, 8 - r);
      return 16 - r + (curved ? 0.15f * head * head : 0.0f);
    };
    vector<float> A(k * k), C(k * m), w(k);
    for (int i = 0; i < k; i++) {
      for (int j = 0; j < k; j++)
        A[i * k + j] = i == j ? (curved ? 36 : 32) : score(rank[i * n + j]);
      for (int j = 0; j < m; j++)
        C[i * m + j] = score(rank[i * n + k + j]);
    }
    // Column-major eigenvectors become consecutive rows here.
    if (LAPACKE_ssyevd(102, 'V', 'U', k, A.data(), k, w.data()))
      throw runtime_error("eigensolver failed");
    int start = k - 1;
    int keep = curved ? 400 : 384;
    double cutoff = curved ? 8 + 0.2 * sqrt(k) : 20 + sqrt(k);
    while (start > max(0, k - keep) && w[start - 1] > cutoff)
      --start;
    int d = k - start;
    for (int i = start; i < k; i++) {
      float scale = 1 / sqrt(w[i]);
      for (int j = 0; j < k; ++j)
        A[i * k + j] *= scale;
    }
    vector<float> B(d * m);
    cblas_sgemm(101, 111, 111, d, m, k, 1, A.data() + start * k, k, C.data(), m,
                0, B.data(), m);
    pred.resize(rows * m);
    cblas_sgemm(101, 112, 111, rows, m, d, 1, B.data(), m, B.data(), m, 0,
                pred.data(), m);
  }
};

void transcode(Bytes &raw, Bytes &stream, int mode, bool decode) {
  if (mode < 0 || mode > 3)
    throw runtime_error("unknown mode");
  uint32_t size_word = 0;
  if (raw.size() < 10 || string(raw.begin(), raw.begin() + 4) != "SR01" ||
      raw[9] != 4)
    throw runtime_error("expected SR01 with four-bit entries");
  for (int i = 0; i < 4; ++i)
    size_word |= uint32_t(raw[i + 4]) << (8 * i);
  int n = int(size_word);
  if (n < 2 || n > 8192)
    throw runtime_error("expected 2 to 8192 Entities");
  int count = n * (n - 1) / 2;
  size_t size = 10 + (count + 1) / 2;
  if (decode)
    raw.resize(size);
  if (raw.size() != size || ((count % 2) && raw.back() > 15))
    throw runtime_error("invalid size or padding");
  Bytes rank(n * n);
  vector<int> sums(n);
  vector<Counts> contexts(10000);
  int index = 0;
  Coder coder(stream, decode);
  Predictor model(n);
  int landmark = 0, stop = min(64, n);
  for (int i = 0; i < n - 1; i++) {
    if (mode >= 2 && i == stop) {
      landmark = i;
      stop = min(n, i < (mode == 3 ? 2560 : 1536) ? i + min(i, 512) : n);
      model.fit(rank, i, stop, mode == 3);
    }
    for (int j = i + 1; j < n; ++j, ++index) {
      int context = 0;
      // Both sums contain only ranks from rows 0,...,i-1.
      if (mode) {
        int a = (2 * sums[i] + i / 2) / (i + 1),
            b = (2 * sums[j] + i / 2) / (i + 1);
        int avg = (a + b) / 2;
        context = 1 + avg;
        if (i >= 8)
          context = 64 + a * 32 + b;
        if (mode >= 2 && landmark) {
          int bin =
              clamp(int(round(4 *
                              (16 - model.pred[(i - landmark) * (n - landmark) +
                                               j - landmark]))),
                    mode == 3 ? -32 : 0, 80) +
              32;
          context = 2048 + (landmark >= 512 ? 113 * 32 : 0) + bin * 32 + avg;
        }
      }
      uint8_t &packed = raw[10 + index / 2];
      int shift = 4 * (index % 2);
      int value = coder.symbol(contexts[context], (packed >> shift) & 15);
      packed |= value << shift;
      rank[i * n + j] = rank[j * n + i] = value + 1;
      sums[j] += value;
    }
  }
  coder.finish();
}

int main(int argc, char **argv) {
  if (argc != 4)
    throw runtime_error("usage: code 0|1|2|3|decode input output");
  ifstream input(argv[2], ios::binary);
  Bytes file((istreambuf_iterator<char>(input)), {});
  if (file.size() < 11)
    throw runtime_error("missing data");
  Bytes other(file.begin(), file.begin() + 10);
  if (string(argv[1]) == "decode") {
    transcode(other, file, file[10], true);
  } else {
    int mode = stoi(argv[1]);

    other.push_back(mode);
    transcode(file, other, mode, false);
  }
  ofstream output(argv[3], ios::binary);
  output.write(reinterpret_cast<const char *>(other.data()), other.size());
  output.close();
  if (!output)
    throw runtime_error("write failed");
}
