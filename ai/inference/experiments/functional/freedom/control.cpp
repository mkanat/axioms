// Seek an integer-line formula that preserves answers, given only a rank table.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>

using namespace std;
using Table = vector<vector<int>>;

void check(bool yes) {
    if (!yes)
        throw runtime_error("Failed verification");
}

// For pairs at a fixed gap d, each connected component is a chain of
// coordinates of a single residue modulo d. Order these chains independently.
Table generate(int n, mt19937 &rng) {
    vector<int> id(n);
    iota(id.begin(), id.end(), 0);
    shuffle(id.begin(), id.end(), rng);
    Table ranks(n, vector<int>(n));
    int count = 0;
    double bits = 0;
    for (int d = 1; d < n; ++d) {
        int k = min(d, n - d);
        vector<int> labels(k);
        iota(labels.begin(), labels.end(), count + 1);
        shuffle(labels.begin(), labels.end(), rng);
        for (int x = 0; x < n - d; ++x) {
            int i = id[x], j = id[x + d];
            ranks[i][j] = ranks[j][i] = labels[x % d];
        }
        for (int j = 1; j <= k; ++j)
            bits += log2(j);
        count += k;
    }
    cout << "ranks " << count << ", floor(log2(orderings)) " << int(bits) << '\n';
    return ranks;
}

// Candidate file holds the coordinate width, which specifies n, followed by
// little-endian bit fields. The sole function in this format is absolute gap.
vector<uint8_t> learn(const Table &ranks, int width) {
    int n = ranks.size();
    for (const auto &row : ranks) {
        vector<int> ids(n);
        iota(ids.begin(), ids.end(), 0);
        sort(ids.begin(), ids.end(), [&](int a, int b) { return row[a] < row[b]; });
        bool endpoint = true;
        for (int i = 1; i < n; ++i)
            if (row[ids[i]] == row[ids[i - 1]])
                endpoint = false;
        if (!endpoint)
            continue;
        vector<uint8_t> file(1 + (n * width + 7) / 8);
        file[0] = width;
        for (int i = 0; i < n; ++i)
            for (int b = 0; b < width; ++b) {
                int p = ids[i] * width + b;
                file[1 + p / 8] |= ((i >> b) & 1) << (p % 8);
            }
        return file;
    }
    return {};
}

int coordinate(const vector<uint8_t> &file, int id) {
    int width = file.at(0), x = 0;
    for (int b = 0; b < width; ++b) {
        int p = id * width + b;
        x |= ((file.at(1 + p / 8) >> (p % 8)) & 1) << b;
    }
    return x;
}

// Every row's ranks must be strictly increasing as a function of the predicted
// gap. A single disagreement, including a lost or spurious tie, rejects it.
bool verify(const Table &ranks, const vector<uint8_t> &file) {
    if (file.empty())
        return false;
    int n = 1 << file.at(0);
    check(n == int(ranks.size()));
    int changed = 0;
    for (int a = 0; a < n; ++a) {
        vector<int> original(n, -1);
        for (int b = 0; b < n; ++b)
            if (a != b) {
                int gap = abs(coordinate(file, a) - coordinate(file, b));
                int &r = original[gap];
                if (!gap || (r != -1 && r != ranks[a][b]))
                    return false;
                r = ranks[a][b];
                changed += (r != gap);
            }
        int last = 0;
        for (int r : original)
            if (r != -1) {
                if (r <= last)
                    return false;
                last = r;
            }
    }
    cout << "description bytes " << file.size() << ", changed pairs " << changed / 2 << '\n';
    return true;
}

int main() {
    mt19937 rng(31415);
    for (int bits : {5, 8, 10}) {
        Table ranks = generate(1 << bits, rng);
        auto file = learn(ranks, bits);
        check(verify(ranks, file));
        // Collapse a comparison at an endpoint to ensure the checker catches it.
        int endpoint = 0;
        while (coordinate(file, endpoint))
            ++endpoint;
        int a = (endpoint + 1) % ranks.size(), b = (endpoint + 2) % ranks.size();
        ranks[endpoint][a] = ranks[a][endpoint] = ranks[endpoint][b];
        check(!verify(ranks, file));
    }
}
