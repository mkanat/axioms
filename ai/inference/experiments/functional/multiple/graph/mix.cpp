// Graph distances plus sparse rank predictors learned as the file is decoded.
// Usage: mix FILE.bin OUTPUT_DIR [permutation seed]
//        mix decode ARCHIVE.bin OUTPUT.bin
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>

using namespace std;
using Byte = uint8_t;
using Bytes = vector<Byte>;
using Table = vector<Bytes>;

void check(bool b) {
  if (!b)
    throw runtime_error("Invalid input or mismatched decode");
}

Bytes readFile(const filesystem::path &p) {
  ifstream f(p, ios::binary);
  check(bool(f));
  return Bytes(istreambuf_iterator<char>(f), {});
}

// Binary version of the arithmetic coder in ../../context/code.cpp.
// The lower interval corresponds to a zero bit.
struct Code {
  static constexpr uint32_t half = 1u << 31, quarter = half / 2;
  uint32_t low = 0, high = UINT32_MAX, code = 0;
  unsigned pending = 0;
  Bytes &data;
  size_t pos = 7 * 8;
  bool decoding;
  bool next() {
    size_t i = pos++;
    return i / 8 < data.size() && (data[i / 8] >> (i % 8) & 1);
  }
  void put(bool bit) {
    if (pos % 8 == 0)
      data.push_back(0);
    data.back() |= unsigned(bit) << (pos++ % 8);
  }
  void emit(bool bit) {
    put(bit);
    while (pending) {
      put(!bit);
      --pending;
    }
  }
  Code(Bytes &b, bool decode) : data(b), decoding(decode) {
    if (decode)
      for (int i = 0; i < 32; ++i)
        code = 2 * code + next();
  }
  static constexpr int scale = 1 << 24;
  bool bit(int p, bool v) {
    uint32_t start =
        high - uint32_t((uint64_t(high - low) + 1) * p / scale) + 1;
    if (decoding)
      v = code >= start;
    if (v)
      low = start;
    else
      high = start - 1;
    while (true) {
      if ((low ^ high) < half) {
        if (!decoding)
          emit(low >= half);
      } else if (low >= quarter && high < half + quarter) {
        low -= quarter;
        high -= quarter;
        code -= quarter;
        ++pending;
      } else
        break;
      low *= 2;
      high = high * 2 + 1;
      if (decoding)
        code = code * 2 + next();
    }
    return v;
  }
  void finish() {
    if (!decoding) {
      ++pending;
      emit(low >= quarter);
    }
  }
};

// Logistic function in integer arithmetic using odds (1+1/256)^k.
array<int, 4097> makeOdds() {
  array<int, 4097> lut{};
  int64_t odds = 1 << 16;
  for (auto &v : lut) {
    v = max<int64_t>(1, (int64_t(Code::scale) << 16) / ((1 << 16) + odds));
    odds += (odds + 128) / 256;
  }
  return lut;
}
const auto odds = makeOdds();
int sig(int64_t weight) {
  int k = clamp<int64_t>(weight / (Code::scale / 256), -4096, 4096);
  return k < 0 ? odds[-k] : Code::scale - odds[k];
}

struct Features {
  int size = 0;
  array<int, 48> indices;
  void add(int group, int val = 0) {
    check(val >= 0 && val < 256);
    indices.at(size++) = group * 256 + val;
  }
};
struct Predictor {
  vector<int> w = vector<int>(48 * 256);
  bool ask(Code &c, bool value, const Features &x, int rate) {
    int64_t sum = 0;
    for (int j = 0; j < x.size; ++j)
      sum += w[x.indices[j]];
    int p = sig(sum);
    bool actual = c.bit(p, value);
    int change = (Code::scale * int(actual) - p) / rate;
    for (int j = 0; j < x.size; ++j)
      w[x.indices[j]] += change;
    return actual;
  }
};
int loggap(int v) { return bit_width(unsigned(v)); }

struct History {
  vector<vector<int>> contacts;
  Table known;
  vector<int> last;
  explicit History(int size)
      : contacts(size), known(size, Bytes(size)), last(size, -1) {}
  void add(int a, int b, int value) {
    known[a][b] = known[b][a] = value;
    last[a] = b;
    contacts[a].push_back(b);
    contacts[b].push_back(a);
  }
};

