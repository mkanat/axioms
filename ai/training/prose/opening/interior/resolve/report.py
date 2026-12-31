"""Score the sealed fallback choices and verify their full paragraph effects."""

from __future__ import annotations

import argparse
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.report import score
from ai.training.prose.opening.interior.resolve.run import (
    ARMS,
    DEST,
    FILES,
    HERE,
    starts,
)
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import WRITTEN, Text, mapped, numbers
from ai.training.prose.opening.run import compile_cpp
from ai.training.recurrence.interior.report import Paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.resolve.run import Start
    from ai.training.prose.opening.ledger import Tokens

SHARED = ("all", "clear", "first_row", "later_row", "new")
DETAIL = (*SHARED, "first_page", "first_both", "both")
METHODS = (*ARMS, *FILES)
QUICK = ("edge", "tie", "keep", "both_tie")
PAIRS = (
    ("keep", "edge"),
    ("both_tie", "edge"),
    ("both_tie", "tie"),
    ("both_tie", "both_edge"),
    ("both_tie", "both_mass"),
    ("both_tie", "both_reverse"),
)


class Reference(NamedTuple):
    """Observed completion in original paragraph and article order."""

    page: int
    n: int
    expected: Tokens
    first: bool
    clear: bool
    unseen: bool


class Evidence:
    """Read held-out words only in this scoring pass."""

    def __init__(self, kind: str, split: str) -> None:
        """Load the exposure screens for the full paragraph evaluation."""
        source, _, _ = directories(kind)
        data = source / "prose" / split
        self.target = Text(data)
        self.pages = numbers(data / "pages")
        overlap = data.parent / "overlap"
        self.seen = numbers(overlap / f"{split}.six") if kind == "full" else None
        self.rows = numbers(overlap / f"{split}.rows") if kind == "full" else None

    def reference(self, record: Start) -> Reference:
        """Independently verify request addresses and the exposure length."""
        q = record.entry
        row = q.row
        data = self.target
        pos = data.starts[row] + q.cut
        n = data.starts[row + 1] - pos - 1
        if q.number != pos - row - 3 or n < 0:
            raise ValueError("Wrong writing position")
        page = self.pages[row]
        first = not row or self.pages[row - 1] != page
        clear = self.rows is not None and not any(self.rows[2 * row : 2 * row + 2])
        unseen = self.seen is not None and not self.seen[q.number]
        if self.seen is not None and (n < 6) != (self.seen[q.number] == 2**32 - 1):
            raise ValueError("Wrong visible exposure length")
        answer = tuple(data.text[pos : pos + min(n, 6)])
        return Reference(
            page, n, answer + (0,) * (6 - len(answer)), first, clear, unseen
        )


@dataclass
class Summary:
    """Accumulate paired hits over all requests of a panel."""

    n: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    articles: set[int] = field(default_factory=set)
    counts: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, r: Reference, p: dict[str, Tokens], *, full: bool) -> None:
        """Use the same reference length, article and baseline within this cut."""
        self.n += 1
        self.two += r.n >= 2
        self.three += r.n >= 3
        self.six += r.n >= 6
        if r.n >= 6:
            self.articles.add(r.page)
        for name in METHODS if full else QUICK:
            self.counts[name].add(r.page, r.n, r.expected, p[name], p["keep"])
        if full:
            for trial, base in PAIRS:
                self.counts[trial + "-" + base].add(
                    r.page, r.n, r.expected, p[trial], p[base]
                )

    def show(self, name: str) -> None:
        """Display full horizon and paired results."""
        print("panel", name, self.n, self.two, self.three, self.six, len(self.articles))
        for k, s in self.counts.items():
            print(k, *s.counts())


def panels(
    x: Start, r: Reference, last: int, last_tie: int, *, earlier: bool
) -> Iterator[str]:
    """Define first cuts before any condition on future length."""
    q = x.entry
    yield "all"
    if not earlier:
        yield "first_row" if r.first else "later_row"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"
    if last != r.page:
        yield "first_page"
    if x.tied:
        yield "both"
        if r.page != last_tie:
            yield "first_both"
    else:
        yield "single_site" if x.sites == 1 else "sole_winner"
    yield "all_once" if q.top == 1 else "multiple"
    yield "return" if q.step < 6 else "literal_site"
    yield "longer" if q.length > x.width else "shorter_or_equal"
    yield "whole_tail" if q.right == x.width else "part_tail"


def summarize(split: str, kind: str) -> dict[str, Summary]:
    """Evaluate all methods on the active ties, including unchanged responses."""
    data = Evidence(kind, split)
    path = DEST if kind == "full" else DEST / kind
    table: dict[str, Summary] = defaultdict(Summary)
    last = last_tie = -1
    for x in starts(path / f"{split}.table"):
        replies = x.choices()
        r = data.reference(x)
        for k in panels(x, r, last, last_tie, earlier=kind == "earlier"):
            table[k].add(r, replies, full=k in DETAIL)
        last = r.page
        if x.tied:
            last_tie = r.page
    return table


