// Independent forward scan for full literal paths after a visible suffix.
// Share the input format and low-level mapping, never the position lookups.
#include "../index.hpp"

constexpr std::size_t cells = 1u << 21;
struct Item {
    Words pattern;
    Id offset, next;
};

static Id lane(const Id *p) { return ((p[0] * 24593u + p[1]) * 40507u + p[2]) & (cells - 1); }

static void scan(Requests &q, const Mapping &pages, const Path &root, Id base) {
    Words map(q.words.size(), unknown);
    std::ifstream vocab(root / "words");
    Id code = 0;
    std::string word;
    while (std::getline(vocab, word)) {
        auto it = q.words.find(word);
        if (it != q.words.end())
            map[it->second] = code;
        ++code;
    }
    if (!vocab.eof() || map[0] != unknown)
        throw std::runtime_error("Inconsistent vocabulary");
    map[0] = 0;
    Mapping offsets(root / "counts");
    if (code + 1 != offsets.contents.size())
        throw std::runtime_error("Inconsistent posting counts");
    std::vector<Item> items(q.cases.size());
    Words head(cells, unknown);
    std::vector<unsigned char> starts_here(code);
    for (Id i = 0; i < q.cases.size(); ++i) {
        Query &request = q.cases[i];
        if (request.places.size() == 2)
            continue;
        if (!request.anchor.empty())
            throw std::runtime_error("Expected an unblocked literal path");
        Item &node = items[i];
        for (Id v : request.proposal)
            node.pattern.push_back(map[v]);
        Words &p = node.pattern;
        Id n = p.size() - (p.back() == 0);
        if (n < 3 || std::find(p.begin(), p.begin() + n, 0) != p.begin() + n)
            throw std::runtime_error("Need three visible symbols and optional End");
        if (std::find(p.begin(), p.end(), unknown) != p.end())
            continue;
        auto cost = [&](Id c) { return offsets[c + 1] - offsets[c]; };
        Id rare = 0;
        for (Id j = 1; j < n; ++j)
            if (cost(p[j]) < cost(p[rare]))
                rare = j;
        node.offset = std::min(rare, n - 3);
        starts_here[p[node.offset]] = 1;
        auto &bucket = head[lane(p.data() + node.offset)];
        node.next = bucket;
        bucket = i;
    }

    Mapping text(root / "text");
    Mapping starts(root / "starts");
    if (starts.contents.back() != text.contents.size())
        throw std::runtime_error("Inconsistent text length");
    madvise(const_cast<Id *>(text.contents.data()), text.contents.size_bytes(),
            MADV_SEQUENTIAL);
    Id pg = std::upper_bound(pages.contents.begin(), pages.contents.end(), base) -
            pages.contents.begin() - 1;
    for (Id r = 0; r + 1 < starts.contents.size(); ++r) {
        Id begin = starts[r], end = starts[r + 1];
        while (pages[pg + 1] <= base + r)
            ++pg;
        for (Id p = begin; p + 3 < end; ++p) {
            if (!starts_here[text[p]])
                continue;
            Id key = lane(text.contents.data() + p);
            for (Id j = head[key]; j != unknown; j = items[j].next) {
                auto &proof = q.cases[j].places;
                if (proof.size() == 2 || (!proof.empty() && proof.front().page == pg))
                    continue;
                const auto &entry = items[j];
                if (p < begin + entry.offset)
                    continue;
                const auto first = p - entry.offset;
                const auto &terms = entry.pattern;
                if (first + terms.size() <= end &&
                    std::equal(terms.begin(), terms.end(), text.contents.begin() + first))
                    proof.push_back({pg, base + r, first - begin});
            }
        }
    }
    std::cout << root << " " << starts.contents.size() - 1 << " verified paragraphs"
              << std::endl;
}

int main(int argc, char **argv) {
    if (argc < 5)
        throw std::runtime_error("Expected keys, output, pages and indices");
    Requests requests(argv[1]);
    Mapping pages(argv[3]);
    Id row = 0;
    for (int j = 4; j < argc; ++j) {
        Path root(argv[j]);
        auto rows = std::filesystem::file_size(root / "starts") / sizeof(Id) - 1;
        if (row + rows > pages.contents.back())
            throw std::runtime_error("Bad page boundaries");
        scan(requests, pages, root, row);
        row += rows;
    }
    if (row != pages.contents.back())
        throw std::runtime_error("Missing data");
    std::ofstream out(argv[2]);
    for (const auto &q : requests.cases) {
        out << q.places.size();
        for (const auto &a : q.places)
            out << " " << a.page << " " << a.paragraph << " " << a.start;
        out << "\n";
    }
    out.close();
    return !out;
}