// In the default order, row j consists of the records for j-1 down to 0.
Table transcode(Bytes &bytes, const Table *source = nullptr) {
  int n = bytes[4] + 256 * bytes[5], mode = bytes[6];
  Code c(bytes, !source);
  History h(n);
  array<Predictor, 17> models;
  models[0].w[0] = -4 * Code::scale;
  array<uint32_t, 17> ones{}, totals{};
  auto bit = [&](int stage, bool v, const Features &x) {
    if (mode == 0) {
      int p = clamp<int>((uint64_t(2 * ones[stage] + 1) * Code::scale) /
                             (2 * totals[stage] + 2),
                         1, Code::scale - 1);
      bool result = c.bit(p, v);
      ones[stage] += result;
      ++totals[stage];
      return result;
    }
    return models[stage].ask(c, v, x, stage == 0 ? 64 : 48);
  };
  for (int j = 1; j < n; ++j) {
    // For each possible i, count contacts from the current prefix
    // and count length-two walks through the previous records.
    vector<int> direct(n), common(n), closest(n), prior(n);
    int previous = j, preceding = 0;
    vector<int> overlap(n), strongest(n), voter(n), focus(n), count1(n);
    int firstLinks = 0, high = 0;
    bool asc = (mode & 16);
    for (int step = 0; step < j; ++step) {
      int i = asc ? step : j - 1 - step;
      Features x;
      x.add(0);
      int gap = loggap(j - i);
      int since = loggap(previous == j ? j - i : abs(previous - i));
      int num = min(12, int(h.contacts[j].size()));
      int recency = h.last[i] < 0 ? 15 : loggap(j - h.last[i]);
      int past = loggap(h.contacts[i].size());
      int rank = source ? (*source)[j][i] : 0;
      if (mode >= 1) {
        x.add(1, gap);
        x.add(2, since);
        x.add(3, num);
        x.add(4, loggap(j));
        x.add(5, 16 * since + num);
      }
      // Degree and time since the last appearance of i.
      if (mode & 2) {
        x.add(6, past);
        x.add(7, recency);
        x.add(8, 16 * recency + past);
        x.add(9, 16 * num + recency);
        x.add(10, 16 * gap + recency);
        if (h.last[i] >= 0)
          x.add(11, 16 * (h.known[i][h.last[i]] - 1) + recency);
      }
      if (mode & 4) {
        int a = min(15, direct[i]), b = min(15, common[i]);
        x.add(12, a);
        x.add(13, b);
        x.add(14, 16 * a + b);
        x.add(15, 16 * min(15, b) + past);
        x.add(16, 16 * min(15, b) + num);
        x.add(17, 16 * min(15, a) + gap);
        x.add(18, 16 * min(15, a) + since);
        x.add(19, 16 * min(15, b) + since);
        if (a)
          x.add(20, 16 * (closest[i] - 1) + (preceding - 1));
        if (b)
          x.add(21, 16 * (prior[i] - 1) + (preceding - 1));
      }
      // Earlier Entities sharing the most contacts with this prefix.
      if (mode & 8) {
        int v = loggap(strongest[i]);
        x.add(30, v);
        x.add(31, 16 * v + past);
        x.add(32, 16 * v + recency);
        x.add(33, 16 * v + loggap(high));
        x.add(34, min(10, firstLinks) * 16 + loggap(num));
        x.add(35, 16 * v + min(15, firstLinks));
        if (v) {
          x.add(36, 16 * v + (voter[i] - 1));
          x.add(37, 16 * v + focus[i]);
        }
        x.add(38, loggap(count1[i]) * 16 + recency);
        x.add(39, loggap(count1[i]) * 16 + min(15, direct[i]));
        x.add(40, min(15, firstLinks) * 16 + recency);
      }
      // Spend a bit decision on occupancy, then identify the rank
      // of the record by successive tests starting from the lowest.
      if (!bit(0, rank != 0, x))
        continue;
      x.add(24, preceding);
      if (previous < j)
        x.add(25, 16 * (preceding - 1) + since);
      if ((mode & 2) && h.last[i] >= 0) {
        int earlier = h.known[i][h.last[i]] - 1;
        x.add(26, earlier);
        x.add(27, 16 * earlier + max(0, preceding - 1));
      }
      if (mode & 4) {
        x.add(28, closest[i]);
        x.add(29, prior[i]);
      }
      if (mode & 8) {
        x.add(41, voter[i]);
        if (voter[i])
          x.add(42, 16 * (voter[i] - 1) + loggap(strongest[i]));
        x.add(43, loggap(count1[i]));
        if (h.last[i] >= 0)
          x.add(44, 16 * (h.known[i][h.last[i]] - 1) + loggap(count1[i]));
      }
      int value = mode & 64 ? 2 : 1;
      if (!(mode & 32))
        while (value < 16 && !bit(value, rank == value, x))
          ++value;
      h.add(i, j, value);
      if (mode & 4) {
        for (int k : h.contacts[i]) {
          if (k >= j)
            continue;
          if (asc ? k > i : k < i) {
            ++direct[k];
            closest[k] = h.known[i][k];
          }
          ++overlap[k];
          high = max(high, overlap[k]);
          for (int r : h.contacts[k]) {
            if (asc ? (r <= i || r >= j) : r >= i)
              continue;
            if (overlap[k] >= strongest[r]) {
              strongest[r] = overlap[k];
              voter[r] = h.known[k][r];
              focus[r] = loggap(j - k);
            }
            if (h.known[k][r] == 1)
              ++count1[r];
            ++common[r];
            prior[r] = h.known[k][r];
          }
        }
      }
      firstLinks += value == 1;
      previous = i;
      preceding = value;
    }
  }
  c.finish();
  return move(h.known);
}