def verify_files(split: str, data: Path, root: Path) -> None:
    """Independently check every override against One or the earlier alignment."""
    eligible = {s.entry.number: s for s in starts(root / f"{split}.table")}
    ordinary = WRITTEN.iter_unpack(mapped(data / f"{split}.primary"))
    saved = {k: WRITTEN.iter_unpack(mapped(root / f"{split}.{k}")) for k in FILES}
    for row in ordinary:
        case = eligible.pop(row[0], None)
        desired = dict.fromkeys(FILES, row)
        if case:
            updates = case.choices()
            if updates["edge"] != row[1:]:
                raise ValueError("Wrong earlier override")
            desired = {k: (row[0], *updates[k]) for k in FILES[1:]} if case.tied else {}
        for k, r in desired.items():
            if next(saved[k]) != r:
                raise ValueError((k, row[0], "Override mismatch"))
    if eligible or any(next(s, None) for s in saved.values()):
        raise ValueError("Unmatched proposal")


def old_baseline(split: str) -> dict[str, dict[str, Tokens]]:
    """Reuse full earlier measurements for additive checks on the same positions."""
    records = HERE.parents[3] / "recurrence" / "single" / f"{split}.txt"
    for line in records.read_text(encoding="ascii").splitlines():
        if line.startswith("one longer_return all "):
            raw = tuple(map(int, line.split()[3:]))
            return {"all": {"one": raw[:11], "edge": raw[:6] + raw[11:16]}}
    raise ValueError("Missing original full score")


def baseline(split: str) -> dict[str, dict[str, Tokens]]:
    """Load original all-cut totals from the earlier transfer."""
    raw = (HERE.parent / f"{split}-report.txt").read_text(encoding="ascii")
    totals: dict[str, dict[str, Tokens]] = defaultdict(dict)
    for line in raw.splitlines():
        if line.startswith("all-cut ") and not line.startswith("all-cut group"):
            _, k, name, *v = line.split()
            totals[k][name] = tuple(map(int, v))
    return totals


def total(base: Tokens, trial: Paired, edge: Paired) -> Tokens:
    """Only active ties can contribute to the full change."""
    a, b = trial.counts(), edge.counts()
    return (*base[:6], *(base[6 + i] + a[i] - b[i] for i in range(5)))


def verify_prior(split: str, kind: str, summary: Summary) -> None:
    """Compare active opportunities and hits to the saved original report."""
    earlier = kind == "earlier"
    folder = HERE.parents[3] / "recurrence" / "interior" if earlier else HERE.parent
    report = (folder / f"{split}-report.txt").read_text(encoding="ascii")
    label = "panel tie " if earlier else "panel all "
    body = report.split(label, 1)[1].split("panel ", 1)[0]
    first, *methods = body.splitlines()
    counts = list(map(int, first.split()))
    original = {
        line.split()[0]: tuple(map(int, line.split()[1:6]))
        for line in methods
        if not line.startswith("pair ")
    }
    if counts[:4] != [summary.n, summary.two, summary.three, summary.six] or counts[
        -1
    ] != len(summary.articles):
        raise ValueError("Wrong active denominator")
    for name, old in zip(ARMS, ("edge", "tie", "tie_mass", "tie_reverse"), strict=True):
        if summary.counts[name].counts()[:5] != original[old]:
            raise ValueError(("Wrong active score", name))


def complete(split: str, kind: str, tables: dict[str, Summary]) -> None:
    """Verify every new full switch using the independent paragraph scorer."""
    earlier = kind == "earlier"
    totals = old_baseline(split) if earlier else baseline(split)
    verify_prior(split, kind, tables["all"])
    if not earlier:
        source, data, _ = directories(kind)
        verify_files(split, data, DEST)
        with tempfile.TemporaryDirectory(dir=DEST) as temp:
            exe = compile_cpp(HERE.parents[2] / "score.cpp", Path(temp))
            for name in FILES:
                rows = score(exe, source, split, DEST / f"{split}.{name}")
                for k, values in rows.items():
                    if values[:11] != totals[k]["one"]:
                        raise ValueError("Wrong comparison")
                    totals[k][name] = values[:6] + values[11:16]
    print("all-cut group rule articles rows n n2 n3 n6 one two three six full")
    for k, base in totals.items():
        panel = tables[k].counts
        print("all-cut", k, "one", *base["one"])
        for name in METHODS:
            expected = total(base["edge"], panel[name], panel["edge"])
            if name in base and base[name] != expected:
                raise ValueError((k, name, "Local and complete counts disagree"))
            print("all-cut", k, name, *expected)


def run(split: str, kind: str) -> None:
    """Print the same checks on the retrospective and transported panels."""
    tables = summarize(split, kind)
    complete(split, kind, tables)
    print("panel name n n2 n3 n6 articles6")
    print(
        "rule one two three six full changes6 gains6 losses6 up6 down6 changes1 gains1 losses1 up1 down1"
    )
    for k, entry in tables.items():
        entry.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--earlier", action="store_true")
    args = parser.parse_args()
    run(args.split, "earlier" if args.earlier else "full")
