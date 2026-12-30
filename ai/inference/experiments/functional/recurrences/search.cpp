// Find exact periods and polynomial recurrences in short or long integer lists.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;

using Seq = vector<int64_t>;
using Row = vector<unsigned>;
constexpr unsigned prime = 65521;

// A shift p works if and only if the prefix of length n-p is also a suffix.
int period(const Seq &a) {
  vector<int> border(a.size());
  for (size_t i = 1; i < a.size(); ++i) {
    int j = border[i - 1];
    while (j && a[i] != a[j])
      j = border[j - 1];
    border[i] = j + (a[i] == a[j]);
  }
  int p = int(a.size()) - border.back();
  for (int i = p; i < int(a.size()); ++i)
    assert(a[i] == a[i % p]);
  return p;
}

unsigned inverse(unsigned x) {
  assert(x);
  unsigned v = 1;
  for (unsigned e = prime - 2; e; e >>= 1, x = x * x % prime)
    if (e & 1)
      v = v * x % prime;
  return v;
}

// Reduce to echelon form and, when the nullspace is one dimensional, return
// its generator with the free variable set to 1.
pair<int, Row> eliminate(vector<Row> &a) {
  int w = a[0].size(), h = a.size();
  vector<int> pivot;
  int free = -1;
  for (int j = 0; j < w; ++j) {
    int k = pivot.size(), i = k;
    while (i < h && !a[i][j])
      ++i;
    if (i == h) {
      free = j;
      continue;
    }
    swap(a[k], a[i]);
    auto inv = inverse(a[k][j]);
    for (int t = j; t < w; ++t)
      a[k][t] = a[k][t] * inv % prime;
    for (i = k + 1; i < h; ++i) {
      unsigned f = prime - a[i][j];
      for (int t = j; t < w; ++t)
        a[i][t] = (a[i][t] + f * a[k][t]) % prime;
    }
    pivot.push_back(j);
  }
  int rank = pivot.size();
  if (rank != w - 1)
    return {rank, {}};
  Row solution(w);
  solution[free] = 1;
  for (int i = rank - 1; i >= 0; --i) {
    unsigned sum = 0;
    for (int j = pivot[i] + 1; j < w; ++j)
      sum = (sum + a[i][j] * solution[j]) % prime;
    solution[pivot[i]] = (prime - sum) % prime;
  }
  return {rank, solution};
}

// Columns are 1 (if affine), a_i, ..., a_{i+r}, then the same block
// multiplied by i, ..., i^d. The quadratic test adds all pair products.
vector<Row> equations(const Seq &a, int r, int d, bool affine, bool quadratic) {
  int w = (r + 1 + affine) * (d + 1) + (quadratic ? (r + 1) * (r + 2) / 2 : 0);
  int available = a.size() - r;
  int h = min(2 * w, available);
  vector<Row> mat(h);
  for (int i = 0; i < h; ++i) {
    auto &row = mat[i];
    int index = affine ? int((int64_t(i) * 15485863) % available)
                       : (available - h) / 2 + i;
    unsigned power = 1;
    for (int e = 0; e <= d; ++e) {
      if (affine)
        row.push_back(power);
      for (int j = 0; j <= r; ++j)
        row.push_back(power * (unsigned)(a[index + j] % prime) % prime);
      power = power * (index % prime) % prime;
    }
    if (quadratic) {
      for (int j = 0; j <= r; ++j)
        for (int k = 0; k <= j; ++k)
          row.push_back(row[j + 1] * row[k + 1] % prime);
    }
    assert(int(row.size()) == w);
  }
  return mat;
}

// Obtain small integer coefficients, and require exact generation of
// every term beyond the initial r. This routine only handles the controls.
vector<int> recover(const Seq &a, int r, int d, const Row &solution) {
  if (solution.empty())
    return {};
  for (unsigned scale = 1; scale <= 16; ++scale) {
    vector<int> coeff;
    for (unsigned v : solution) {
      int x = v * scale % prime;
      coeff.push_back(x > int(prime / 2) ? x - int(prime) : x);
    }
    Seq decoded(a.begin(), a.begin() + r);
    for (int i = 0; i + r < int(a.size()); ++i) {
      __int128 sum = 0, last = 0, power = 1;
      for (int e = 0; e <= d; ++e) {
        for (int j = 0; j < r; ++j)
          sum += power * coeff[e * (r + 1) + j] * decoded[i + j];
        last += power * coeff[e * (r + 1) + r];
        power *= i;
      }
      if (!last || sum + last * a[i + r])
        break;
      decoded.push_back(-sum / last);
    }
    if (decoded == a)
      return coeff;
  }
  return {};
}

