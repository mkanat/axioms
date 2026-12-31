// Read signed positions from the original case-folded article indices.
// Each request consists of a forbidden three-token anchor and a proposed
// span. Return up to two occurrences outside paragraphs with that anchor,
// using at most one witness per training article.
#include "index.hpp"

int main(int argc, char **argv) {
    if (argc < 5)
        throw std::runtime_error("Expected an input, output, page table and indices");
    Requests requests(argv[1]);
    Mapping pages(argv[3]);
    Id first = 0;
    for (int j = 4; j < argc; ++j) {
        Index index(argv[j], requests, first);
        size_t skipped = 0;
        for (auto &q : requests.cases) {
            if (q.places.size() == 2) {
                ++skipped;
                continue;
            }
            index.observe(q, pages.contents);
        }
        first += index.starts.contents.size() - 1;
        std::cout << argv[j] << " visited " << requests.cases.size() - skipped << std::endl;
    }
    if (first != pages.contents.back())
        throw std::runtime_error("Index coverage mismatch");
    std::ofstream output(argv[2]);
    for (const auto &q : requests.cases) {
        output << q.places.size();
        for (auto p : q.places)
            output << ' ' << p.page << ' ' << p.paragraph << ' ' << p.start;
        output << '\n';
    }
    output.close();
    return !output;
}
