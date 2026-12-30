// Construct a fixed panel of rank lists, reveal the labels only at scoring.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  filesystem::create_directories(argv[1]);
  constexpr int n = 768;
  const char *names[] = {"cut",        "classes",  "interaction", "sparse",
                         "superposed", "pairgate", "single",      "noise"};
  cout << "file,case,replicate,seed,cut,altered,bytes\n";
  for (int run = 0; run < 24; ++run) {
    int k = (run * 17 + 5) % 24, type = k / 3, rep = k % 3;
    unsigned seed = 93857 + 37 * k;
    mt19937 g(seed);
    vector<int> label(n), x(n), y(n);
    for (int i = 0; i < n; ++i) {
      label[i] = g() % 2;
      x[i] = g() % 16;
      y[i] = g() % 16;
    }
    int cut = n / 4 + g() % (n / 2);
    vector<unsigned char> data = {'S',     'R', '0', '1', n % 256,
                                  n / 256, 0,   0,   16,  4};
    int m = 0, changed = 0;
    for (int a = 0; a < n; ++a)
      for (int b = a + 1; b < n; ++b) {
        int v = 0;
        auto sw = [&](bool left, bool right) {
          if (left != right)
            return 14 - rep;
          return left ? ((a + b + rep) & 15) : ((b - a) & 15);
        };
        switch (type) {
        case 0:
          v = sw(a < cut, b < cut);
          break;
        case 1:
          v = sw(label[a], label[b]);
          break;
        case 2:
          v = (label[a] == label[b] ? x[a] + x[b] : abs(y[a] - y[b])) & 15;
          break;
        case 3:
          v = (b - a) & 15;
          if ((a + 3 * b + rep) % 19 == 0)
            v = (a + b) & 15;
          if ((3 * a + b + rep) % 193 == 0)
            v = 11;
          break;
        case 4:
          v = min((x[a] + x[b]) & 15, abs(y[a] - y[b]));
          break;
        case 5:
          v = (((a ^ b) >> (rep + 3)) & 1) ? ((a + b) & 15) : ((b - a) & 15);
          break;
        case 6:
          v = (a + b + rep) & 15;
          break;
        case 7:
          v = g() % 16;
          break;
        }
        if (type <= 1 && rep == 2 && g() % 100 == 0) {
          v = (v + 1 + g() % 15) & 15;
          ++changed;
        }
        if (m++ % 2)
          data.back() |= v << 4;
        else
          data.push_back(v);
      }
    string name = "u" + to_string(100 + run) + ".bin";
    ofstream f(filesystem::path(argv[1]) / name, ios::binary);
    f.write(reinterpret_cast<const char *>(data.data()), data.size());
    if (!f)
      return 2;
    cout << name << ',' << names[type] << ',' << rep << ',' << seed << ','
         << (type == 0 ? cut : -1) << ',' << changed << ',' << data.size()
         << '\n';
  }
}
