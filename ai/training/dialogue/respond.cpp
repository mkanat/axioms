#include "construct.hpp"

int main(int argc, char **argv) {
    if (argc != 4)
        throw std::runtime_error("Expected old pairs, other turns and a mode");
    std::ios::sync_with_stdio(false);
    std::string mode = argv[3];
    Tables tables;
    tables.train(argv[1]);
    tables.corroborate(argv[2]);
    Planning plans;
    if (mode == "plan" || mode == "run" || mode == "write")
        plans.build(tables);
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream fields(line);
        std::string key, cut, q, r, other;
        if (!std::getline(fields, key, '\t') || !std::getline(fields, cut, '\t') ||
            !std::getline(fields, q, '\t') || !std::getline(fields, r, '\t') ||
            !std::getline(fields, other))
            throw std::runtime_error("Invalid prompt");
        Source s(tables, tables.lexicon.parse(q));
        Words prefix = tables.lexicon.parse(r);
        if (prefix.size() != std::stoul(cut))
            throw std::runtime_error("Bad cut");
        Source wrong(tables, tables.lexicon.parse(other));
        std::cout << key << '\t' << cut;
        if (mode == "run" || mode == "write") {
            for (auto m : {Method::Local, Method::Other, Method::Copy, Method::Opening, Method::Echo,
                           Method::Add, Method::Both, Method::Full})
                complete(tables, s, prefix, m);
            complete(tables, wrong, prefix, Method::Add);
            complete(tables, wrong, prefix, Method::Full);
            Source reverse = s;
            if (reverse.q.size() > 1)
                std::reverse(reverse.q.begin(), reverse.q.end() - 1);
            complete(tables, reverse, prefix, Method::Full);
            Source flip(tables, s.q, true);
            complete(tables, flip, prefix, Method::Add);
            for (auto m : {Method::Raw, Method::Switch, Method::Untested})
                complete(tables, s, prefix, m, 1);
            complete(tables, s, prefix, Method::Corroborated);
            complete(tables, wrong, prefix, Method::Corroborated);
            for (auto m : {Method::Echo, Method::Add, Method::Switch})
                evidence(tables, s, prefix, m);
        } else if (mode == "control") {
            for (auto m :
                 {Method::Local, Method::Add, Method::Both, Method::Full, Method::Corroborated})
                complete(tables, s, prefix, m);
        } else if (mode != "plan")
            throw std::runtime_error("Unknown mode");
        if (((mode == "run" || mode == "plan") && (prefix.empty() || prefix.size() == 8)) ||
            mode == "write")
            plans.write(tables, s, wrong, prefix);
        std::cout << '\n';
        tables.lexicon.forget(tables.size);
    }
    std::cout.flush();
    if (!std::cin.eof() || !std::cout)
        throw std::runtime_error("Incomplete input or output stream");
}
