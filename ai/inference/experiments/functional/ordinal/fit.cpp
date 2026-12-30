// Fit cutoffs and word vectors from a complete, four-bit triangular table.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

// NumPy wheel's SciPy ILP64 OpenBLAS ABI. Row-major arrays.
using I = int64_t;
extern "C" I scipy_LAPACKE_ssyevd64_(int, char, char, I, float *, I, float *);
extern "C" void scipy_cblas_sgemm64_(int, int, int, I, I, I, float,
                                     const float *, I, const float *, I, float,
                                     float *, I);
using Floats = vector<float>;
static void step(Floats &x, Floats &vel, const Floats &grad, float eta,
                 float momentum) {
  for (size_t i = 0; i < x.size(); ++i) {
    float dx = eta * grad[i];
    float next = momentum * vel[i] + dx;
    x[i] += dx + momentum * next;
    vel[i] = next;
  }
}
int main(int argc, char **argv) {
  if (argc != 5)
    throw runtime_error("ranks.bin output_prefix dimension iterations");
  ifstream f(argv[1], ios::binary);
  f.exceptions(ios::badbit | ios::failbit);
  char header[10];
  f.read(header, 10);
  if (string(header, 4) != "SR01" || header[9] != 4)
    throw runtime_error("Expected ranks.bin");
  int n = uint8_t(header[4]) + 256 * uint8_t(header[5]), k = stoi(argv[3]),
      loops = stoi(argv[4]);
  if ((n != 6119 && n != 767) || k <= 0 || k >= n)
    throw runtime_error("Expected 6119 or 767 Entities and fewer coordinates");
  vector<uint8_t> y(n * n);
  Floats m(n * n), b(n), eval(n);
  int p = 0, byte = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) {
      if (p++ % 2 == 0)
        byte = f.get();
      else
        byte >>= 4;
      int rank = byte & 15;
      y[i * n + j] = y[j * n + i] = rank;
      m[i * n + j] = m[j * n + i] = 7.5f - rank;
    }
  for (int i = 0; i < n; i++)
    b[i] = accumulate(m.begin() + i * n, m.begin() + (i + 1) * n, 0.0) / n;
  float mean = accumulate(b.begin(), b.end(), 0.) / (2 * n);
  for (float &v : b)
    v -= mean;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j)
      m[i * n + j] -= b[i] + b[j];
  if (scipy_LAPACKE_ssyevd64_(101, 'V', 'U', n, m.data(), n, eval.data()))
    throw runtime_error("syevd failed");
  Floats x(n * k), g(n * k), v(n * k), db(n), vb(n), cut(17);
  for (int i = 0; i < n; ++i)
    for (int d = 0; d < k; ++d)
      x[i * k + d] = m[i * n + n - 1 - d] * sqrt(max(0.f, eval[n - 1 - d]));
  for (int r = 0; r <= 16; ++r)
    cut[r] = 8 - r;
  cut[0] = 1e5;
  cut[16] = -1e5;
  cout << "top eval " << eval.back() << " tail " << eval[n - k] << endl;
  for (int t = 0; t <= loops; ++t) {
    scipy_cblas_sgemm64_(101, 111, 112, n, n, k, 1, x.data(), k, x.data(), k, 0,
                         m.data(), n);
    array<double, 17> shift = {};
    array<int, 17> cnt = {};
    int wrong = 0;
    double loss = 0;
    fill(db.begin(), db.end(), 0);
    float margin = .05;
    for (int i = 0; i < n; ++i) {
      m[i * n + i] = 0;
      for (int j = i + 1; j < n; ++j) {
        int r = y[i * n + j];
        float z = m[i * n + j] + b[i] + b[j];
        float delta = 0;
        int edge = 0;
        if (z > cut[r] - margin) {
          delta = cut[r] - margin - z;
          edge = r;
        } else if (z < cut[r + 1] + margin) {
          delta = cut[r + 1] + margin - z;
          edge = r + 1;
        }
        wrong += abs(delta) > margin;
        delta = clamp(delta, -.4f, .4f);
        shift[edge] -= delta;
        cnt[edge]++;
        loss += delta * delta;
        db[i] += delta;
        db[j] += delta;
        m[i * n + j] = m[j * n + i] = delta;
      }
    }
    if (t % 10 == 0 || t == loops) {
      cout << t << " errors " << wrong << " loss " << loss << " edges ";
      for (int r = 1; r < 16; ++r)
        cout << cut[r] << ' ';
      cout << endl;
      ofstream o(string(argv[2]) + to_string(t), ios::binary);
      o.write((char *)x.data(), 4 * x.size());
      o.write((char *)b.data(), 4 * b.size());
      o.write((char *)cut.data() + 4, 60);
    }
    if (t == loops)
      break;
    scipy_cblas_sgemm64_(101, 111, 111, n, k, n, 1, m.data(), n, x.data(), k, 0,
                         g.data(), k);
    for (int i = 0; i < n * k; i++)
      g[i] /= (eval[n - 1 - i % k] + 55.f);
    step(x, v, g, .45f, .80f);
    step(b, vb, db, .32f / n, .8f);
    for (int r = 1; r < 16; ++r)
      if (r != 7 && r != 9 && cnt[r] > 0)
        cut[r] = clamp(cut[r] + float(.25 * shift[r] / cnt[r]),
                       cut[r + 1] + .25f, cut[r - 1] - .25f);
  }
}
