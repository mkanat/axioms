"""Verify minimum relative orders for two readings of ZL3b in EVA."""

from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain, combinations, product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.recover.finish import solve, tables
from ai.training.allpairs.recover.invert import events, observe

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.recover.invert import Key, Row

SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"


def parse(text: str, *, split: bool) -> Iterator[tuple[list[str], list[str]]]:
    """Read one row per IVTFF locus, taking the first alternative."""
    for raw in re.findall(r"^<[^>]+\.[^>]+> *(.*)", text, re.MULTILINE):
        line = re.sub(r"<.*?>", "", raw.replace("<->", "."))
        line = re.sub(r"\[([^]:]*):[^]]*\]", r"\1", line)
        line = re.sub(r"[{}']", "", line.replace(",", "." if split else ""))
        symbols = re.findall(r"@\d+;|[a-zA-Z?.]", line)
        if "".join(symbols) != line or not all(line.split(".")):
            raise ValueError(line)
        yield symbols, line.split(".")


def exchange(bag: Counter[Row], ids: dict[str, int]) -> None:
    """Check an explicit second collection with the same counts through three."""
    sides: list[list[Row]] = [[], []]
    for bits in product(range(2), repeat=4):
        label = "o" + "".join(
            pair[i] for pair, i in zip(("kt", "ao", "lr", ("", "y")), bits, strict=True)
        )
        sides[sum(bits) % 2].append(tuple(ids[c] for c in label))
    added, removed = sides
    if (
        not Counter(removed) <= bag
        or observe(added, 3) != observe(removed, 3)
        or observe(added, 4) == observe(removed, 4)
    ):
        raise ValueError("Invalid exchange")


def characters(bag: Counter[Row]) -> None:
    """Certify forced rows with absolute keys, then invert residual counts."""
    left = bag.copy()
    for width in (1, 2):
        while left:
            index: dict[tuple[tuple[int, int], ...], Row | None] = {}
            for row in left:
                for key in combinations(enumerate(row), width):
                    index[key] = None if key in index else row
            unique = {r for r in index.values() if r is not None}
            if not unique:
                break
            for row in unique:
                del left[row]
        print(
            f"After {width} fixed absolute positions: {left.total()} rows, {len(left)} types"
        )
    solved, possible, rounds = solve(
        tables(observe(left.elements(), 4), 4), 4, absolute=False
    )
    if possible or solved != left:
        raise ValueError("Incomplete reconstruction")
    print("Residual solver rounds", rounds)


def longest(
    x: int, y: int, span: int, links: dict[tuple[int, int], set[int]]
) -> Row | None:
    """Discard options incompatible with any other slot of a longest row."""
    domains = [
        {x},
        *(links[(i, x)] & links[(i - span, y)] for i in range(1, span)),
        {y},
    ]
    for i, options in enumerate(domains):
        for j, other in enumerate(domains):
            if i != j:
                other.intersection_update(
                    set().union(*(links[(j - i, w)] for w in options))
                )
    if all(len(domain) == 1 for domain in domains):
        return tuple(next(iter(domain)) for domain in domains)
    return None


def forced_rows(counts: Counter[Key]) -> Counter[Row]:
    """Use unique origins first, then endpoints at maximum distance."""
    links: dict[tuple[int, int], set[int]] = defaultdict(set)
    singles: Counter[int] = Counter()
    span = 0
    for key, n in counts.items():
        x = key[0][1]
        if len(key) == 1:
            singles[x] = n
        else:
            d, y = key[1]
            span = max(span, d)
            links[(d, x)].add(y)
            links[(-d, y)].add(x)
    forced: Counter[Row] = Counter()
    for x, n in singles.items():
        if n == 1:
            row = tuple(
                y
                for d in range(-span, span + 1)
                for y in ({x} if d == 0 else links.get((d, x), set()))
            )
            forced[row] = 1
    if not span:
        return Counter({(x,): n for x, n in singles.items()})
    if not forced:
        for key, n in counts.items():
            if key[-1][0] == span:
                row = longest(key[0][1], key[-1][1], span, links)
                if row:
                    forced[row] = n
    return forced


def recover_pairs(bag: Counter[Row]) -> Counter[Row]:
    """Use only singles and signed pairs after constructing the table."""
    counts = observe(bag.elements(), 2)
    result: Counter[Row] = Counter()
    while counts:
        forced = forced_rows(counts)
        if not forced:
            raise ValueError("Pair reconstruction stalled")
        for row, n in forced.items():
            for key in events(row, 2):
                counts[key] -= n
                if counts[key] < 0:
                    raise ValueError("Negative residual")
                if not counts[key]:
                    del counts[key]
        result.update(forced)
    return result


def main(path: Path) -> None:
    """Verify both space conventions against the pinned download."""
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected transcription version")
    for split in (True, False):
        print("Split uncertain spaces" if split else "Join uncertain spaces")
        for i, rows in enumerate(
            zip(*parse(raw.decode("ascii"), split=split), strict=True)
        ):
            ids = {
                w: j for j, w in enumerate(sorted(set(chain.from_iterable(rows))), 1)
            }
            bag = Counter(tuple(ids[w] for w in row) for row in rows)
            print(len(rows), len(bag), sum(map(len, rows)), len(ids))
            if i == 0:
                exchange(bag, ids)
                characters(bag)
                if split:
                    print("Remove all spaces")
                    compact = Counter(
                        tuple(x for x in row if x != ids["."]) for row in bag.elements()
                    )
                    print(
                        compact.total(),
                        len(compact),
                        sum(map(len, compact.elements())),
                        len(ids) - 1,
                    )
                    exchange(compact, ids)
                    characters(compact)
            else:
                print("Words")
                if recover_pairs(bag) != bag:
                    raise ValueError("Pair reconstruction mismatch")
                if not any(row != row[::-1] and row[::-1] not in bag for row in bag):
                    raise ValueError("Missing order-one witness")
                print("Pair reconstruction exact")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
