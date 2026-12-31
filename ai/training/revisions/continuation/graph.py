"""Compare suggested old positions from direct and linked exchanges."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import astuple, dataclass, fields
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.tables import PROPOSAL, Written, pad

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

BASIS = (
    "direct",
    "pivots",
    "unrelated",
    "double",
    "forward",
    "backward",
    "other",
    "alternatives",
    "placed",
    "reversed",
    "unplaced",
    "paired",
    "shared",
    "independent",
)
EXTRA = ("all_direct", "all_indirect", "all_forward")
LINKS = Struct("<4I")


def best(scores: list[int], gap: int) -> int:
    """Prefer the supported width nearest the gap, then shorter."""
    return max(
        (d for d in (1, 2, 3) if scores[d - 1]),
        key=lambda d: (scores[d - 1], -abs(gap - d), -d),
        default=0,
    )


class Prompt(NamedTuple):
    """Input to every placement decision."""

    n: int
    gap: int
    available: int
    row: int
    old: Words
    interval: Words
    decisions: dict[str, int]

    def allowed(self, d: int) -> bool:
        """Check the flank, extent and different-Mass eligibility test."""
        return bool(self.available & (1 << (d - 1)))

    def original(self, d: int) -> Words:
        """Keep the proposed old occupant only."""
        return self.old[:d]

    def return_at(self, d: int) -> Words:
        """Read at most six old positions after this displacement."""
        return pad(self.old[d:])


def inputs(folder: Path, ledger: Written) -> Iterator[Prompt]:
    """Recover only the earlier paragraph after the anchor and the visible gap."""
    table = mapped(folder / "written" / "proposals")
    for entry in PROPOSAL.iter_unpack(table):
        n, gap, anchor, mask = entry[:4]
        row, cut = ledger.locate(n)
        y = ledger.current.row(row)[cut - gap : cut]
        decisions = dict(zip(BASIS, entry[76:], strict=True))
        yield Prompt(n, gap, mask, row, ledger.old.row(row)[anchor:], y, decisions)


@dataclass
class Contest:
    """Compare two actual replies at every request admitted to the group."""

    pages: int = 0
    n: int = 0
    targets: int = 0
    changes1: int = 0
    hits1: int = 0
    control1: int = 0
    wins1: int = 0
    losses1: int = 0
    changes6: int = 0
    hits6: int = 0
    control6: int = 0
    wins6: int = 0
    losses6: int = 0
    page: int = -1

    def compare(self, row: int, y: Words, a: Words, b: Words) -> None:
        """Count next including End and exact six excluding End."""
        self.pages += row != self.page
        self.page = row
        self.n += 1
        self.changes1 += a[0] != b[0]
        self.hits1 += a[0] == y[0]
        self.control1 += b[0] == y[0]
        self.wins1 += a[0] == y[0] != b[0]
        self.losses1 += b[0] == y[0] != a[0]
        if y[-1]:
            self.targets += 1
            self.changes6 += a != b
            self.hits6 += a == y
            self.control6 += b == y
            self.wins6 += a == y != b
            self.losses6 += b == y != a


def active(q: Prompt) -> Iterator[str]:
    """Partition direct and indirect support before comparing decisions."""
    votes = q.decisions
    if votes["direct"]:
        yield "direct"
    elif votes["pivots"]:
        yield "pivots"
        for name in BASIS[2:]:
            if name not in {"independent", "alternatives"} and votes[name]:
                yield name
    if votes.get("all_direct"):
        yield "all_direct"
    elif not votes["direct"] and votes.get("all_indirect"):
        yield "all_indirect"
        if votes["all_forward"]:
            yield "all_forward"


def splits(q: Prompt, method: str, alpha: bytes) -> Iterator[str]:
    """Indicate whether a proposal changes the simplest placement."""
    d = q.decisions[method]
    yield "all"
    if d != 1:
        yield "beyond_one"
    if d != q.gap:
        yield "different"
    if all(alpha[x] for x in q.original(d) + q.interval):
        yield "letters"
    if (
        method in {"pivots", "placed", "double"}
        and "all_direct" in q.decisions
        and not q.decisions["all_direct"]
    ):
        yield "no_direct_either"
    if method == "pivots" and q.decisions["placed"] and q.decisions["reversed"]:
        yield "both_placements"


def answers(ledger: Written, q: Prompt) -> dict[str, Words]:
    """Use the same set of candidate meanings and fixed displacement controls."""
    r = ledger.full(q.n)
    result = {
        key: r.responses[key]
        for key in ("base", "marked", "bridge", "held", "substituted")
    }
    result["one"] = q.return_at(1)
    result["valid"] = q.return_at(best([int(q.allowed(d)) for d in (1, 2, 3)], q.gap))
    for key, decision in q.decisions.items():
        if decision:
            if not q.allowed(decision):
                raise ValueError("Ineligible proposal")
            result[key] = q.return_at(decision)
    return result


def controls(method: str, group: str) -> tuple[str, ...]:
    """Apply any evidence-requiring control only where both writers can answer."""
    simple = ("one", "substituted", "valid", "marked")
    if group not in {"all", "no_direct_either", "both_placements"}:
        return simple
    extra = ("held", "base", "bridge", "alternatives")
    if method in {"direct", "all_direct", "all_indirect", "all_forward"}:
        return simple + extra
    return simple + extra + ("pivots", "independent", "placed", "reversed", "unplaced")


class Cases:
    """Keep distinct first encounters with each proposed pair."""

    def __init__(self, folder: Path) -> None:
        """Load evaluation records once."""
        self.ledger = Written(folder)
        self.alpha = (folder / "written" / "alphabetic").read_bytes()
        self.seen: set[tuple[str, Words, Words]] = set()
        self.results: dict[tuple[str, str, str], Contest] = defaultdict(Contest)

    def count(self, q: Prompt) -> None:
        """Compare multiple policies at exactly the same prefix."""
        replies = answers(self.ledger, q)
        take = tuple(active(q))
        row, cut = self.ledger.locate(q.n)
        truth = pad(self.ledger.current.row(row)[cut:])
        for method in ("one", "direct", "pivots"):
            # The two optional paths replace marked only when admissible.
            issued = (
                replies[method]
                if method == "one" or method in take
                else replies["marked"]
            )
            self.results[(method, "possible", "marked")].compare(
                row, truth, issued, replies["marked"]
            )
        for method in take:
            groups = list(splits(q, method, self.alpha))
            key = method, q.original(q.decisions[method]), q.interval
            if key not in self.seen:
                groups.append("first")
                self.seen.add(key)
            for group in groups:
                for control in controls(method, group):
                    if control == method or control not in replies:
                        continue
                    self.results[(method, group, control)].compare(
                        row, truth, replies[method], replies[control]
                    )

    def save(self, folder: Path) -> None:
        """Keep all denominators on each row."""
        with (folder / "results" / "paths.tsv").open(
            "w", encoding="ascii", newline=""
        ) as out:
            writer = csv.writer(out, delimiter="\t", lineterminator="\n")
            writer.writerow(
                ["method", "group", "control", *(v.name for v in fields(Contest)[:-1])]
            )
            for key, result in sorted(self.results.items()):
                writer.writerow([*key, *astuple(result)[:-1]])


def report(folder: Path) -> None:
    """Include cross-paragraph comparisons only when separately issued."""
    work = Cases(folder)
    extra = folder / "written" / "other_pairs"
    if extra.exists():
        pairs = LINKS.iter_unpack(mapped(extra))
        for q, values in zip(inputs(folder, work.ledger), pairs, strict=True):
            if values[0] != q.n:
                raise ValueError("Different questions in the second comparison")
            q.decisions.update(zip(EXTRA, values[1:], strict=True))
            work.count(q)
    else:
        for q in inputs(folder, work.ledger):
            work.count(q)
    work.save(folder)
