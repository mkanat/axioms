// Compare CPU algorithms for recovering local ranks. See cpu.md.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <immintrin.h>
#include <iostream>
#include <limits>
#include <numeric>
#include <omp.h>
#include <stdexcept>
#include <string>
#include <vector>

using Matrix = std::vector<int>;
using Count = std::int64_t;
// Direct compares both ways. For a separate count of distinct questions,
// divide just the direct part by two, leaving pivot comparisons unchanged.
#ifdef DISTINCT_QUESTIONS
constexpr int divisor = 2;
#else
constexpr int divisor = 1;
#endif
enum class Method { Direct, Merge, Reuse, Pivot, Hybrid };
constexpr std::array names{"direct", "merge", "reuse", "pivot", "hybrid"};

struct Worker {
  const int n;
  Matrix ids, tmp, hi, equal, next, tail;
  const int *values;
  int *out;
  Count questions = 0;

  Worker(int width)
      : n(width), ids(n), tmp(n), hi(n), equal(n), next(n), tail(n) {}

  // Each output entry sees the row independently, as in the direct GPU kernel.
  void direct(int a) {
    for (int i = 0; i < n; ++i) {
      if (i == a)
        continue;
      int count = 0;
#pragma omp simd reduction(+ : count)
      for (int j = 0; j < n; ++j)
        count += values[j] < values[i];
      out[i] = count;
    }
    questions += Count(n - 1) * (n - 2) / divisor;
  }

  // Each sorted entry represents one tie group, held in a linked list.
  template <bool reuse>
  int merge(int *data, int size, const int *ranks, int a, int completed) {
    if (size == 1)
      return 1;
    int mid = size / 2;
    int left = merge<reuse>(data, mid, ranks, a, completed);
    int right = mid + merge<reuse>(data + mid, size - mid, ranks, a, completed);
    int i = 0, j = mid, k = 0;
    while (i < left && j < right) {
      int b = data[i], c = data[j];
      int answer = 2;
      if constexpr (reuse) {
        if (b < completed && c < completed) {
          auto compare = [](int x, int y) { return (x > y) - (x < y); };
          int x = compare(ranks[b * n + a], ranks[b * n + c]);
          int y = compare(ranks[c * n + b], ranks[c * n + a]);
          if (x * y >= 0)
            answer = x ? x : y;
        }
      }
      if (answer == 2) {
        ++questions;
        answer = (values[b] > values[c]) - (values[b] < values[c]);
      }
      tmp[k++] = answer <= 0 ? b : c;
      i += answer <= 0;
      j += answer >= 0;
      if (!answer) {
        next[tail[b]] = c;
        tail[b] = tail[c];
      }
    }
    while (i < left)
      tmp[k++] = data[i++];
    while (j < right)
      tmp[k++] = data[j++];
    std::copy_n(tmp.data(), k, data);
    return k;
  }

  // Compare to the first member, keeping both partitions in label order.
  // Each active lane contributes one ternary answer. The algorithm sees
  // only the two comparison masks.
  template <bool hybrid> void partition(int *data, int len, int offset) {
    if (len < 2) {
      if (len)
        out[data[0]] = offset;
      return;
    }
    if constexpr (hybrid) {
      if (len <= 16) {
        auto valid = __mmask16((1u << len) - 1);
        auto indices = _mm512_maskz_loadu_epi32(valid, data);
        auto keys = _mm512_mask_i32gather_epi32(_mm512_setzero_si512(), valid,
                                                indices, values, 4);
        for (int j = 0; j < len; ++j) {
          auto less = _mm512_mask_cmplt_epi32_mask(
              valid, keys, _mm512_set1_epi32(values[data[j]]));
          out[data[j]] = offset + std::popcount(less);
        }
        questions += Count(len) * (len - 1) / divisor;
        return;
      }
    }
    int l = 0, h = 0, e = 0;
    auto pivot = _mm512_set1_epi32(values[data[0]]);
    for (int i = 1; i < len; i += 16) {
      auto active = __mmask16((1u << std::min(16, len - i)) - 1);
      auto indices = _mm512_maskz_loadu_epi32(active, data + i);
      auto keys = _mm512_mask_i32gather_epi32(_mm512_setzero_si512(), active,
                                              indices, values, 4);
      auto low = _mm512_mask_cmplt_epi32_mask(active, keys, pivot);
      auto high = _mm512_mask_cmpgt_epi32_mask(active, keys, pivot);
      auto same = __mmask16(active & ~(low | high));
      _mm512_mask_compressstoreu_epi32(tmp.data() + l, low, indices);
      _mm512_mask_compressstoreu_epi32(hi.data() + h, high, indices);
      _mm512_mask_compressstoreu_epi32(equal.data() + e, same, indices);
      l += std::popcount(low);
      h += std::popcount(high);
      e += std::popcount(same);
    }
    questions += len - 1;
    out[data[0]] = offset + l;
    for (int i = 0; i < e; ++i)
      out[equal[i]] = offset + l;
    std::copy_n(tmp.data(), l, data);
    std::copy_n(hi.data(), h, data + l);
    partition<hybrid>(data, l, offset);
    partition<hybrid>(data + l, h, offset + l + e + 1);
  }