void controls(string name, const Seq &a) {
  int p = period(a);
  for (int r = 1; r <= 64 && r < int(a.size()) / 2; ++r) {
    for (int d = 0; d <= 1; ++d) {
      auto mat = equations(a, r, d, false, false);
      auto [rank, sol] = eliminate(mat);
      auto result = recover(a, r, d, sol);
      if (result.empty())
        continue;
      cout << name << ',' << a.size() << ',' << p << ",homogeneous," << r << ','
           << d << ',' << mat[0].size() << ',' << rank << ',';
      for (unsigned j = 0; j < result.size(); ++j)
        cout << (j ? " " : "") << result[j];
      cout << endl;
      return;
    }
  }
  assert(false);
}

// Sort suffixes, then find the longest common prefix followed by two
// different actual values. The unique zero sentinel sorts before every rank.
void memory_test(const Seq &a, string name, ostream &out) {
  int N = a.size(), n = N + 1;
  vector<int> order(n), cls(n), tmp(n), count(n);
  copy(a.begin(), a.end(), cls.begin());
  for (int x : cls)
    ++count[x];
  for (int x = 1; x <= 16; ++x)
    count[x] += count[x - 1];
  for (int i = n - 1; i >= 0; --i)
    order[--count[cls[i]]] = i;
  int classes = 17;
  for (int step = 1; step < n && classes < n; step *= 2) {
    auto advance = [&](int i) {
      return i + step >= n ? i + step - n : i + step;
    };
    fill_n(count.begin(), classes, 0);
    for (int i = 0; i < n; ++i) {
      int j = order[i] - step;
      if (j < 0)
        j += n;
      tmp[i] = j;
      ++count[cls[j]];
    }
    for (int j = 1; j < classes; ++j)
      count[j] += count[j - 1];
    for (int i = n - 1; i >= 0; --i)
      order[--count[cls[tmp[i]]]] = tmp[i];
    classes = 1;
    tmp[order[0]] = 0;
    for (int i = 1; i < n; ++i) {
      int l = order[i - 1], r = order[i];
      classes += cls[l] != cls[r] || cls[advance(l)] != cls[advance(r)];
      tmp[r] = classes - 1;
    }
    cls.swap(tmp);
  }
  assert(classes == n && order[0] == N);
  int h = 0, best = -1, l = -1, r = -1;
  for (int i = 0; i < N; ++i) {
    assert(order[cls[i]] == i);
    int j = order[cls[i] - 1];
    while (max(i, j) + h < N && a[i + h] == a[j + h])
      ++h;
    assert(j + h == N || (i + h < N && a[j + h] < a[i + h]));
    tmp[cls[i]] = h;
    if (h > best && max(i, j) + h < N) {
      best = h;
      l = j;
      r = i;
    }
    if (h)
      --h;
  }
  assert(best >= 0 &&
         equal(a.begin() + l, a.begin() + l + best, a.begin() + r));
  int memory = best + 1, distinct = 0;
  for (int i = 1; i < n; ++i)
    if (order[i] + memory < N &&
        (tmp[i] < memory || order[i - 1] + memory == N))
      ++distinct;
  out << name << ',' << memory << ',' << l << ',' << r << ',' << a[l + best]
      << ',' << a[r + best] << ',' << distinct << endl;
}

int main(int argc, char **argv) {
  cout << "file,terms,period,family,order,index_degree,columns,rank_mod_65521,"
          "coefficients"
       << endl;
  Seq mix, central = {1};
  for (int i = 0; i < 1000000; ++i)
    mix.push_back(1 + (i % 11) % 6 + (i % 13) % 6 + (i % 17) % 6);
  for (int i = 1; i < 30; ++i)
    central.push_back(central.back() * (4 * i - 2) / i);
  controls("mixed", mix);
  controls("central_binomial", central);
  assert(argc >= 2);
  ofstream report(argv[1]);
  report << "file,minimum_memory,first_start,second_start,next_first,next_"
            "second,distinct_contexts"
         << endl;
  for (int f = 2; f < argc; ++f) {
    ifstream input(argv[f], ios::binary);
    char header[10];
    input.read(header, 10);
    assert(input && string(header, 4) == "SR01" && header[8] == 16 &&
           header[9] == 4);
    int n = 0;
    for (int j = 7; j >= 4; --j)
      n = 256 * n + (unsigned char)header[j];
    assert(n == 6119);
    Seq a(n * (n - 1) / 2);
    int c = 0;
    for (int i = 0; i < int(a.size()); ++i) {
      if (i % 2 == 0)
        c = input.get();
      assert(c >= 0);
      a[i] = 1 + ((c >> (4 * (i % 2))) & 15);
    }
    auto p = period(a);
    memory_test(a, argv[f], report);
    auto test = [&](int r, int d, bool quadratic) {
      auto mat = equations(a, r, d, true, quadratic);
      auto [rank, sol] = eliminate(mat);
      cout << argv[f] << ',' << a.size() << ',' << p << ','
           << (quadratic ? "quadratic" : "linear") << ',' << r << ',' << d
           << ',' << mat[0].size() << ',' << rank << ',' << endl;
    };
    for (int k = 2; k <= 512; k *= 2)
      test(2048 / k - 2, k - 1, false);
    test(61, 0, true);
  }
}
