"""Compare sealed decisions with the newer paragraph, including unchanged passages."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import (
    SOURCE,
    extract,
    observations,
    pairs,
)
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.write import (
    METHODS,
    Choice,
    Writer,
    bounded,
    count,
    eligible,
    score_pattern,
    surface,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.movement.data import (
        Pair,
        Pieces,
    )
    from ai.training.revisions.movement.run import Experiment


class Result(NamedTuple):
    """A proposed placement, its diagnostics and same-site controls."""

    choice: Choice
    p: Pieces
    hit: bool
    stayed: bool
    whole: bool
    fixed: bool
    order: bool
    facing: bool
    observed: bool
    majority: bool
    role: str


class Row(NamedTuple):
    """Judge one old paragraph, supplying complete outcomes for every method."""

    index: int
    pair: Pair
    cohort: str
    observed: bool
    replies: dict[str, Result | None]

    @property
    def changed(self) -> bool:
        """Check the whole paragraph with case retained."""
        return self.pair.new != self.pair.old


def read_choices(line: str, seq: int) -> dict[str, Choice | None]:
    """Require an explicit decision or abstention in every column."""
    k, *rest = line.split()
    if int(k) != seq:
        raise ValueError("Decision order changed")
    return {
        label: None if key == "-" else Choice(*map(int, key.split(",")))
        for label, key in zip(METHODS, rest, strict=True)
    }


def dates(split: str) -> dict[int, tuple[int, str]]:
    """Check revision chronology only when scoring."""
    result = {}
    with (SOURCE / f"{split}.dates.tsv").open(encoding="ascii") as f:
        for line in f:
            page, rev, day = line.split()
            era = (
                "early"
                if day < "2023-10-01"
                else "late"
                if day >= "2024-01-01"
                else "interim"
            )
            result[int(page)] = (int(rev), era)
    return result


def outcome(
    writer: Writer, c: Choice, pair: Pair, new: str, truth: set[tuple[int, Pieces]]
) -> Result:
    """Check the original scope before inspecting occupied positions in the newer text."""
    rule = writer.prior.rules[c.rule]
    if not score_pattern(rule, pair.old, c.at):
        raise ValueError("No old-text match")
    p = rule.frame.placement(pair.old, c.at)
    old = surface((START, *pair.old, END))
    if not eligible(p, old, pair.old, c.at):
        raise ValueError("Ineligible proposal")
    end = c.at + len(p.old)
    actual = pair.old[: c.at] + p.new + pair.old[end:] == pair.new
    proposed = (
        p.new,
        p.old,
        p.original_order,
        p.original_surround,
        p.facing,
    )
    hits = [bool(count(new, bounded(pair.old, c.at, p, t))) for t in proposed]
    if actual and not hits[0]:
        raise ValueError("Whole paragraph match without the proposed local result")
    return Result(
        c,
        p,
        hits[0],
        hits[1],
        actual,
        hits[2],
        hits[3],
        hits[4],
        (c.at, p) in truth,
        2 * rule.pages > writer.prior.pages[c.rule],
        writer.roles.status(p),
    )


def observed(file: Path) -> dict[int, set[tuple[int, Pieces]]]:
    """Locate actual crossings after writing. They never restrict eligible old rows."""
    values: defaultdict[int, set[tuple[int, Pieces]]] = defaultdict(set)
    with file.open(encoding="utf-8") as f:
        for e in observations(f):
            values[e.ref.old_row].add((e.i, e.parts))
    return dict(values)


def results(trial: Experiment, writer: Writer) -> Iterator[Row]:
    """Audit source identity before scoring every emitted and absent proposal."""
    chronology = dates(trial.split)
    truth = observed(trial.directory / f"{trial.split}.mov")
    with (
        trial.paired(trial.split).open(encoding="utf-8") as src,
        trial.input.open(encoding="utf-8") as texts,
        trial.ledger.open(encoding="ascii") as ledger,
    ):
        for i, (pair, old, line) in enumerate(
            zip(pairs(src), texts, ledger, strict=True)
        ):
            rev, era = chronology[pair.ref.page]
            if tuple(old.split()) != pair.old or rev != pair.ref.revision:
                raise ValueError("Old row or revision changed")
            actual = truth.get(pair.ref.old_row, set())
            new = surface((START, *pair.new, END))
            decisions = read_choices(line, i)
            scored = {
                c: outcome(writer, c, pair, new, actual)
                for c in set(decisions.values())
                if c is not None
            }
            replies = {
                key: None if c is None else scored[c] for key, c in decisions.items()
            }
            yield Row(i, pair, era, bool(actual), replies)


@dataclass(slots=True)
class Summary:
    """Keep paired changes and page totals next to the denominator."""

    sent: int = 0
    pages: int = 0
    moved: int = 0
    stayed: int = 0
    both: int = 0
    neither: int = 0
    exact: int = 0
    copy_exact: int = 0
    fixed: int = 0
    order: int = 0
    facing: int = 0
    both_fixed: int = 0
    both_order: int = 0
    both_facing: int = 0
    observed: int = 0
    pages_up: int = 0
    pages_down: int = 0
    pages_full_up: int = 0
    pages_full_down: int = 0
    _last: int = -1
    _local: int = 0
    _full: int = 0

    def page(self, number: int) -> None:
        """Finalize page signs exactly once, even with many changed paragraphs."""
        if number != self._last:
            if self._last != -1:
                self.pages += 1
                self.pages_up += int(self._local > 0)
                self.pages_down += int(self._local < 0)
                self.pages_full_up += int(self._full > 0)
                self.pages_full_down += int(self._full < 0)
            self._last = number
            self._local = self._full = 0

    def add(self, entry: Row, r: Result) -> None:
        """Compare each candidate with no change and three partial interventions."""
        self.page(entry.pair.ref.page)
        self._local += int(r.hit) - int(r.stayed)
        self._full += int(r.whole) - int(not entry.changed)
        self.sent += 1
        self.moved += r.hit
        self.stayed += r.stayed
        self.both += r.hit and r.stayed
        self.neither += not (r.hit or r.stayed)
        self.exact += r.whole
        self.copy_exact += not entry.changed
        self.fixed += r.fixed
        self.order += r.order
        self.facing += r.facing
        self.both_fixed += r.hit and r.fixed
        self.both_order += r.hit and r.order
        self.both_facing += r.hit and r.facing
        self.observed += r.observed


def slices(row: Row, r: Result, *, full: bool) -> Iterator[str]:
    """Use the same held-out pairs in every comparison."""
    yield "issued"
    yield "changed" if row.changed else "identical"
    if row.observed:
        yield "with_crossing"
    yield row.cohort
    yield r.role
    digit = any(w.isdecimal() for w in r.p.old)
    if not digit:
        yield "no_decimal"
    multi = max(len(r.p.x), len(r.p.y)) > 1
    if multi:
        yield "multiple"
    if not full:
        return
    yield from details(r, digit=digit, multi=multi)


def details(r: Result, *, digit: bool, multi: bool) -> Iterator[str]:
    """Characterize mass, length, and exposure of the main procedure."""
    if digit:
        yield "decimal"
    if multi and not digit:
        yield "multiple_no_decimal"
    if sorted(r.p.old) == sorted(r.p.new):
        yield "same_mass"
    if len(r.p.new) != len(r.p.old):
        yield "longer" if len(r.p.new) > len(r.p.old) else "shorter"
    if r.role != "seen":
        yield "fresh_exchange"
        if not digit:
            yield "fresh_no_decimal"
    if r.p.new != r.p.original_surround:
        yield "different_surround"
        if multi:
            yield "multiple_surround"
    if all(w.isalpha() for w in (*r.p.x, *r.p.y)):
        yield "letters"


@dataclass(slots=True)
class Compare:
    """Pair method and alternative over all paragraphs, keeping the fallback."""

    changed: int = 0
    first: int = 0
    other: int = 0
    local_first: int = 0
    local_other: int = 0
    both_issued: int = 0
    both_win_local: int = 0
    both_lose_local: int = 0

    def add(self, row: Row, a: Result | None, b: Result | None) -> None:
        """Retain the original paragraph when there is no accepted move."""
        sa = (a.choice.at, a.p.new, len(a.p.old)) if a else None
        sb = (b.choice.at, b.p.new, len(b.p.old)) if b else None
        if sa == sb:
            return
        self.changed += 1
        first = a.whole if a else not row.changed
        other = b.whole if b else not row.changed
        self.first += first and not other
        self.other += other and not first
        h = bool(a and a.hit)
        g = bool(b and b.hit)
        self.local_first += h and not g
        self.local_other += g and not h
        if a and b:
            self.both_issued += 1
            self.both_win_local += h and not g
            self.both_lose_local += g and not h


def table[T: Summary | Compare](
    file: Path, rows: dict[tuple[str, ...], T], header: str
) -> None:
    """Publish scalar counts only."""
    sample = next(iter(rows.values()))
    columns = [f.name for f in fields(sample) if not f.name.startswith("_")]
    with file.open("w", encoding="utf-8") as out:
        print(header, *columns, sep="\t", file=out)
        for key, r in sorted(rows.items()):
            print(*key, *(getattr(r, s) for s in columns), sep="\t", file=out)


def summarize(trial: Experiment, writer: Writer) -> None:
    """Keep all eligible rows as the denominator, including those with no proposals."""
    totals: Counter[str] = Counter()
    grouped: defaultdict[tuple[str, ...], Summary] = defaultdict(Summary)
    paired: defaultdict[tuple[str, ...], Compare] = defaultdict(Compare)
    grouped.update(
        ((gate, name, "issued"), Summary())
        for gate in ("any", "majority")
        for name in METHODS
    )
    pages: set[int] = set()
    first: dict[str, int] = {}
    last = -1
    for row in results(trial, writer):
        page = row.pair.ref.page
        if page != last:
            if page in pages:
                raise ValueError("Page order changed")
            pages.add(page)
            last = page
        totals.update(("rows", row.cohort))
        totals["changed"] += row.changed
        totals["with_crossing"] += row.observed
        for threshold in ("any", "majority"):
            base = row.replies["all"]
            base = base if base and (threshold == "any" or base.majority) else None
            for method, x in row.replies.items():
                r = x if x and (threshold == "any" or x.majority) else None
                if method != "all":
                    paired[(threshold, method)].add(row, base, r)
                if r is not None:
                    for label in slices(row, r, full=method == "all"):
                        grouped[(threshold, method, label)].add(row, r)
                    if method == "all" and first.get(threshold) != page:
                        first[threshold] = page
                        grouped[(threshold, method, "first")].add(row, r)
    totals["pages"] = len(pages)
    for s in grouped.values():
        s.page(-1)
    prefix = trial.directory / trial.split
    table(prefix.with_suffix(".summary.tsv"), grouped, "threshold\tmethod\tgroup")
    table(prefix.with_suffix(".compared.tsv"), paired, "threshold\talternative")
    with prefix.with_suffix(".outcomes.tsv").open("w", encoding="ascii") as out:
        for k, n in sorted(totals.items()):
            print(k, n, sep="\t", file=out)
    print("opportunities", dict(totals), flush=True)
    for threshold in ("any", "majority"):
        report = grouped[(threshold, "all", "issued")]
        print(
            threshold,
            report.sent,
            report.moved,
            report.stayed,
            "full",
            report.exact,
            report.copy_exact,
            flush=True,
        )


def measure(trial: Experiment) -> None:
    """Read the decision ledger before evaluating the new text."""
    if not trial.ledger.is_file():
        raise FileNotFoundError("Issue decisions before scoring")
    writer = Writer(trial.movements)
    extract(
        trial.paired(trial.split),
        trial.directory / f"{trial.split}.mov",
        trial.directory,
    )
    summarize(trial, writer)
