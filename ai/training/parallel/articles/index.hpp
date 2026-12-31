#pragma once
// Case-folded signed positions in the full training index.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <span>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <tuple>
#include <unistd.h>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Path = std::filesystem::path;
using Words = std::vector<Id>;
using Span = std::span<const Id>;
constexpr Id unknown = std::numeric_limits<Id>::max();

struct Mapping {
    Span contents;
    explicit Mapping(const Path &path, [[maybe_unused]] bool eager = false) {
        const size_t n = std::filesystem::file_size(path);
        if (!n || n % sizeof(Id) || n / sizeof(Id) >= unknown)
            throw std::runtime_error("Bad position file");
        int fd = open(path.c_str(), O_RDONLY);
        if (fd < 0)
            throw std::runtime_error("Could not open position file");
        int flags = MAP_PRIVATE;
#ifdef MAP_POPULATE
        // Batch lookups benefit from sequential reads. Leave small demos sparse.
        if (eager) flags |= MAP_POPULATE;
#endif
        void *ptr = mmap(nullptr, n, PROT_READ, flags, fd, 0);
        close(fd);
        if (ptr == MAP_FAILED)
            throw std::runtime_error("Could not map position file");
        contents = Span(static_cast<const Id *>(ptr), n / sizeof(Id));
    }
    Mapping(const Mapping &) = delete;
    Mapping &operator=(const Mapping &) = delete;
    ~Mapping() { munmap(const_cast<Id *>(contents.data()), contents.size_bytes()); }
    Id operator[](std::size_t i) const { return contents[i]; }
};

struct Reading {
    Id page, paragraph, start;
};

struct Query {
    Words anchor;
    Words proposal;
    std::vector<Reading> places;
};

struct Requests {
    std::unordered_map<std::string, Id> words;
    std::vector<Query> cases;

    Words parse(const std::string &s) {
        std::istringstream line(s);
        Words result;
        std::string token;
        while (line >> token) {
            auto it = words.try_emplace(token, words.size()).first;
            result.push_back(it->second);
        }
        return result;
    }
    Requests() { words.emplace("<paragraph-end>", 0); }
    explicit Requests(const Path &path) : Requests() {
        std::ifstream data(path);
        std::string line;
        while (std::getline(data, line)) {
            auto tab = line.find('\t');
            if (tab == std::string::npos)
                throw std::runtime_error("Expected two fields");
            Query q{parse(line.substr(0, tab)), parse(line.substr(tab + 1)), {}};
            if ((!q.anchor.empty() && q.anchor.size() != 3) || q.proposal.empty())
                throw std::runtime_error("Missing positions");
            cases.push_back(std::move(q));
        }
        if (!data.eof())
            throw std::runtime_error("Short read");
    }
};

struct Index {
    Mapping text, starts, counts, positions;
    Words local;
    std::vector<std::string> spelling;
    Id first;
    explicit Index(const Path &path, const Requests &requests, Id start, bool store = false)
        : text(path / "text", requests.words.size() > 1000),
          starts(path / "starts", requests.words.size() > 1000),
          counts(path / "counts", requests.words.size() > 1000),
          positions(path / "positions", requests.words.size() > 1000),
          local(requests.words.size(), unknown), first(start) {
        std::ifstream vocab(path / "words");
        if (store) spelling.reserve(counts.contents.size() - 1);
        std::string word;
        Id i = 0;
        while (std::getline(vocab, word)) {
            if (store) spelling.push_back(word);
            auto k = requests.words.find(word);
            if (k != requests.words.end())
                local[k->second] = i;
            ++i;
        }
        if (!vocab.eof() || i + 1 != counts.contents.size() ||
            counts.contents.back() != positions.contents.size() ||
            starts.contents.back() != text.contents.size() || local[0] != unknown)
            throw std::runtime_error("Inconsistent training data");
        local[0] = 0;
    }

    Words encode(const Words &words) const {
        Words out;
        for (auto w : words)
            out.push_back(local[w]);
        return out;
    }

    Span column(Span words) const {
        Id x = words.back();
        auto from = positions.contents.begin() + counts[x];
        auto to = positions.contents.begin() + counts[x + 1];
        for (Id i = 1; i < words.size(); ++i) {
            Id y = words[words.size() - i - 1];
            from = std::lower_bound(from, to, y, [&](Id p, Id a) { return text[p - i] < a; });
            to = std::upper_bound(from, to, y, [&](Id a, Id p) { return a < text[p - i]; });
        }
        return {from, to};
    }

    std::pair<Span, Id> rare(Span words) const {
        // Use the rarest contiguous projection as an index, then check all positions.
        Id width = std::min<size_t>(3, words.size());
        Id best = width - 1;
        Span places = column(words.first(width));
        for (Id end = width; end < words.size() && places.size() > 8; ++end) {
            Span current = column(words.subspan(end + 1 - width, width));
            if (current.size() < places.size()) {
                best = end;
                places = current;
            }
        }
        return {places, best};
    }

    void observe(Query &q, Span pages) const {
        Words words = encode(q.proposal);
        if (std::find(words.begin(), words.end(), unknown) != words.end())
            return;
        Words block = encode(q.anchor);
        if (std::find(block.begin(), block.end(), unknown) != block.end())
            block.clear();
        if (!block.empty() &&
            std::search(words.begin(), words.end(), block.begin(), block.end()) != words.end())
            return;
        // A right or left boundary can be tested but cannot index an occurrence.
        size_t before = words.front() == 0;
        size_t after = words.back() == 0;
        if (before + after >= words.size() ||
            std::find(words.begin() + before, words.end() - after, 0) != words.end() - after)
            throw std::runtime_error("Bad request boundaries");
        auto [positions_here, delta] =
            rare(Span(words).subspan(before, words.size() - before - after));
        Id reject = unknown;
        for (Id p : positions_here) {
            if (p < delta + before)
                continue;
            Id start = p - delta - before;
            if (start + words.size() > text.contents.size() ||
                !std::equal(words.begin(), words.end(), text.contents.begin() + start))
                continue;
            Id r = std::upper_bound(starts.contents.begin(), starts.contents.end(), p) -
                   starts.contents.begin() - 1;
            if (r == reject)
                continue;
            Id page =
                std::upper_bound(pages.begin(), pages.end(), first + r) - pages.begin() - 1;
            if (!q.places.empty() && page == q.places.front().page)
                continue;
            if (!block.empty()) {
                auto s = text.contents.begin() + starts[r];
                auto e = text.contents.begin() + starts[r + 1] - 1;
                if (std::search(s, e, block.begin(), block.end()) != e) {
                    reject = r;
                    continue;
                }
            }
            q.places.push_back({page, first + r, static_cast<Id>(start + before - starts[r])});
            if (q.places.size() == 2)
                return;
        }
    }
};