  template <Method method>
  void run(const Matrix &input, Matrix &ranks, int a, int completed) {
    values = input.data() + a * n;
    out = ranks.data() + a * n;
    out[a] = -1;
    if constexpr (method == Method::Direct) {
      direct(a);
    } else {
      for (int i = 0; i < n - 1; ++i)
        ids[i] = i + (i >= a);
      if constexpr (method == Method::Merge || method == Method::Reuse) {
        std::fill(next.begin(), next.end(), -1);
        std::iota(tail.begin(), tail.end(), 0);
        int groups = merge<method == Method::Reuse>(ids.data(), n - 1,
                                                    ranks.data(), a, completed);
        int rank = 0;
        for (int i = 0; i < groups; ++i) {
          int start = rank;
          for (int j = ids[i]; j != -1; j = next[j]) {
            out[j] = start;
            ++rank;
          }
        }
      } else {
        partition<method == Method::Hybrid>(ids.data(), n - 1, 0);
      }
    }
  }
};

template <Method method>
Count solve(int n, const Matrix &input, Matrix &result) {
  Count total = 0;
  int block = method == Method::Reuse ? 32 : n;
#pragma omp parallel reduction(+ : total)
  {
    Worker worker(n);
    for (int first = 0; first < n; first += block) {
      // The implicit barrier completes earlier rows before reuse.
#pragma omp for schedule(static)
      for (int a = first; a < std::min(first + block, n); ++a)
        worker.run<method>(input, result, a, first);
    }
    total += worker.questions;
  }
  return total;
}

Matrix reference(int n, const Matrix &input) {
  Matrix expected(input.size(), -1), row(n - 1);
  for (int a = 0; a < n; ++a) {
    auto x = input.data() + a * n;
    if (x[a] != std::numeric_limits<int>::max())
      throw std::runtime_error("bad diagonal");
    for (int b = 0; b < n; ++b)
      if (b != a) {
        if (x[b] == x[a])
          throw std::runtime_error("reserved sentinel");
        row[b - (b > a)] = x[b];
      }
    std::sort(row.begin(), row.end());
    for (int b = 0; b < n; ++b)
      if (b != a)
        expected[a * n + b] =
            std::lower_bound(row.begin(), row.end(), x[b]) - row.begin();
  }
  return expected;
}

int main(int argc, char **argv) {
  if (argc < 4) {
    std::cerr << "usage: cpu N REPETITIONS matrix.bin [...]\n";
    return 2;
  }
  int n = std::stoi(argv[1]), reps = std::stoi(argv[2]);
  if (n < 2 || n > 32768 || reps < 1)
    return 2;
  static_assert(sizeof(int) == 4 && std::endian::native == std::endian::little);
  Matrix input(n * n), ranks(n * n);
  std::array methods{solve<Method::Direct>, solve<Method::Merge>,
                     solve<Method::Reuse>, solve<Method::Pivot>,
                     solve<Method::Hybrid>};
  std::cout << "path,threads,method,run,questions,ms\n";
  for (int file = 3; file < argc; ++file) {
    std::ifstream stream(argv[file], std::ios::binary);
    if (!stream.read(reinterpret_cast<char *>(input.data()),
                     sizeof(int) * input.size()) ||
        stream.peek() != EOF)
      throw std::runtime_error("bad input file size");
    Matrix expected = reference(n, input);
    for (int run = 0; run <= reps; ++run) {
      for (unsigned i = 0; i < methods.size(); ++i) {
        unsigned m = (i + run) % methods.size();
        std::fill(ranks.begin(), ranks.end(), -2);
        auto start = std::chrono::steady_clock::now();
        Count q = methods[m](n, input, ranks);
        double ms = std::chrono::duration<double, std::milli>(
                        std::chrono::steady_clock::now() - start)
                        .count();
        if (ranks != expected)
          throw std::runtime_error("wrong answer");
        if (run)
          std::cout << argv[file] << ',' << omp_get_max_threads() << ','
                    << names[m] << ',' << run << ',' << q << ',' << ms << '\n';
      }
    }
  }
}
