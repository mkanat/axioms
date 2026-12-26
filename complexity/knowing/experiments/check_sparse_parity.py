"""Finite tests of the sparse parity algorithm and the balanced obstruction."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from math import comb
from random import Random

from .check import equal, require
from .check_hidden_rows import dependency
from .check_probes import sign

type Rows = tuple[int, ...]


def bits(mask: int) -> list[int]:
    """Enumerate only the set bits of a nonnegative integer."""
    out = []
    while mask:
        first = mask & -mask
        out.append(first.bit_length() - 1)
        mask ^= first
    return out


def top(load: list[int], n: int) -> int:
    """Keep entire ties. A tie straddling the cutoff stays outside."""
    counts = Counter(load)
    used = 0
    for score in sorted(counts, reverse=True):
        used += counts[score]
        if used > n:
            return sum(1 << a for a, value in enumerate(load) if value > score)
    return (1 << len(load)) - 1


def thin(rows: Rows, band: int, h: int, t: int) -> tuple[list[int], int, int]:
    """Verify the exact thinning potential after every deletion."""
    keep = [i for i, row in enumerate(rows) if (row & band).bit_count() <= h]
    start = band
    count = len(keep)
    deleted = 0
    incident: dict[int, set[int]] = {a: set() for a in bits(band)}
    for i in keep:
        for a in bits(rows[i] & band):
            incident[a].add(i)
    removed: set[int] = set()
    while (u := band.bit_count()) > 2 * t:
        cut = min(incident, key=lambda a: len(incident[a]))
        band ^= 1 << cut
        for i in incident.pop(cut):
            removed.add(i)
            for a in bits(rows[i] & band):
                incident[a].remove(i)
        require(
            (count - len(removed)) * comb(start.bit_count(), h)
            >= count * comb(u - 1, h)
        )
        deleted += 1
    keep = [i for i in keep if i not in removed]
    require(all(rows[i] & start & ~band == 0 for i in keep))
    return keep, band, deleted


def parity_check(
    rows: Rows, load: list[int], t: int, end: int, h: int
) -> tuple[int, int, int]:
    """Return a nonempty row subset, its address XOR and deletion count."""
    high = top(load, t)
    middle = top(load, end) & ~high
    keep, rest, deleted = thin(rows, middle, h, t)
    core = high | rest
    d = core.bit_count()
    require(len(keep) > d, d, len(keep))
    ids = keep[: d + 1]
    dep = dependency(tuple(rows[i] & core for i in ids))
    require(dep != 0)
    chosen = 0
    hit = 0
    for j in bits(dep):
        chosen |= 1 << ids[j]
        hit ^= rows[ids[j]]
    equal(hit & (high | middle), 0)
    return chosen, hit, deleted


def small_boards() -> int:
    """Compare the test with direct outputs for every hidden subset."""
    total = 0
    # All four-row boards on three sites with at most two probes per row.
    for rows in product(range(7), repeat=4):
        for load in product(range(2), repeat=3):
            s, hit, _ = parity_check(rows, list(load), 2, 3, 2)
            for marks in range(8):
                actual = sum(
                    ((row & marks).bit_count() % 2) << i for i, row in enumerate(rows)
                )
                equal(sign(s & actual), sign(hit & marks))
                total += 1
    return total


def narrow_control(rows: Rows, size: int) -> None:
    """Show why small experiments need a direct cost check."""
    # Smaller cutoffs can invalidate the weighted estimate. Here the first
    # violation is at check 22, with cost 24 out of total weight 2250.
    trial = [0] * size
    for j in range(22):
        _, hit, _ = parity_check(rows, trial, 4, 24, 2)
        used = sum(1 << trial[a] for a in bits(hit))
        total = sum(1 << value for value in trial)
        if used * 128 > total:
            equal((j + 1, used, total), (22, 24, 2250))
            break
        for a in bits(hit):
            trial[a] += 1
    else:
        raise ArithmeticError("expected a violation with the narrow band")


def schedule() -> tuple[int, int, int, int]:
    """Use smaller bands and check the needed price inequality directly."""
    n = 2048
    shared = 20
    rows = tuple(
        (1 << (i % 4)) | (1 << (4 + (i // 4) % 16)) | (1 << (shared + i))
        for i in range(n)
    )
    k = 1
    size = shared + n
    narrow_control(rows, size)
    level = (size + 1).bit_length()
    rounds = 32 * (k + 1) * level
    load = [0] * size
    deleted = 0
    nontrivial = 0
    for _ in range(rounds):
        s, hit, steps = parity_check(rows, load, 128, 1024, 2)
        deleted += steps
        nontrivial += int(s.bit_count() > 1)
        cost = sum(1 << load[a] for a in bits(hit))
        before = sum(1 << value for value in load)
        require(64 * (k + 1) * cost <= before, cost, before)
        for a in bits(hit):
            load[a] += 1
        equal(sum(1 << value for value in load), before + cost)
    # Every possible marked singleton was tested simultaneously.
    require(max(load) <= 2 * level)
    require(8 * k * max(load) < rounds)
    require(deleted and nontrivial)
    return rounds, deleted, nontrivial, max(load)


def compact_example() -> tuple[int, int, int, int]:
    """Measure every parity on the 79 sheets from at most two marks."""
    rows = (2593, 2314, 2720, 163, 1098, 232, 216, 1542)
    queries = 4
    require(all(row.bit_count() == queries for row in rows))
    sheets = []
    for k in range(3):
        for selected in combinations(range(12), k):
            a = sum(1 << j for j in selected)
            sheets.append(
                sum(((row & a).bit_count() % 2) << i for i, row in enumerate(rows))
            )
    scores = [sum(sign(x & s) for x in sheets) for s in range(1, 256)]
    require(max(map(abs, scores)) * 2 <= len(sheets))
    return len(sheets), len(set(sheets)), min(scores), max(scores)


def layers() -> tuple[int, int]:
    """Use all nonempty subsets of 16 rows with the actual hash parameters."""
    g, d = 2, 4
    n = g**d
    maps = 12 * d
    rng = Random(90213)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - fixed test inputs
    # Concatenate the maps within each level into nonoverlapping blocks.
    table = []
    for j in range(d + 1):
        bins = 16 * g ** (j + 1)
        table.append(
            [
                sum(1 << (bins * i + rng.randrange(bins)) for i in range(maps))
                for _ in range(n)
            ]
        )
    masks = [0] * (d + 1)
    least = 1 << 32
    # The c-th step in binary reflected Gray order flips the low bit of c.
    for c in range(1, 1 << n):
        row = (c & -c).bit_length() - 1
        size = (c ^ (c >> 1)).bit_count()
        level = (size - 1).bit_length()
        for j in range(d + 1):
            masks[j] ^= table[j][row]
        bins = 16 * g ** (level + 1)
        block = (1 << bins) - 1
        require(
            any(
                2 * ((masks[level] >> (i * bins)) & block).bit_count() >= size
                for i in range(maps)
            )
        )
        tickets = sum(mask.bit_count() * g ** (d - j) for j, mask in enumerate(masks))
        least = min(least, tickets)
    total = (d + 1) * maps * 16 * g * n
    require(least * (32 * g**2 * (d + 1) * maps) >= total)
    return least, total


def main() -> None:
    """Print reproducible counts. No matrices are saved."""
    print("Direct parity comparisons", small_boards())
    print("Rounds, deletions, multirow checks, maximum load", schedule())
    print("Sheets, distinct sheets, minimum and maximum sign sums", compact_example())
    print("Minimum odd tickets and total tickets", layers())


if __name__ == "__main__":
    main()
