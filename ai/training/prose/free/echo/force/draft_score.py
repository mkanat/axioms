"""Match free continuations on the article's first actual exact change."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.live import METHODS
from ai.training.prose.free.echo.force.read import sample
from ai.training.prose.free.echo.force.run import checked, verify
from ai.training.prose.free.echo.report import references
from ai.training.prose.free.metrics import Result, cycle, measure, prefix, repeated
from ai.training.prose.free.score import Score, paired, write
from ai.training.prose.run import home

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.score import Panels, Tally
    from ai.training.prose.live.names import Words


PAIRS = (
    ("once", "three"),
    ("repeat", "three"),
    ("received", "three"),
    ("repeat", "once"),
    ("received", "once"),
    ("repeat", "received"),
    ("three", "six"),
    ("once", "six"),
)


def decode(f: TextIO, n: int, k: str) -> Result:
    """Verify identities and stops before comparing outcomes."""
    q, name, reason, ids = f.readline().rstrip("\n").split("\t")
    words = tuple(map(int, ids.split()))
    if (int(q), name) != (n, k) or not all(words) or len(words) > 36:
        raise ValueError("Illegal output")
    if reason not in {"End", "abstain", "limit"} or (reason == "limit") != (
        len(words) == 36
    ):
        raise ValueError("Length disagrees with stop")
    return Result(words, reason)


def extra(goal: Result, r: Result, seen: set[Words], last: Words) -> Tally:
    """Include the first three-position decision alongside common depths."""
    c = Counter(measure(goal, r, seen, last))
    c.update(
        through3=int(r.through[:3] == goal.through[:3]),
        correct3=int(prefix(r.words, goal.words) >= 3),
        n3=int(len(goal.words) >= 3),
    )
    return c


def matched(a: Result, b: Result) -> Tally:
    """Count repeats through the common number of real positions."""
    n = min(len(a.words), len(b.words))
    return Counter(
        common7=int(n >= 7),
        after_repeat=int(repeated(a.words[:n])),
        before_repeat=int(repeated(b.words[:n])),
        after_period=int(bool(cycle(a.words[:n]))),
        before_period=int(bool(cycle(b.words[:n]))),
    )


def counts(score: Score, source: Path, folder: Path) -> tuple[Panels, Panels]:
    """Require the same ordinary and changed decisions before the first resumption."""
    tables: Panels = defaultdict(Counter)
    comparisons: Panels = defaultdict(Counter)
    with (folder / "drafts.tsv").open(encoding="ascii") as f:
        for item in sample(source, folder / "trials"):
            q = item.q
            values = {k: decode(f, q.n, k) for k in METHODS}
            for group in (("three", "six"), ("once", "received", "repeat")):
                if len({values[k].through[:3] for k in group}) != 1:
                    raise ValueError(("Different first steps", q))
            if values["once"].through[:3] == values["three"].through[:3]:
                raise ValueError(("Expected an intervention", q))
            goal, seen, last = references(score, q)
            values["author"] = goal
            cells = {k: extra(goal, d, seen, last) for k, d in values.items()}
            scopes = ["all"]
            if not any(score.overlap[2 * q.row : 2 * q.row + 2]):
                scopes.append("clear")
            if cells["once"]["through3"]:
                scopes.append("won_first")
            elif cells["three"]["through3"]:
                scopes.append("lost_first")
            else:
                scopes.append("neither_first")
            for scope in scopes:
                for k, c in cells.items():
                    tables[(scope, k)].update(c)
                for new, old in PAIRS:
                    a, b = values[new], values[old]
                    results = paired(cells[old], cells[new], b, a)
                    results.update(matched(a, b))
                    comparisons[(scope, new, old)].update(results)
        if f.read(1):
            raise ValueError("Surplus drafts")
    return tables, comparisons


def run(split: str, *, pilot: bool) -> None:
    """Read the reference from a separate process after sealing all paths."""
    folder = checked(split, pilot=pilot)
    verify(folder, "drafts", ("issued.sha256", "drafts.tsv", "steps.tsv"))
    base = home(pilot=pilot)
    score = Score(base, split)
    tables, comparisons = counts(score, base / "prose" / split, folder)
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        write(tables, stage / "outcomes.tsv", ("scope", "method"))
        write(comparisons, stage / "pairs.tsv", ("scope", "method", "baseline"))
        summaries = [
            (stage / k).replace(folder / k) for k in ("outcomes.tsv", "pairs.tsv")
        ]
        stamp([folder / "drafts.sha256", *summaries], stage / "draft_score.sha256")
        (stage / "draft_score.sha256").replace(folder / "draft_score.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot)
