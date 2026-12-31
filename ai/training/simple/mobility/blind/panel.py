"""Build balanced anonymous readings before opening the Simple calibration answers."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import placements
from ai.training.simple.mobility.answers import contains
from ai.training.simple.mobility.corroborate import HERE, assignments, spelling
from ai.training.simple.mobility.positions import RECORD, addresses, entries
from ai.training.simple.mobility.prefer import PREFER
from ai.training.simple.mobility.train import OUT, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

BASE = OUT / "blind"
NAMES = ("fir", "oak", "ash", "elm")
CELLS = ("round-3", "conflict", "actual", "fresh", "round-2", "round-1")
PAIRS = tuple(combinations(range(4), 2))
QUOTA = 24


class Trial(NamedTuple):
    """A possible change and a rival of identical width."""

    cell: str
    page: int
    k: int
    i: int
    alternative: Row


def digest(key: str) -> bytes:
    """Use separate deterministic orders for allocation and appearance."""
    return hashlib.sha256(f"read/{key}".encode()).digest()


def rivals(lexicon: list[Entry]) -> dict[int, Row]:
    """Require support, widths, neighbor and frequency controls together."""
    index = {spelling(e): i for i, e in enumerate(lexicon)}
    result = {}
    for r in assignments(HERE / "rivals.tsv"):
        if r.kind == "both":
            i, j = index[r.a], index[r.b]
            result[i], result[j] = lexicon[j].y, lexicon[i].y
    return result


def active(
    path: Path, rows: list[Row], lexicon: list[Entry], controls: dict[int, Row]
) -> Iterator[Trial]:
    """Candidates actually issued, including disagreements with raw support."""
    by_x: defaultdict[Row, list[Entry]] = defaultdict(list)
    for e in sorted(lexicon, key=lambda t: (-t.support, t.y)):
        by_x[e.x].append(e)
    for method, p in placements(path.with_suffix(".actions") / "one.tsv"):
        if method != "joint":
            continue
        e = lexicon[p.k]
        row = rows[p.row]
        if p.k in controls and not contains(row, controls[p.k]):
            yield Trial("actual", p.row, p.k, p.i, controls[p.k])
        for q in by_x[e.x]:
            if q.support <= e.support:
                break
            if (
                len(q.y) == len(e.y)
                and set(q.y).isdisjoint(e.y)
                and not contains(row, q.y)
            ):
                yield Trial("conflict", p.row, p.k, p.i, q.y)
                break


def possible(
    path: Path, rows: list[Row], lexicon: list[Entry], controls: dict[int, Row]
) -> Iterator[Trial]:
    """One randomly ordered eligible occurrence per exchange independent of votes."""
    order = [digest(f"page/{i}") for i in range(len(rows))]
    fresh = set(entries(PREFER / "near_fresh-share-strict.tsv"))
    best: dict[int, tuple[int, int]] = {}
    with path.open("rb") as f:
        while data := f.read(RECORD.size * 4096):
            for values in RECORD.iter_unpack(data):
                k: int = values[0]
                page: int = values[1]
                i: int = values[2]
                if k not in controls or (k in best and order[best[k][0]] < order[page]):
                    continue
                if not contains(rows[page], controls[k]):
                    best[k] = (page, i)
    for k, (page, i) in best.items():
        e = lexicon[k]
        if e in fresh:
            yield Trial("fresh", page, k, i, controls[k])
        yield Trial(f"round-{e.round}", page, k, i, controls[k])


def choose(pool: list[Trial], rows: list[Row], lexicon: list[Entry]) -> list[Trial]:
    """Keep subjects, source intervals and proposed phrases disjoint across cells."""
    pages: set[int] = set()
    seen_rows: set[Row] = set()
    used: set[Row] = set()
    chosen: list[Trial] = []
    for cell in CELLS:
        candidates = [t for t in pool if t.cell == cell]
        n = 0
        for t in sorted(candidates, key=lambda trial: digest(f"draw/{trial}")):
            e = lexicon[t.k]
            phrases = {e.x, e.y, t.alternative}
            if (
                t.page in pages
                or rows[t.page] in seen_rows
                or not used.isdisjoint(phrases)
            ):
                continue
            chosen.append(t)
            pages.add(t.page)
            seen_rows.add(rows[t.page])
            used.update(phrases)
            n += 1
            if n == QUOTA:
                break
        print(cell, len(candidates), "eligible", n, "selected", flush=True)
        if n != QUOTA:
            raise ValueError(f"Insufficient disjoint examples for {cell}")
    return chosen


def render(row: Row, i: int, e: Entry, option: Row) -> str:
    """Show a local window preserving punctuation, suppressing case cues."""
    start = max(0, i - 18)
    j = i + len(e.x)
    end = min(len(row), j + 18)
    if row[i:j] != e.x or contains(row, option):
        raise ValueError("Unexpected ordinary placement")
    before = " ".join(row[start:i])
    after = " ".join(row[j:end])
    if start:
        before = "… " + before
    if end < len(row):
        after += " …"
    old = " ".join(e.x)
    new = " ".join(option)
    return f"{before} ⟦{old}⟧ {after}\t⟦{new}⟧".strip()


def write(
    chosen: list[Trial], rows: list[Row], lexicon: list[Entry], dest: Path
) -> None:
    """Each reader pair sees exactly four selected placements per cell."""
    dest.mkdir(exist_ok=True)
    files = []
    cells = Counter(t.cell for t in chosen)
    if any(n % len(PAIRS) for n in cells.values()):
        raise ValueError("Unbalanced reading plan")
    key = dest / "key.tsv"
    files.append(key)
    with key.open("w", encoding="utf-8") as out:
        for reader, name in enumerate(NAMES):
            sheet = dest / f"{name}.tsv"
            files.append(sheet)
            with sheet.open("w", encoding="utf-8") as f:
                order = sorted(
                    range(len(chosen)), key=lambda i: digest(f"order/{name}/{i}")
                )
                for number, i in enumerate(order, 1):
                    t = chosen[i]
                    e = lexicon[t.k]
                    use = reader in PAIRS[i % len(PAIRS)]
                    option = e.y if use else t.alternative
                    print(
                        number, render(rows[t.page], t.i, e, option), sep="\t", file=f
                    )
                    print(
                        name,
                        number,
                        i,
                        t.cell,
                        t.page,
                        t.k,
                        t.i,
                        " ".join(option),
                        int(use),
                        sep="\t",
                        file=out,
                    )
    freeze(dest, files)


def main() -> None:
    """Read only ordinary calibration rows and the already committed ledgers."""
    source, path = addresses("calibrate")
    rows = list(token_rows(source))
    lexicon = entries(OUT / "exchanges.tsv")
    controls = rivals(lexicon)
    pool = [
        *active(path, rows, lexicon, controls),
        *possible(path, rows, lexicon, controls),
    ]
    selected = choose(pool, rows, lexicon)
    write(selected, rows, lexicon, BASE)


if __name__ == "__main__":
    main()