Table distances(const Table &records) {
  int n = records.size();
  vector<vector<int>> links(n);
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j)
      if (records[i][j] == 1)
        links[i].push_back(j);
  Table answers(n, Bytes(n, 16));
  vector<int> q(n);
  for (int i = 0; i < n; ++i) {
    auto &row = answers[i];
    row[i] = 0;
    q[0] = i;
    int end = 1;
    for (int s = 0; s < end; ++s) {
      int u = q[s];
      if (row[u] >= 15)
        break;
      for (int k : links[u])
        if (row[k] == 16) {
          q[end++] = k;
          row[k] = 1 + row[u];
        }
    }
  }
  return answers;
}
Table records(const Table &ranks) {
  Table d = distances(ranks);
  for (size_t i = 0; i < d.size(); ++i)
    for (size_t j = 0; j < d.size(); ++j) {
      if (ranks[i][j] == 1 || ranks[i][j] != d[i][j])
        d[i][j] = ranks[i][j];
      else
        d[i][j] = 0;
    }
  return d;
}
void verify(const Table &model, const Table &ranks) {
  auto d = distances(model);
  for (size_t i = 0; i < d.size(); ++i)
    for (size_t j = i + 1; j < d.size(); ++j)
      check((model[i][j] ? model[i][j] : d[i][j]) == ranks[i][j]);
}
int main(int argc, char **argv) {
  check(argc == 3 || argc == 4);
  if (argc == 4 && string(argv[1]) == "decode") {
    auto saved = readFile(argv[2]);
    check(saved.size() >= 7 &&
          string(saved.begin(), saved.begin() + 4) == "GM01" && saved[6] < 32);
    int n = saved[4] + 256 * saved[5];
    check(n > 1 && n <= 6200);
    Table rec = transcode(saved);
    auto d = distances(rec);
    Bytes output = {'S', 'R', '0', '1', Byte(n), Byte(n / 256), 0, 0, 16, 4};
    int pos = 0;
    for (int i = 0; i < n; ++i)
      for (int j = i + 1; j < n; ++j) {
        int value = rec[i][j] ? rec[i][j] : d[i][j];
        if ((pos & 1) == 0)
          output.push_back(value - 1);
        else
          output.back() |= (value - 1) << 4;
        ++pos;
      }
    ofstream f(argv[3], ios::binary);
    f.write(reinterpret_cast<const char *>(output.data()), output.size());
    f.close();
    check(bool(f));
    return 0;
  }
  auto data = readFile(argv[1]);
  check(data.size() >= 10 && string(data.begin(), data.begin() + 4) == "SR01" &&
        data[8] == 16 && data[9] == 4 && data[6] == 0 && data[7] == 0);
  int n = data[4] + 256 * data[5];
  check(n > 1 && n <= 6200 &&
        data.size() == size_t(10 + (n * (n - 1) + 3) / 4));
  int seed = argc == 4 ? stoi(argv[3]) : 0;
  vector<int> perm(n);
  iota(perm.begin(), perm.end(), 0);
  if (seed) {
    mt19937 g(seed);
    shuffle(perm.begin(), perm.end(), g);
  }
  Table ranks(n, Bytes(n));
  size_t k = 0;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j, ++k) {
      int a = perm[i], b = perm[j];
      ranks[a][b] = ranks[b][a] =
          1 + ((data[10 + k / 2] >> (4 * (k % 2))) & 15);
    }
  auto rec = records(ranks);
  cout << "seed,mode,bytes\n";
  auto run = [&](int mode, const Table &src) {
    Bytes bytes = {'G', 'M', '0', '1', Byte(n), Byte(n / 256), Byte(mode)};
    transcode(bytes, &src);
    auto p = filesystem::path(argv[2]) /
             (to_string(seed) + "-" + to_string(mode) + ".bin");
    ofstream(p, ios::binary).write((char *)bytes.data(), bytes.size());
    auto saved = readFile(p);
    check(saved == bytes);
    auto decoded = transcode(saved);
    check(decoded == src);
    cout << seed << ',' << mode << ',' << saved.size() << endl;
    return decoded;
  };
  for (int mode : {0, 1, 3, 5, 7, 15, 31})
    verify(run(mode, rec), ranks);
  Table edges = rec, overrides = rec;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j) {
      if (rec[i][j] == 1)
        overrides[i][j] = 0;
      else
        edges[i][j] = 0;
    }
  Table decoded = run(15 | 32, edges), other = run(15 | 64, overrides);
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j)
      decoded[i][j] += other[i][j];
  verify(decoded, ranks);
}
