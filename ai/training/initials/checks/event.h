// Temporary local records shared by the two passes of the independent scan.
#pragma once
#include <array>
#include <cstdint>

using Number = std::uint32_t;
constexpr Number start = 0, stop = 1;

struct Event {
    // left[0] is the last visible token. Field value zero denotes padding.
    std::array<Number, 8> left;
    Number first, second, positions;
};
