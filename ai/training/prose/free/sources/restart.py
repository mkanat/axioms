"""After an exact unseen six, check what the newly aligned training sites can supply."""

from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copyfile
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.checks.chains import successful
from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial
from ai.training.prose.combined.run import stamp
from ai.training.prose.free.sources.passages import Table
from ai.training.prose.free.sources.run import SCRATCH

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterator

    from ai.training.prose.combined.checks.report import Row


class Bounds(NamedTuple):
    """Three nested limits, using only training witnesses."""

    attached: bool
    sixes: bool
    singles: bool


def bounds(widths: tuple[int, ...]) -> Bounds:
    """Project the author's widths from the common opening six positions later."""
    h = len(widths) - 1
    if h not in {6, 12} or any(widths[i + 1] > widths[i] + 1 for i in range(h)):
        raise ValueError(("Invalid sequence of widths", widths))
    attached = widths[0] > 0 and widths[-1] == widths[0] + h
    sixes = all(x > 6 for x in widths[6::6])
    singles = all(x > 1 for x in widths[1:])
    if not attached <= sixes <= singles:
        raise ValueError("Broken nesting")
    return Bounds(attached, sixes, singles)


class Case(NamedTuple):
    """A fresh initial success. All positions in this record start after those six."""

    n: int
    pos: int
    page: int
    source: str
    clear: bool
    available: int
    exact: int


def cases(trial: Trial, starts: memoryview[int]) -> Iterator[Case]:
    """Reconcile two independent event ledgers, retaining exact real lengths only."""
    folder = trial.work.parent.parent / "chains"
    events = folder / trial.work.name / "events.tsv"
    if not events.exists():
        events = folder / "agreement" / trial.work.name / "events.tsv"
    matches = successful(rows(events))
    prior = -1
    for r in rows(trial.work / "events.tsv"):
        if r["trial"] != "six":
            continue
        n, i = int(r["cut"]), int(r["row"])
        check = matches.pop(n)
        q = case(r, check, starts[i], starts[i + 1])
        if q.n <= prior:
            raise ValueError("Fresh successes out of order")
        prior = q.n
        yield q
    if matches:
        raise ValueError("Missing fresh successes")


def case(r: Row, chain: Row, start: int, end: int) -> Case:
    """Check that both ledgers refer to exactly the same author positions."""
    n = int(r["cut"])
    pos = n + int(r["row"]) + 3
    visible = pos - start
    if (
        visible != int(chain["visible"])
        or visible < 1
        or r["page"] != chain["page"]
        or r["row"] != chain["row"]
    ):
        raise ValueError(("Different opening", r, chain))
    available = end - 1 - pos - 6
    exact = int(chain["combined_whole_6"].partition(".")[0]) - 6
    if not 0 <= exact <= available:
        raise ValueError(("Chain beyond End", r, chain))
    return Case(
        n + 6,
        pos + 6,
        int(r["page"]),
        r["source"],
        bool(int(r["clear"])),
        available,
        exact,
    )


def add(c: Counter[str], limits: Bounds, *, combined: bool, one: bool) -> None:
    """Locate actual hits inside the successive availability bounds."""
    c["n"] += 1
    c["attached"] += limits.attached
    c["sixes"] += limits.sixes
    c["singles"] += limits.singles
    c["one"] += one
    c["combined"] += combined
    c["both"] += combined and one
    c["combined_attached"] += combined and limits.attached
    c["combined_sixes"] += combined and limits.sixes
    c["combined_singles"] += combined and limits.singles


class Study:
    """Keep the One answer separate from the sites available before choosing."""

    def __init__(self, t: Trial) -> None:
        """Use the same authenticated paragraph and literal evidence as the writers."""
        self.words = numbers(t.inputs / "text")
        self.starts = numbers(t.inputs / "starts")
        self.training = numbers(t.home / "links" / "index" / "text")
        self.one = numbers(t.home / "prose" / "literal" / f"{t.split}.one")

    def extension(self, q: Case, h: int) -> bool:
        """Follow whole One proposals only while they reproduce the real prefix."""
        for i in range(0, h, 6):
            p = self.one[8 * (q.n + i) + 3]
            if (
                not p
                or self.training[p + 1 : p + 7] != self.words[q.pos + i : q.pos + i + 6]
            ):
                return False
        return True

    def record(self, table: Table, q: Case, h: int, *, first: bool) -> None:
        """Compare actual decisions to every bound and check single-site necessity."""
        i = 8 * q.n
        w = tuple(self.one[i : i + 8 * (h + 1) : 8])
        sites = self.one[i + 1]
        if w[0] >= 6 or bool(w[0]) != bool(sites):
            raise ValueError(("Initial six was not new", q, w, sites))
        limits = bounds(w)
        one = self.extension(q, h)
        if (one and not limits.attached) or (sites == 1 and one != limits.attached):
            raise ValueError(("One violated the support bound", q, w, sites))
        tier = "multiple" if sites > 1 else "single" if sites else "none"
        labels = ["all", tier, "from_" + q.source, f"width{w[0]}"]
        if q.clear:
            labels.append("clear")
        if first:
            labels.append("first_article")
        for label in labels:
            add(table.at(str(h), label), limits, combined=q.exact >= h, one=one)


def run(t: Trial, *, publish: bool) -> None:
    """Evaluate the all-opening check separately from the sampled free writers."""
    if t.pilot and publish:
        raise ValueError("Do not publish pilot results")
    target = SCRATCH / t.work.name
    target.mkdir(parents=True, exist_ok=True)
    study = Study(t)
    table = Table("length scope")
    prior = {6: -1, 12: -1}
    total = 0
    for q in cases(t, study.starts):
        total += 1
        for h, previous in prior.items():
            if q.available >= h:
                study.record(table, q, h, first=q.page != previous)
                prior[h] = q.page
    print(total, "fresh exact starts reconciled")
    path = target / "restart.tsv"
    table.write(path)
    if publish:
        folder = Path("ai/training/prose/free/sources") / t.split
        folder.mkdir(exist_ok=True)
        stamp([copyfile(path, folder / path.name)], folder / "restart_counts.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    run(Trial(args.split, args.pilot), publish=args.publish)
