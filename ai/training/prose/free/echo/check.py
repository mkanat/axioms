"""Reconcile the writer's posting lookups and the independent paragraph scan."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.alternatives import ORIGINAL
from ai.training.prose.free.echo.report import outcomes
from ai.training.prose.free.echo.witness import Supplied, Training, inspect
from ai.training.prose.free.metrics import LIMIT
from ai.training.prose.free.questions import Prompt
from ai.training.prose.free.sample import GROUPS
from ai.training.prose.free.score import Score, write
from ai.training.prose.live.engine import Reader
from ai.training.prose.run import home

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.free.score import Panels
    from ai.training.prose.live.names import Words


type Key = tuple[str, int, str, int, int]


def ledger(path: Path) -> dict[Key, Words]:
    """Read all six checks in each source for every repetition in the two streams."""
    out = {}
    with path.open(encoding="ascii") as f:
        rows = csv.reader(f, delimiter="\t")
        header = next(rows)
        if (
            header[:5] != ["sample", "n", "method", "start", "d"]
            or header[5:11] != ["seen", "any", "exact", "near", "halves", "literal"]
            or header[11:17] != ["h_" + k for k in header[5:11]]
        ):
            raise ValueError("Unknown source table")
        for sample, n, tag, p, d, *fields in rows:
            if tag not in {ORIGINAL, "author"}:
                continue
            key = (sample, int(n), tag, int(p), int(d))
            if key in out:
                raise ValueError(("Duplicate", key))
            out[key] = tuple(map(int, fields[:12]))
    return out


def include(s: Score, o: Opening) -> tuple[Prompt, Words]:
    """Restore original numeric IDs. Unseen numbers are all outside training."""
    rows = []
    r = o.row
    j = r
    while j > 0 and s.pages[j - 1] == o.page:
        j -= 1
    for i in range(j, r):
        rows.append(tuple(s.words[s.starts[i] : s.starts[i + 1] - 1]))
    p = s.starts[r] + o.cut
    q = Prompt(tuple(rows), tuple(s.words[s.starts[r] : p]))
    return q, tuple(s.words[p : min(p + LIMIT, s.starts[r + 1] - 1)])


def compare(root: Path, t: Training, s: Score, expected: dict[Key, Words]) -> Panels:
    """Check every key, displacement and answer, including overlapping starts."""
    counts: Panels = {}
    for sample in GROUPS:
        for method in (ORIGINAL, "author"):
            counts[(sample, method)] = Counter(
                drafts=0, with_repeat=0, pairs=0, answers=0
            )
        for o, drafts in outcomes(root / sample):
            q, author = include(s, o)
            given = Supplied(q)
            for tag, w in ((ORIGINAL, drafts[ORIGINAL].words), ("author", author)):
                events = inspect(t, given, w)
                c = counts[(sample, tag)]
                c["drafts"] += 1
                c["with_repeat"] += bool(events)
                for i, d, train, h in events:
                    key = (sample, o.n, tag, i, d)
                    source = expected.pop(key)
                    if source != (*train, *h):
                        raise ValueError((key, source, train, h))
                    c["pairs"] += 1
                    c["answers"] += len(source)
    if expected:
        raise ValueError(("Missing repeats", len(expected)))
    return counts


def run(split: str, *, pilot: bool) -> None:
    """Check only sealed ledgers after both writers have finished."""
    base = home(pilot=pilot)
    s = Score(base, split)
    root = base / "prose" / "free" / "echo" / split
    natural = home(pilot=False) / "prose" / "free" / "echo" / "natural"
    rows = ledger(natural / ("pilot" if pilot else split) / "repeats.tsv")
    with Reader(pilot=pilot) as r:
        table = compare(root, Training(r), s, rows)
    write(table, root / "verified.tsv", ("sample", "method"))
    print((root / "verified.tsv").read_text(encoding="ascii"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot)
