#pragma once
// Every method receives just one visible question and the words already
// written in its response. The true continuation is in a separate file.
#include "tables.hpp"

enum class Method {
    Local,
    Other,
    Copy,
    Opening,
    Echo,
    Add,
    Both,
    Full,
    Raw,
    Switch,
    Untested,
    Corroborated
};
struct Choice {
    Id y;
    char origin;
    const Relation *link = nullptr;
};

// The quarter rule compares counts at a fixed visible Collection in each
// body of text independently. It has no learned coefficients.
Choice choose(const Tables &t, const Source &s, const Words &prefix, Method m) {
    auto [id, d] = t.local(prefix);
    const auto &c = t.nodes[id];
    Choice base{c.direct.y, 'l'};
    if (m == Method::Local)
        return base;
    if (m == Method::Other)
        return c.other.y ? Choice{c.other.y, 'o'} : base;
    if (m == Method::Copy) {
        auto [y, w] = s.copy(prefix);
        return w >= 2 ? Choice{y, 'c'} : base;
    }
    if (m == Method::Opening || m == Method::Both || m == Method::Full || m == Method::Corroborated) {
        auto [k, opening] = t.match(s.q, prefix);
        if (k)
            return {opening.y, 'f'};
        if (m == Method::Opening)
            return base;
    }
    const Relation *winner = nullptr;
    std::tuple<Id, Id, Wide, size_t, Id> best{};
    Id n = c.direct.count, u = c.other.count;
    if (m == Method::Echo || m == Method::Both || m == Method::Full) {
        for (auto l : s.links) {
            if (l->x != l->y || has(prefix, l->x))
                continue;
            Id ey = c.additional(l->y);
            if (!ey || 4 * ey < u)
                continue;
            auto key = std::tuple(ey, c.frequency(l->y), l->concentration, l->rows.size(), l->shared);
            if (!winner || key > best) {
                winner = l;
                best = key;
            }
        }
        if (winner)
            return {winner->y, 'e', winner};
        if (m != Method::Full)
            return base;
    }
    for (auto l : s.links) {
        if ((l->x == l->y && m != Method::Corroborated) || has(prefix, l->x) || has(prefix, l->y))
            continue;
        Id cy = c.frequency(l->y), ey = c.additional(l->y);
        // Place both kinds of link on equal terms before taking the best.
        if (m == Method::Corroborated && (4 * cy < n || !ey || 4 * ey < u))
            continue;
        if (m == Method::Switch || m == Method::Untested) {
            Id cx = c.frequency(l->x);
            if (cy || !cx || !l->shared)
                continue;
            if (m == Method::Switch && (!ey || ey * 4 < u))
                continue;
            if (m == Method::Untested && (ey || cx * 4 < n))
                continue;
            cy = ey;
            ey = cx;
        } else if (!cy)
            continue;
        auto key = std::tuple(cy, ey, l->concentration, l->rows.size(), l->shared);
        if (!winner || key > best) {
            winner = l;
            best = key;
        }
    }
    if (!winner)
        return base;
    if (m == Method::Raw)
        return {winner->y, 'r', winner};
    if (m == Method::Switch || m == Method::Untested)
        return {winner->y, 's', winner};
    auto [cy, ey, a, b, h] = best;
    if (cy * 4 < n || !ey || ey * 4 < u)
        return base;
    return {winner->y, 'a', winner};
}

void continue_to(const Tables &t, const Source &s, Words &line, size_t length, Method m) {
    while (line.size() < length && (line.empty() || line.back() != stop)) {
        auto next = choose(t, s, line, m);
        line.push_back(next.y);
    }
}

void display(const Tables &t, const Words &line, size_t cut = 0) {
    std::cout << '\t';
    for (size_t j = cut; j < line.size(); ++j) {
        if (j != cut)
            std::cout << ' ';
        std::cout << t.lexicon.words[line[j]];
    }
}
void complete(const Tables &t, const Source &s, Words prompt, Method m, int steps = 6) {
    auto cut = prompt.size();
    continue_to(t, s, prompt, cut + steps, m);
    display(t, prompt, cut);
}
void evidence(const Tables &t, const Source &s, const Words &prompt, Method m) {
    auto first = choose(t, s, prompt, m);
    std::cout << '\t';
    if (!first.link) {
        std::cout << '-';
        return;
    }
    auto [id, d] = t.local(prompt);
    auto &c = t.nodes[id];
    auto &l = *first.link;
    std::cout << t.lexicon.words[l.x] << ' ' << t.lexicon.words[l.y] << ' ' << l.rows.size() << ' '
              << l.days << ' ' << l.concentration << ' ' << l.shared << ' ' << d << ' '
              << c.frequency(l.y) << ' ' << c.additional(l.y) << ' ' << t.together(l, prompt, d);
}
