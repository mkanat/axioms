// Same compressed graph, row layout, and 3-bit answer masks as closure.wgsl.
#include <algorithm>
#include <cstdint>

using U = std::uint32_t;

extern "C" void build(U n, U stride, const U* offsets, const U* edges, U* bits) {
    for (U i = 0; i < n; ++i) {
        U* row = bits + i * stride;
        std::fill_n(row, stride, U(0));
        row[i / 32] = U(1) << (i % 32);
        for (U e = offsets[i]; e < offsets[i + 1]; ++e) {
            const U j = edges[e];
            const U* src = bits + j * stride;
            for (U w = 0; w <= j / 32; ++w) row[w] |= src[w];
        }
    }
}

extern "C" void lookup(U n, U stride, const U* bits, const U* q, U* ans) {
    #pragma omp simd
    for (U i = 0; i < n; ++i) {
        const U a = q[2*i], b = q[2*i + 1];
        const U u = std::max(a, b), v = std::min(a, b);
        const U found = bits[u * stride + v / 32] & (U(1) << (v % 32));
        ans[i] = a == b ? 2 : (found ? (a > b ? 1 : 4) : 7);
    }
}
