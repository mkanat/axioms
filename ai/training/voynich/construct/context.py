"""Test whether evidence survives exchanging neighbors around matched centers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import swaps

from .columns import Column, Roles, part, sign
from .data import PANELS, SOURCE, Text, divide, lines, windows
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Line, Records, Rows
    from .score import Values

type Comparisons = dict[tuple[str, str, str], Counter[tuple[str, int]]]


def add(
    scores: Comparisons, group: str, panel: str, folio: str, choices: dict[str, int]
) -> None:
    """Give the recorded assignment one win, one loss or one tie."""
    for method, difference in choices.items():
        scores[(group, panel, method)][(folio, sign(difference))] += 1


def tally(scores: Comparisons) -> list[Values]:
    """Summarize occurrences and direction of net wins per folio."""
    rows: list[Values] = []
    for key, c in sorted(scores.items()):
        total: Counter[int] = Counter()
        margins: Counter[str] = Counter()
        for (folio, s), n in c.items():
            total[s] += n
            margins[folio] += n * s
        macro = Counter(map(sign, margins.values()))
        rows.append(
            (*key, total[1], total[-1], total[0], macro[1], macro[-1], macro[0])
        )
    return rows


def endpoint_votes(
    row: Line, exact: Column, one: Column, two: Column, observed: set[Line]
) -> dict[str, int]:
    """Compare assignments whose immediate edges always have equal totals."""
    x, y = row[0], row[-1]
    return {
        "pair": exact.present(x, y),
        "together": int((x, y) in exact.together),
        "window": int(row in observed),
        "repeat": int(x == y),
        "spelling": int(part(x, 1) == part(y, 1)) + int(part(x, -1) == part(y, -1)),
        "role": one.vote(x, y) + two.vote(x, y),
    }


def bridge(rows: Rows, held: Records, d: int, scores: Comparisons) -> None:
    """Compare pairs of nonoverlapping windows with the same middle."""
    observed = {p for row in rows for p in windows(row, d + 1)}
    cols = [Column(rows, w, d) for w in (0, 1, 2)]
    by_center: dict[tuple[str, Line], list[tuple[str, int, Line, bool]]] = defaultdict(
        list
    )
    for rec in held:
        for i, item in enumerate(windows(rec.line, d + 1)):
            by_center[(rec.folio, item[1:-1])].append(
                (rec.name, i, item, i > 0 and i + d + 1 < len(rec.line))
            )
    for (folio, _), cases in by_center.items():
        for (f, i, x, inside), (g, j, y, inside2) in combinations(cases, 2):
            if (f == g and abs(i - j) <= d) or x[0] == y[0] or x[-1] == y[-1]:
                continue
            alternatives = (x, y, (*x[:-1], y[-1]), (*y[:-1], x[-1]))
            a, b, c, e = (
                endpoint_votes(r, cols[0], cols[1], cols[2], observed)
                for r in alternatives
            )
            diff = {k: a[k] + b[k] - c[k] - e[k] for k in a}
            group = f"distance{d}"
            add(scores, group, "all", folio, diff)
            if f == g:
                add(scores, group, "line", folio, diff)
            if not any(r in observed for r in alternatives):
                add(scores, group, "new", folio, diff)
                if inside and inside2 and len({x[0], y[0], x[-1], y[-1]}) == 4:
                    add(scores, group, "controlled", folio, diff)


class Profiles:
    """Read an external role using whole words and mixed word/sign origins."""

    def __init__(self, text: Text) -> None:
        """Use the same sets of placements for both orders."""
        self.training = text
        self.roles = Roles(text.rows)
        self.mixed = [
            Column(text.rows, x, right_width=y)
            for x, y in ((0, 1), (1, 0), (0, 2), (2, 0))
        ]
        self.distant = [Column(text.rows, w, d) for w in (1, 2) for d in (2, 3)]

    def measure(self, row: Line, i: int) -> dict[str, int]:
        """Use only relationships that could change when i and i+1 exchange."""
        start = i - 1
        pairs = list(pairwise(row[start : i + 3]))
        word = sum(p in self.training.pairs for p in pairs)
        role = sum(
            self.roles.one.vote(x, y) + self.roles.two.vote(x, y) for x, y in pairs
        )
        mixed = sum(col.vote(x, y) for x, y in pairs for col in self.mixed)
        slots = sum(
            int((j, row[j]) in self.training.before)
            + int((len(row) - 1 - j, row[j]) in self.training.after)
            for j in (i, i + 1)
        )
        far = 0
        for col in self.distant:
            d = col.distance
            for j in (i - d, i + 1 - d, i, i + 1):
                if j >= 0 and j + d < len(row):
                    far += col.vote(row[j], row[j + d])
        return {"word": word, "role": role, "mixed": mixed, "slot": slots, "far": far}


def adjacent(text: Text, held: Records, scores: Comparisons) -> None:
    """Check whether different interiors matter when visible edges coincide."""
    profiles = Profiles(text)
    for rec in held:
        for i, other in swaps(rec.line):
            x, y = rec.line[i : i + 2]
            a = profiles.measure(rec.line, i)
            b = profiles.measure(other, i)
            diff = {k: a[k] - b[k] for k in a}
            add(scores, "swap", "all", rec.folio, diff)
            if (x, y) not in text.pairs and (y, x) not in text.pairs:
                add(scores, "swap", "new", rec.folio, diff)
            for n in (1, 2):
                if part(x, n) == part(y, n) and part(x, -n) == part(y, -n):
                    add(scores, "swap", f"same{n}", rec.folio, diff)
                    if n == 2 and (diff["role"] or diff["far"]):
                        raise ValueError(
                            "Equal boundaries cannot distinguish this choice"
                        )


def evaluate(job: tuple[Path, str]) -> list[Values]:
    """Hold whole folios together in both training and trial construction."""
    path, panel = job
    train, held = divide(path, panel)
    rows = lines(train)
    scores: Comparisons = defaultdict(Counter)
    adjacent(Text(rows), held, scores)
    for d in (2, 3, 4):
        bridge(rows, held, d, scores)
    return [(panel, *r) for r in tally(scores)]


def main() -> None:
    """Run exchange controls on every panel."""
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--source", type=Path, default=SOURCE)
    args.add_argument("--jobs", type=int, default=1)
    args.add_argument("--out", type=Path, default=RESULTS)
    options = args.parse_args()
    with ProcessPoolExecutor(
        max_workers=options.jobs, mp_context=get_context("spawn")
    ) as pool:
        details = pool.map(evaluate, [(options.source, p) for p in PANELS])
        save(
            options.out / "context.tsv",
            "panel test group method win loss tie folio_win folio_loss folio_tie",
            (row for rows in details for row in rows),
        )


if __name__ == "__main__":
    main()
