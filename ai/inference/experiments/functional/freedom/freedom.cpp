// Recover constraints on the lengths of disjoint pairs from complete individual answers.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;

void check(bool yes) {
    if (!yes)
        throw runtime_error("Invalid input or failed verification");
}

struct Groups {
    vector<int> parent;
    explicit Groups(int n) : parent(n, -1) {}
    int root(int i) {
        if (parent[i] < 0)
            return i;
        return parent[i] = root(parent[i]);
    }
    void join(int i, int j) {
        i = root(i);
        j = root(j);
        if (i == j)
            return;
        if (parent[i] > parent[j])
            swap(i, j);
        parent[i] += parent[j];
        parent[j] = i;
    }
};

template <class Rank> void analyze(const string &file, int n, int cap, Rank rank) {
    // A slot for (Entity, rank) represents every pair at this rank in its row.
    const int size = n * cap;
    Groups groups(size);
    vector<int> count(size);
    for (int a = 0, i = 0; a < n; ++a)
        for (int b = a + 1; b < n; ++b, ++i) {
            int r = rank(i);
            check(r >= 0 && r < cap);
            groups.join(n * r + a, n * r + b);
            ++count[n * r + a];
            ++count[n * r + b];
        }
    vector<int> weight(size), low(size, 1), high(size, cap), last(n, -1);
    vector<vector<int>> after(size);
    for (int i = 0; i < size; ++i)
        if (count[i]) {
            int a = i % n, v = groups.root(i);
            weight[v] += count[i];
            if (last[a] >= 0) {
                after[last[a]].push_back(v);
                low[v] = max(low[v], low[last[a]] + 1);
            }
            last[a] = v;
        }
    for (int i = size - 1; i >= 0; --i)
        for (int j : after[i])
            high[i] = min(high[i], high[j] - 1);
    int height = *max_element(low.begin(), low.end());
    for (int &x : high)
        x -= cap - height;
    int flexible = 0, changed = 0, previous = -1, parts = 0, largest = 0;
    bool unique = true;
    double lower = 0;
    vector<int> buckets(cap);
    for (int i = 0; i < size; ++i)
        if (weight[i]) {
            check(weight[i] % 2 == 0 && low[i] <= i / n + 1 &&
                  i / n + 1 <= high[i] + cap - height);
            flexible += (low[i] < high[i]) * (weight[i] / 2);
            changed += (low[i] != i / n + 1) * (weight[i] / 2);
            largest = max(largest, weight[i] / 2);
            if (previous >= 0 && find(after[previous].begin(), after[previous].end(), i) ==
                                     after[previous].end())
                unique = false;
            previous = i;
            ++parts;
            lower += log2(++buckets[i / n]);
            for (int j : after[i])
                check(low[j] > low[i] && high[j] > high[i]);
        }

    // Count permissible choices when the coupled blocks are small.
    Groups pieces(size);
    for (int i = 0; i < size; ++i)
        if (weight[i] && low[i] < high[i])
            for (int j : after[i])
                if (low[j] < high[j] && low[j] <= high[i])
                    pieces.join(i, j);
    map<int, vector<int>> blocks;
    for (int i = 0; i < size; ++i)
        if (weight[i] && low[i] < high[i])
            blocks[pieces.root(i)].push_back(i);
    double bits = 0;
    for (auto &[first, group] : blocks) {
        int k = group.size();
        if (k > 10 || height > 16) {
            bits = -1;
            break;
        }
        vector<int> need(k);
        for (int i = 0; i < k; ++i)
            for (int j = 0; j < k; ++j) {
                const auto &edges = after[group[i]];
                if (find(edges.begin(), edges.end(), group[j]) != edges.end())
                    need[j] |= 1 << i;
            }
        vector<uint64_t> ways(1 << k);
        ways[0] = 1;
        for (int r = 1; r <= height; ++r) {
            vector<uint64_t> next(1 << k);
            for (int done = 0; done < (1 << k); ++done)
                if (ways[done]) {
                    int ready = 0, must = 0;
                    for (int i = 0; i < k; ++i)
                        if (!(done & (1 << i))) {
                            const int v = group[i];
                            if (low[v] <= r && !(need[i] & ~done))
                                ready |= 1 << i;
                            if (high[v] <= r)
                                must |= 1 << i;
                        }
                    for (int sub = ready;; sub = (sub - 1) & ready) {
                        if (!(must & ~sub))
                            next[done | sub] += ways[done];
                        if (!sub)
                            break;
                    }
                }
            ways.swap(next);
        }
        check(ways.back() > 0);
        bits += log2(ways.back());
    }
    cout << file << ',' << n << ',' << cap << ',' << height << ',' << parts << ',' << largest
         << ',' << unique << ',' << flexible << ',' << changed << ',' << fixed
         << setprecision(3) << bits << ',' << lower << '\n';
}

void input(const string &file) {
    ifstream input(file, ios::binary);
    if (file.ends_with(".txt")) {
        vector<int> ranks;
        int r;
        while (input >> r)
            ranks.push_back(r);
        check(ranks.size() == 7140);
        int cap = *max_element(ranks.begin(), ranks.end()) + 1;
        check(cap <= 500);
        analyze(file, 120, cap, [&](int i) { return ranks[i]; });
        return;
    }
    array<uint8_t, 10> h{};
    input.read(reinterpret_cast<char *>(h.data()), h.size());
    check(string(h.begin(), h.begin() + 4) == "SR01" && h[8] == 16 && h[9] == 4);
    const int n = h[4] + 256 * h[5];
    check(n >= 3 && n < 20000 && h[6] == 0 && h[7] == 0);
    vector<uint8_t> data((n * (n - 1) / 2 + 1) / 2);
    input.read(reinterpret_cast<char *>(data.data()), data.size());
    check(input.good() && input.peek() == EOF);
    analyze(file, n, 16, [&](int i) { return (data[i / 2] >> (4 * (i % 2))) & 15; });
}
int main(int argc, char **argv) {
    cout << "file,entities,cap,height,groups,largest_group,unique_order,variable_pairs,changed_"
            "earliest,log2_assignments,log2_order_bound\n";
    for (int i = 1; i < argc; ++i)
        input(argv[i]);
}
