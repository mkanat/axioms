"""Draw openings and exchange partners before examining their answers."""

from __future__ import annotations

from array import array
from random import Random
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.audit import Records

CUT = Struct("<9I")
EXCHANGE = Struct("<4I")
TAGS = Struct("<4I")
SIX = Struct("<6I")
WRITERS = ("one_whole", "one_column", "three_whole", "three_column")


class Opening(NamedTuple):
    """One request with its last five visible positions in reading order."""

    request: int
    row: int
    page: int
    left: tuple[int, ...]


def draw(data: Records, bits: int) -> list[Opening]:
    """Select requests by ordinal before imposing the visible-width condition."""
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    pages = numbers(data.root / "prose" / data.split / "pages")
    cuts: list[Opening] = []
    for r in range(data.count):
        a, b, first = data.row(r)
        for pos in range(a, b):
            if rng.getrandbits(bits) or pos < a + 4:
                continue
            left = tuple(data.text[pos - 4 : pos + 1])
            cuts.append(Opening(first + pos - a, r, pages[r], left))
    return cuts


def shuffled(n: int, k: int) -> list[int]:
    """Use independently seeded orders for each match width and for single cuts."""
    rng = Random(20261231 + k * 101)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    return sorted(range(n), key=lambda _: rng.getrandbits(64))


def sparse(cuts: list[Opening]) -> set[int]:
    """Take one selected request per article before knowing the answer length."""
    picked: dict[int, int] = {}
    for i in shuffled(len(cuts), 0):
        picked.setdefault(cuts[i].page, i)
    return set(picked.values())


def exchanges(cuts: list[Opening], k: int) -> Iterator[tuple[int, int, bool]]:
    """Pair requests once per k. Mark a subset with no article used twice."""
    pending: dict[tuple[int, ...], int] = {}
    used: set[int] = set()
    for j in shuffled(len(cuts), k):
        b = cuts[j]
        key = b.left[-k:]
        i = pending.pop(key, None)
        if i is None:
            pending[key] = j
            continue
        a = cuts[i]
        if a.page == b.page or a.left[-1 - k] == b.left[-1 - k]:
            continue
        independent = not (a.page in used or b.page in used)
        if independent:
            used.update((a.page, b.page))
        yield i, j, independent


def assign(cuts: list[Opening], work: Path) -> None:
    """Save compact input records for an independent training scan."""
    chosen = sparse(cuts)
    with (work / "cuts").open("wb") as out:
        for i, item in enumerate(cuts):
            out.write(
                CUT.pack(item.request, item.row, item.page, i in chosen, *item.left)
            )
    print("openings", len(cuts), "articles", len(chosen), flush=True)
    with (work / "exchanges").open("wb") as out:
        for k in range(1, 5):
            total = separate = 0
            for i, j, distinct in exchanges(cuts, k):
                out.write(EXCHANGE.pack(k, i, j, distinct))
                total += 1
                separate += distinct
            print("shared", k, "pairs", total, "disjoint", separate, flush=True)


def authors(data: Records, work: Path, cuts: list[Opening]) -> None:
    """Attach outcomes only after all assignments have been made."""
    first_unknown = (data.train / "counts").stat().st_size // 4 - 1
    letters = (data.root / "prose" / data.split / "letters").read_bytes()
    with (
        (work / "author").open("wb") as out,
        (work / "tags").open("wb") as tags,
    ):
        for item in cuts:
            r, rid = item.row, item.request
            pos = rid + r + 2
            stop = min(pos + 7, data.starts[r + 1] - 1)
            answer = tuple(data.text[pos + 1 : stop])
            exposed = data.six[rid]
            if (len(answer) < 6) != (exposed == UNAVAILABLE):
                raise ValueError("Bad answer length in the overlap table")
            clear = not (data.rows[2 * r] or data.rows[2 * r + 1])
            known = all(t < first_unknown for t in answer)
            alpha = all(letters[t] for t in answer)
            tags.write(TAGS.pack(clear, known, alpha, exposed))
            out.write(SIX.pack(*answer, *((0,) * (6 - len(answer)))))


def literal_starts(
    data: Records, work: Path, cuts: list[Opening], support: str
) -> tuple[array[int], array[int]]:
    """Save the writer's widths, and all later one-site widths needed for checks."""
    path = data.root / "prose" / "literal" / (data.split + "." + support)
    if path.stat().st_size != len(data.six) * 32:
        raise ValueError(f"Unsealed literal table {path}")
    ledger = numbers(path)
    whole: array[int] = array("I")
    column: array[int] = array("I")
    widths: array[int] = array("I")
    for item in cuts:
        rid = item.request
        whole.append(ledger[8 * rid + 3])
        column.append(ledger[8 * rid + 5])
        widths.append(ledger[8 * rid])
        if support == "one":
            for k in range(1, 7):
                widths.append(
                    ledger[8 * (rid + k)] if data.six[rid] != UNAVAILABLE else 0
                )
    with (work / (support + ".widths")).open("wb") as out:
        widths.tofile(out)
    return whole, column


def literals(data: Records, work: Path, cuts: list[Opening]) -> None:
    """Decode all sampled emitted answers in a single pass over the training text."""
    path = data.train / "text"
    size = path.stat().st_size // 4
    bins = [array("Q") for _ in range(0, size, STEP)]
    records: array[int] = array("I", [0]) * (6 * len(cuts) * len(WRITERS))
    for j, support in enumerate(("one", "three")):
        for k, origins in enumerate(literal_starts(data, work, cuts, support)):
            base = (2 * j + k) * len(cuts)
            for i, origin in enumerate(origins):
                if origin:
                    bins[origin // STEP].append((origin << 32) | (base + i))
                else:
                    offset = 6 * (base + i)
                    records[offset : offset + 6] = array("I", [UNAVAILABLE]) * 6
    with path.open("rb") as stream:
        for part, group in enumerate(bins):
            lo = part * STEP
            stream.seek(lo * 4)
            block = memoryview(stream.read(4 * (STEP + 6))).cast("I")
            for packed in group:
                index = packed & UNAVAILABLE
                start = (packed >> 32) - lo
                if block[start] != cuts[index % len(cuts)].left[-1]:
                    raise ValueError("Literal writer origin does not share opening")
                for t in range(6):
                    code = block[start + 1 + t]
                    records[6 * index + t] = code
                    if not code:
                        break
    for i, writer in enumerate(WRITERS):
        n = 6 * len(cuts)
        with (work / writer).open("wb") as out:
            records[n * i : n * (i + 1)].tofile(out)
