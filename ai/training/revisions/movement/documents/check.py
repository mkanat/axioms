"""Score paragraph exchange separately from matching order and exact text."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from itertools import groupby, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.documents.issue import METHODS, Writer, read
from ai.training.revisions.movement.documents.project import cells, ends, group, sites
from ai.training.revisions.movement.score import dates

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.movement.documents.issue import Choice
    from ai.training.revisions.movement.documents.project import Cells
    from ai.training.revisions.movement.run import Experiment


class Record(NamedTuple):
    """Full passages are available only to the evaluator."""

    page: int
    rev: int
    start: int
    dest: int
    old: bytes
    new: bytes

    @classmethod
    def parse(cls, raw: bytes) -> Record:
        """Preserve the original tokenization when checking complete paragraphs."""
        a, b, c, d, x, y = raw.removesuffix(b"\n").split(b"\t")
        return cls(int(a), int(b), int(c), int(d), x, y)

    def project(self) -> tuple[int, Cells]:
        """Independently verify the old landmarks."""
        h, t = ends(self.old).decode().split("\t")
        return self.start, cells(h, t)


class Page:
    """Keep both raw and retained positions. New numbers need not be consecutive."""

    def __init__(self, items: list[Record]) -> None:
        """Find the actual order of the matching paragraphs."""
        self.items = items
        n = len(items)
        self.order = sorted(range(n), key=lambda i: items[i].dest)
        self.actual = list(range(n))
        self.new = [items[i].new for i in self.order]
        self.old = [p.old for p in items]
        self.same_order = self.order == self.actual
        self.same_text = self.old == self.new
        self.ranks = {i: k for k, i in enumerate(self.order)}
        self.turned = {
            i for i, j in pairwise(self.actual) if self.ranks[i] == self.ranks[j] + 1
        }

    def distance(self, i: int) -> int:
        """Displacement of Y from X in the retained sequence."""
        return self.ranks[i + 1] - self.ranks[i]

    def swapped(self, i: int) -> list[int]:
        """One authorized intervention, holding the other source positions fixed."""
        indices = self.actual.copy()
        indices[i], indices[i + 1] = indices[i + 1], indices[i]
        return indices


@dataclass(slots=True)
class Counts:
    """A single decision per page, with both directions and full recovery."""

    offers: int = 0
    swapped: int = 0
    stayed: int = 0
    any_reverse: int = 0
    unchanged_swap: int = 0
    unchanged_stay: int = 0
    adjacent_old: int = 0
    adjacent_swap: int = 0
    adjacent_stay: int = 0
    order: int = 0
    order_copy: int = 0
    text: int = 0
    text_copy: int = 0
    changed_order_wins: int = 0
    changed_order_losses: int = 0
    same_site_as_location: int = 0
    swap_win: int = 0
    swap_loss: int = 0
    last_win: int = 0
    last_loss: int = 0

    def add(self, page: Page, c: Choice, control: Choice | None) -> None:
        """Count agreement with the later order or wording in each distinct scope."""
        i = c.at
        x, y = page.items[i : i + 2]
        d = page.distance(i)
        unchanged = x.old == x.new and y.old == y.new
        self.offers += 1
        self.swapped += d == -1
        self.stayed += d == 1
        last = page.distance(len(page.items) - 2)
        self.last_win += d == -1 and last != -1
        self.last_loss += d != -1 and last == -1
        self.any_reverse += d < 0
        self.unchanged_swap += d == -1 and unchanged
        self.unchanged_stay += d == 1 and unchanged
        adjacent = x.start + 1 == y.start
        self.adjacent_old += adjacent
        self.adjacent_swap += adjacent and x.dest == y.dest + 1
        self.adjacent_stay += adjacent and x.dest + 1 == y.dest
        order = page.swapped(i)
        self.order += order == page.order
        self.order_copy += page.same_order
        self.text += [page.old[j] for j in order] == page.new
        self.text_copy += page.same_text
        if control:
            k = control.at
            self.same_site_as_location += i == k
            self.swap_win += d == -1 and page.distance(k) != -1
            self.swap_loss += d != -1 and page.distance(k) == -1
            self.changed_order_wins += i != k and order == page.order
            self.changed_order_losses += i != k and page.swapped(k) == page.order


def labels(page: Page, era: str) -> Iterator[str]:
    """Use chronology and subsequent movement only after sealing forecasts."""
    yield "offered"
    yield era
    if not page.same_order:
        yield "changed_order"
    if page.turned:
        yield "contains_turn"
    if len(page.items) > 2:
        yield "several"


def save(
    root: Path, totals: Counter[str], groups: dict[tuple[str, str], Counts]
) -> None:
    """Report opportunity and policy tables including abstention denominators."""
    with root.with_suffix(".document_totals.tsv").open("w", encoding="ascii") as out:
        print("measure", "count", sep="\t", file=out)
        for key, n in sorted(totals.items()):
            print(key, n, sep="\t", file=out)
    header = [f.name for f in fields(Counts)]
    with root.with_suffix(".documents.tsv").open("w", encoding="ascii") as out:
        print("rule", "group", *header, sep="\t", file=out)
        for (name, tag), record in sorted(groups.items()):
            print(name, tag, *(getattr(record, k) for k in header), sep="\t", file=out)


def population(totals: Counter[str], page: Page, era: str) -> None:
    """Enumerate opportunities independently of the one-offer-per-page search."""
    totals["eligible"] += 1
    totals[era] += 1
    totals["sites"] += len(page.items) - 1
    totals["reversed"] += len(page.turned)
    totals["pages_with_turn"] += bool(page.turned)
    totals["initial_order"] += page.same_order
    totals["initial_text"] += page.same_text
    totals["can_restore_order"] += any(
        page.swapped(i) == page.order for i in page.turned
    )
    for i, (x, y) in enumerate(pairwise(page.items)):
        d = page.distance(i)
        totals["still_adjacent"] += d == 1
        totals["any_reverse"] += d < 0
        totals["reverse_both_exact"] += d == -1 and x.old == x.new and y.old == y.new
        totals["raw_adjacent"] += x.start + 1 == y.start
        totals["raw_swap"] += x.start + 1 == y.start and x.dest == y.dest + 1


def check(trial: Experiment) -> None:
    """Check each ledger decision directly against its source and selected columns."""
    root = trial.directory / trial.split
    chronology = dates(trial.split)
    writer = Writer(trial.directory / "train.anchors")
    totals: Counter[str] = Counter()
    groups: defaultdict[tuple[str, str], Counts] = defaultdict(Counts)
    first: defaultdict[str, set[Cells]] = defaultdict(set)
    for name in METHODS:
        groups[(name, "offered")] = Counts()
    with (
        trial.paired(trial.split).open("rb") as pairs,
        root.with_suffix(".marks").open(encoding="utf-8") as old,
        root.with_suffix(".order").open(encoding="ascii") as decisions,
    ):
        articles = groupby(map(Record.parse, pairs), key=lambda r: r.page)
        for (pid, rows), line, (key, source) in zip(
            articles, decisions, group(old), strict=True
        ):
            items = list(rows)
            rev, era = chronology[pid]
            if (
                key != pid
                or source != [item.project() for item in items]
                or any(r.rev != rev for r in items)
            ):
                raise ValueError("Wrong source paragraph")
            choices = read(line, pid, len(items))
            totals["pages"] += 1
            totals["paragraphs"] += len(items)
            if len(items) < 2:
                if choices:
                    raise ValueError("Single paragraph exchange")
                continue
            page = Page(items)
            population(totals, page, era)
            available = list(sites(source))
            for name, c in choices.items():
                if c.rule != -1 and not writer.rules[c.rule].anchor.fits(
                    available[c.at]
                ):
                    raise ValueError("Invalid old anchor")
                if name in {"all", "majority", "site", "site_majority"}:
                    edge = available[c.at].columns
                    if edge not in first[name]:
                        first[name].add(edge)
                        groups[(name, "first_boundary")].add(
                            page, c, choices.get("location")
                        )
                for tag in labels(page, era):
                    groups[(name, tag)].add(page, c, choices.get("location"))
    save(root, totals, groups)
    print(dict(totals), flush=True)
