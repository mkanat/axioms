// Collect possible occupants of a second interval relative to a transferred origin.
#include "index.hpp"

struct Probe {
    Words omitted, opposite, fixed, edge;
    bool right;

    explicit Probe(const std::string &line, Requests &r) {
        std::array<std::string, 5> parts;
        std::istringstream in(line);
        for (std::string &part : parts)
            if (!std::getline(in, part, '\t'))
                throw std::runtime_error("Missing field in placement query");
        omitted = r.parse(parts[0]);
        opposite = r.parse(parts[2]);
        fixed = r.parse(parts[3]);
        edge = r.parse(parts[4]);
        if ((parts[1] != "1" && parts[1] != "-1") || omitted.size() != 3 ||
            opposite.size() != 1 || fixed.empty() || edge.empty() || edge.size() > 2)
            throw std::runtime_error("Bad placement fields");
        right = parts[1] == "1";
    }

    void visit(Id key, const Index &index, Span pages, Id cap, Id width,
               std::ostream &out) const {
        Words core = index.encode(fixed), outside = index.encode(edge);
        if (std::find(core.begin(), core.end(), unknown) != core.end())
            return;
        auto [where, delta] = index.rare(core);
        if (where.size() > cap) {
            out << key << "\t*\n";
            return;
        }
        Words block = index.encode(omitted);
        const Id other = index.encode(opposite).front();
        const Mapping &t = index.text;
        const Mapping &starts = index.starts;
        const Id m = core.size();
        for (Id p : where) {
            if (p < delta)
                continue;
            Id left = p - delta;
            Id end = left + m;
            if (end > t.contents.size() ||
                !std::equal(core.begin(), core.end(), t.contents.begin() + left))
                continue;
            Id r = std::upper_bound(starts.contents.begin(), starts.contents.end(), p) -
                   starts.contents.begin() - 1;
            Id s = starts[r], e = starts[r+1] - 1;
            if (left < s || end > e)
                throw std::runtime_error("Crossed paragraph");
            if (std::search(t.contents.begin() + s, t.contents.begin() + e,
                            block.begin(), block.end()) != t.contents.begin() + e)
                continue;
            Id page = std::upper_bound(pages.begin(), pages.end(), index.first + r) -
                      pages.begin() - 1;
            bool opposite_ok = (right ? t[left - 1] : t[end]) == other;
            for (Id n = 1; n <= width; ++n) {
                if (right ? end + n > e : left < s + n)
                    break;
                Id i = right ? end : left - n;
                Id j = i + n;
                if ((right ? t[j] : t[i - 1]) !=
                    (right ? outside.front() : outside.back()))
                    continue;
                bool far = false;
                if (outside.size() == 2)
                    far = right ? (j < e && t[j + 1] == outside.back())
                                : (i > s && t[i - 2] == outside.front());
                out << key << '\t' << page << ' ' << index.first + r << ' '
                    << i - s << ' ' << opposite_ok << ' ' << far << '\t';
                for (Id a = i; a < j; ++a)
                    out << (a == i ? "" : " ") << index.spelling[t[a]];
                out << '\n';
            }
        }
    }
};

int main(int argc, char **argv) {
    if (argc < 6)
        throw std::runtime_error("Expected folder, pages, cap, width and indices");
    const Path folder(argv[1]);
    Mapping pages(argv[2]);
    const Id cap = std::stoul(argv[3]), width = std::stoul(argv[4]);
    Requests requests;
    std::vector<Probe> probes;
    std::ifstream input(folder / "keys");
    std::string row;
    while (std::getline(input, row))
        probes.emplace_back(row, requests);
    if (!input.eof())
        throw std::runtime_error("Short read on placement file");
    Id first = 0;
    for (int j = 5; j < argc; ++j) {
        Index index(argv[j], requests, first, true);
        std::ofstream out(folder / ("s" + std::to_string(j - 5)));
        for (Id i = 0; i < probes.size(); ++i)
            probes[i].visit(i, index, pages.contents, cap, width, out);
        out.close();
        if (!out)
            throw std::runtime_error("Failed to write observations");
        first += index.starts.contents.size() - 1;
        std::cout << argv[j] << " visited " << probes.size() << std::endl;
    }
    if (first != pages.contents.back())
        throw std::runtime_error("Index coverage mismatch");
    return 0;
}
