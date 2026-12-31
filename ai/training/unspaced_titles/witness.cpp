// Record complete spellings at unit boundaries in the inferred training leads.
// The prefix tree only skips strings which cannot affect a requested spelling.
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

struct Node {
    std::array<int, 26> child{};
    int request = -1;
};

struct Use {
    int rows = 0;
    int first = -1, last = -1;
    int changed_left = -1, changed_right = -1;
    std::string left, right;

    void record(int row, const std::string &text, size_t previous, size_t start, size_t end) {
        if (last == row)
            return;
        last = row;
        ++rows;
        if (changed_left >= 0 && changed_right >= 0)
            return;
        std::string before = start ? text.substr(previous, start - previous - 1) : "";
        std::string after =
            end == text.size() ? "" : text.substr(end + 1, text.find(' ', end + 1) - end - 1);
        if (first < 0) {
            first = row;
            left = before;
            right = after;
        }
        if (before != left && changed_left < 0)
            changed_left = row;
        if (after != right && changed_right < 0)
            changed_right = row;
    }
};

struct Requests {
    std::vector<Node> tree{1};
    std::vector<std::map<std::string, Use>> matches;

    void add(const std::string &name) {
        int i = 0;
        for (char ch : name) {
            if (ch < 'a' || ch > 'z')
                throw std::runtime_error("Invalid spelling");
            int letter = ch - 'a';
            if (!tree[i].child[letter]) {
                tree[i].child[letter] = static_cast<int>(tree.size());
                tree.emplace_back();
            }
            i = tree[i].child[letter];
        }
        if (!i || tree[i].request >= 0)
            throw std::runtime_error("Empty or repeated spelling");
        tree[i].request = static_cast<int>(matches.size());
        matches.emplace_back();
    }

    void read(int row, std::string &text) {
        for (char &ch : text) {
            if ('A' <= ch && ch <= 'Z')
                ch += 'a' - 'A';
            if (ch != ' ' && (ch < 'a' || ch > 'z'))
                throw std::runtime_error("Nonletter in training");
        }
        size_t previous = 0;
        for (size_t start = 0; start < text.size();) {
            int i = 0;
            for (size_t j = start;; ++j) {
                if (j == text.size() || text[j] == ' ') {
                    int id = tree[i].request;
                    if (id >= 0) {
                        matches[id][text.substr(start, j - start)].record(row, text, previous,
                                                                          start, j);
                    }
                    if (j == text.size())
                        break;
                } else {
                    i = tree[i].child[text[j] - 'a'];
                    if (!i)
                        break;
                }
            }
            previous = start;
            size_t next = text.find(' ', start);
            if (next == std::string::npos)
                break;
            start = next + 1;
        }
    }
};

int main(int argc, char **argv) {
    if (argc != 4)
        throw std::runtime_error("Expected SPELLINGS TRAIN OUTPUT");
    std::ifstream queries(argv[1]), training(argv[2]);
    if (!queries || !training)
        throw std::runtime_error("Missing inputs");
    Requests index;
    std::string line;
    while (std::getline(queries, line))
        index.add(line);
    int rows = 0;
    while (std::getline(training, line))
        index.read(rows++, line);
    if (!training.eof() || !queries.eof())
        throw std::runtime_error("Input read failed");
    std::ofstream out(argv[3]);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    for (const auto &forms : index.matches) {
        for (const auto &[words, use] : forms) {
            out << words << '\t' << use.rows << '\t' << use.first << '\t' << use.changed_left
                << '\t' << use.changed_right << '\n';
        }
    }
    out.close();
    std::cout << rows << " training rows, " << index.matches.size() << " spellings\n";
}
