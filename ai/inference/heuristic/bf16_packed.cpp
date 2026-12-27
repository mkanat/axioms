// Specialized CPU path for vectors of 128 signs. See bf16.md.
#include <array>
#include <bit>
#include <cstdint>
#include <numeric>
#include <vector>

using Word = std::uint64_t;

extern "C" void rank_signs(int n, int threads, const float *input, int *output) {
    std::vector<Word> low(n), high(n);
#pragma omp parallel num_threads(threads)
    {
#pragma omp for
        for (int i = 0; i < n; ++i) {
            const float *x = input + 128 * i;
            Word a = 0, b = 0;
            for (int k = 0; k < 64; ++k) {
                a |= Word(x[k] > 0) << k;
                b |= Word(x[k + 64] > 0) << k;
            }
            low[i] = a;
            high[i] = b;
        }

        std::vector<int> distance(n);
#pragma omp for
        for (int i = 0; i < n; ++i) {
            const Word a = low[i], b = high[i];
#pragma omp simd
            for (int j = 0; j < n; ++j)
                distance[j] = std::popcount(a ^ low[j]) + std::popcount(b ^ high[j]);

            std::array<int, 129> counts{};
            for (int d : distance)
                ++counts[d];
            --counts[0]; // Remove the query Entity, preserving any duplicate vectors.
            std::exclusive_scan(counts.begin(), counts.end(), counts.begin(), 0);
            int *row = output + std::size_t(i) * n;
            for (int j = 0; j < n; ++j)
                row[j] = counts[distance[j]];
            row[i] = -1;
        }
    }
}
