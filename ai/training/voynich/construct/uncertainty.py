"""Measure the sensitivity of the position tests to spacing and one changed Mass."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import chain, pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .benefit import spans
from .data import END, MAIN, PANELS, SOURCE, START, divide, lines, read, windows
from .divisions import Inventory
from .english import samples
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Rows
    from .score import Values

type Tally = dict[str, Counter[str]]
EMPTY: frozenset[str] = frozenset()
ISOLATED = "tokens single remain left_only right_only both single_lines remain_lines internal adjacent disputed_adjacent disputed_other"
WORD = "lines accepted single_site replacement unique_replacement replacement_copy inserted deleted moved local same_length any unique_division division_copy either"


def isolated() -> Iterator[Values]:
    """Identify the same signs in both readings by offset within a locus."""
    counts: Tally = defaultdict(Counter)
    split = read(SOURCE, split=True)
    joined = read(SOURCE, split=False)
    for a, b in zip(split, joined, strict=True):
        if a.name != b.name or "".join(a.line) != "".join(b.line):
            raise ValueError("Missing alignment")
        left = sorted(spans(a.line))
        right = spans(b.line)
        retained = {stop for _, stop in right} | {0}
        if not retained <= {stop for _, stop in left} | {0}:
            raise ValueError("New cut from joining")
        single = {(x, y) for x, y in left if y == x + 1}
        c = counts["clear" if a.clear else "marked"]
        c.update(
            tokens=len(left),
            single=len(single),
            remain=len(single & right),
            single_lines=int(bool(single)),
            remain_lines=int(bool(single & right)),
        )
        for x, y in single - right:
            if x in retained:
                c["right_only"] += 1
            elif y in retained:
                c["left_only"] += 1
            else:
                c["both"] += 1
        for (start, mid), (_, stop) in pairwise(left):
            adjacent = mid - start == 1 or stop - mid == 1
            c["internal"] += 1
            c["adjacent"] += int(adjacent)
            if mid not in retained:
                c["disputed_adjacent" if adjacent else "disputed_other"] += 1
    for key, c in sorted(counts.items()):
        yield (key, *(c[k] for k in ISOLATED.split()))


def sites(
    matrix: Matrix, row: Line, triples: set[Line] | None = None
) -> set[int] | None:
    """Return the positions common to all missing observations, or None on acceptance."""
    marked = (START, *row, END)
    possible: set[int] | None = None
    for i, x in enumerate(marked):
        for j in range(i + 1, len(marked)):
            if marked[j] not in matrix.at.get((x, j - i), EMPTY):
                if possible is None:
                    possible = set(range(len(row)))
                possible.intersection_update((i - 1, j - 1))
                if not possible:
                    return possible
    if triples is not None:
        for k, t in enumerate(windows(marked, 3)):
            if t not in triples:
                if possible is None:
                    possible = set(range(len(row)))
                possible.intersection_update((k - 1, k, k + 1))
                if not possible:
                    break
    return possible


def substitutions(
    matrix: Matrix, row: Line, possible: set[int], triples: set[Line] | None = None
) -> Iterator[tuple[int, str]]:
    """Intersect every signed column at a possible site. Retain all solutions."""
    marked = (START, *row, END)
    for i in sorted(possible):
        pos = i + 1
        columns = sorted(
            (
                matrix.at.get((x, pos - j), set())
                for j, x in enumerate(marked)
                if j != pos
            ),
            key=len,
        )
        choices = columns[0] - {row[i], START, END}
        for column in columns[1:]:
            choices.intersection_update(column)
            if not choices:
                break
        for w in sorted(choices):
            if triples is not None:
                local = (*marked[max(0, pos - 2) : pos], w, *marked[pos + 1 : pos + 3])
                if any(t not in triples for t in windows(local, 3)):
                    continue
            yield i, w


def segment(matrix: Matrix, vocab: Inventory, row: Line) -> Iterator[Line]:
    """Explore all divisions of the ordered signs using the original word matrix."""
    graph = vocab.graph(pieces("".join(row)))

    def visit(offset: int, past: Line) -> Iterator[Line]:
        if offset == len(graph) - 1:
            if len(past) >= 3 and matrix.accepts(past):
                yield past
            return
        for stop, w in graph[offset]:
            if all(
                w in matrix.at.get((x, d), EMPTY)
                for d, x in enumerate(chain(reversed(past), (START,)), 1)
            ):
                yield from visit(stop, (*past, w))

    yield from visit(0, ())


def divisions(matrix: Matrix, vocab: Inventory, row: Line) -> Counter[str]:
    """Compare every accepted division with the recorded positions of the gaps."""
    old = {x for x, _ in spans(row)}
    flags: Counter[str] = Counter()
    total = 0
    for candidate in segment(matrix, vocab, row):
        total += 1
        current = {x for x, _ in spans(candidate)}
        change = len(current - old), len(old - current)
        rule = {(1, 0): "inserted", (0, 1): "deleted", (1, 1): "moved"}.get(change)
        if rule == "moved":
            low, high = sorted(old ^ current)
            if any(low < cut < high for cut in old):
                rule = None
        if rule:
            flags[rule] = flags["local"] = 1
        if len(candidate) == len(row):
            flags["same_length"] = 1
        if candidate in matrix.original:
            flags["division_copy"] = 1
    flags["any"] = int(total > 0)
    flags["unique_division"] = int(total == 1)
    return flags


def word(matrix: Matrix, vocab: Inventory, row: Line) -> Counter[str]:
    """Count one success at most per test line and rule."""
    possible = sites(matrix, row)
    if possible is None:
        return Counter(lines=1, accepted=1)
    flags = divisions(matrix, vocab, row)
    choices = list(substitutions(matrix, row, possible))
    flags.update(
        lines=1,
        single_site=int(bool(possible)),
        replacement=int(bool(choices)),
        unique_replacement=int(len(choices) == 1),
        replacement_copy=int(
            any((*row[:i], x, *row[i + 1 :]) in matrix.original for i, x in choices)
        ),
        either=int(bool(choices or flags["any"])),
    )
    return flags


def inputs(sample: int, panel: str) -> tuple[Rows, Rows, list[bool]]:
    """Use identical held groups and avoid assigning EVA uncertainty flags to English."""
    if sample < 0:
        a, b = divide(SOURCE, panel)
        return lines(a), lines(b), [r.clear for r in b]
    train, test = samples.divide(sample, panel)
    return train, test, [False] * len(test)


def groups(row: Line, *, clear: bool) -> Iterator[str]:
    """Label the original line before allowing variable-length divisions."""
    yield "all"
    yield "short" if len(row) < 8 else "long"
    if clear:
        yield "clear"


def evaluate(job: tuple[int, str]) -> list[Values]:
    """Separate uncertain readings, quires and matched samples."""
    sample, panel = job
    name = "eva" if sample < 0 else f"brown{sample}"
    train, held, clear = inputs(sample, panel)
    matrix = Matrix(train)
    vocab = Inventory({w for row in train for w in row})
    counts: Tally = defaultdict(Counter)
    for row, flag in zip(held, clear, strict=True):
        if len(row) < 3:
            continue
        scores = word(matrix, vocab, row)
        for label in groups(row, clear=flag):
            counts[label].update(scores)
    return [
        (name, panel, g, *(c[k] for k in WORD.split()))
        for g, c in sorted(counts.items())
    ]


def jobs() -> list[tuple[int, str]]:
    """Return the original twelve panels plus the matched Brown controls."""
    return [(-1, p) for p in PANELS] + [(i, p) for i in samples.SAMPLES for p in MAIN]


def main() -> None:
    """Count the effect of holding out a word or releasing all divisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    save(args.out / "singletons.tsv", "group " + ISOLATED, isolated())
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs()))
    save(
        args.out / "uncertainty.tsv",
        "sample panel group " + WORD,
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
