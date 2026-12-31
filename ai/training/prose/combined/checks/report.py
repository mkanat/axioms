"""Reconcile exact and issued novel answers and count receipts by page and wording."""

from __future__ import annotations

import csv
from bisect import bisect_left
from dataclasses import dataclass, field
from heapq import nlargest
from mmap import ACCESS_READ, mmap
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.prose.combined.checks.run import Trial

type Row = dict[str, str]
type Seq = tuple[int, ...]
type Key = tuple[str, str]
CHARACTERISTICS = ("any", "other", "trimmed", "recurs", "same", "different", "learned")


def numbers(path: Path) -> memoryview[int]:
    """Return four-byte words without duplicating a large table."""
    if not path.stat().st_size:
        return memoryview(b"").cast("I")
    with path.open("rb") as f:
        return memoryview(mmap(f.fileno(), 0, access=ACCESS_READ)).cast("I")


def rows(path: Path) -> Iterator[Row]:
    """Produce labelled rows in author order."""
    with path.open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


@dataclass(slots=True)
class Group:
    """Accumulate dependence on article, repeated wording and overlapping openings."""

    n: int = 0
    eligible: int = 0
    first: int = 0
    exact: int = 0
    disjoint: int = 0
    position: int = -1
    words: set[Seq] = field(default_factory=set)
    hits: set[Seq] = field(default_factory=set)
    pages: dict[int, int] = field(default_factory=dict)

    def add(self, row: Row, phrase: Seq) -> None:
        """Keep the first opportunity, independently of how much remained."""
        page = int(row["page"])
        n = int(row["cut"])
        yes = int(row["exact"])
        self.n += 1
        self.eligible += int(row["eligible"])
        self.exact += yes
        self.first += yes and page not in self.pages
        self.pages[page] = self.pages.get(page, 0) + yes
        self.words.add(phrase)
        if yes:
            self.hits.add(phrase)
            if n >= self.position:
                self.disjoint += 1
                self.position = n + (6 if row["trial"] == "six" else 1)

    def totals(self) -> Seq:
        """Give raw counts. Page sizes and actual reply lengths may differ."""
        positive = [i for i in self.pages.values() if i]
        ten = nlargest(10, positive)
        return (
            self.n,
            self.eligible,
            self.exact,
            len(self.pages),
            len(positive),
            self.first,
            self.disjoint,
            len(self.words),
            len(self.hits),
            max(ten, default=0),
            sum(ten),
        )


def pair_status(r: Row, phrase: Seq, limit: int) -> Iterator[str]:
    """Check which side is absent from training and whether the opening ends in a new spelling."""
    left = phrase[0] >= limit
    right = phrase[1] >= limit
    status = ("neither", "left", "right", "both")[int(left) + 2 * int(right)]
    if (left or right) != bool(int(r["unknown"])):
        raise ValueError("Unknown pair mismatch")
    yield "unknown_" + status
    if int(r["letters"]):
        yield "letters_unknown_" + status
    if left:
        label = "first" if int(r["left_initial"]) else "seen"
        yield "left_unknown_" + label
        if int(r["letters"]):
            yield "left_unknown_letters_" + label


def features(r: Row, phrase: Seq, limit: int) -> Iterator[str]:
    """Separate exposed parts of a new answer from genuinely new placements."""
    yield "all"
    yield r["source"]
    yield "clear" if int(r["clear"]) else "overlap"
    yield "unknown" if int(r["unknown"]) else "known"
    if int(r["letters"]):
        yield "letters"
        if not int(r["unknown"]):
            yield "letters_known"
    mask = int(r["absent_pairs"])
    reverse = int(r["reverse_t"]) | int(r["reverse_local"])
    if reverse & ~mask:
        raise ValueError("Unexpected direction check")
    if r["trial"] == "next":
        yield from pair_status(r, phrase, limit)
    if r["trial"] == "six":
        for name in ("longest", "pieces", "crossed"):
            yield name + "_" + r[name]
        yield "new_inside_" + str((mask >> 1).bit_count())
        if mask & 1:
            yield "new_first"
    if mask:
        yield "new_link"
        yield "also_reversed" if reverse else "no_reversal"
        if reverse == mask:
            yield "all_reversed"


def placements(r: Row) -> Iterator[str]:
    """Check the possible displacement and evidence from a different source."""
    h, w, v = (int(r[x]) for x in ("h", "w", "v"))
    yield "X_narrower" if w < v else "X_wider" if w > v else "same_width"
    yield "inside" if h + w < 6 else "reaches_end" if h + w == 6 else "partial_X"
    if h + w < 6:
        yield "recorded_with_flanks"
    if int(r["prior_x"]) and int(r["prior_y"]):
        yield "both_prior"
    for name in CHARACTERISTICS:
        m = int(r[name])
        yield name if m else "no_" + name
        for mask, label in ((1, "Y_narrower"), (2, "equal"), (4, "Y_wider")):
            if m & mask:
                yield name + "_" + label


@dataclass(slots=True)
class Extension:
    """Score one fixed donor for twelve positions."""

    n: int = 0
    seven: int = 0
    twelve: int = 0
    by_method: dict[str, list[int]] = field(default_factory=dict)

    def add(self, r: Row) -> None:
        """Distinguish a correct seventh Mass from an entire seven-position reply."""
        k = int(r["available"])
        self.n += 1
        self.seven += k >= 7
        self.twelve += k >= 12
        for m in ("literal", "moved", "unshifted"):
            length = int(r[m + "_equal"])
            extra = int(r[m + "_seventh"])
            values = self.by_method.setdefault(m, [0] * 5)
            values[0] += k >= 7 and extra
            values[1] += k >= 7 and length >= 7
            values[2] += length >= 7
            values[3] += k >= 12 and length == 12
            values[4] += length == 12


def follow(r: Row) -> Iterator[str]:
    """Select strength and position groups before checking the extension itself."""
    yield "all"
    if r["w"] != r["v"]:
        yield "unequal"
    if int(r["exact"]):
        yield "exact"
        tail = int(r["h"]) + int(r["w"])
        yield (
            "exact_inside"
            if tail < 6
            else "exact_boundary"
            if tail == 6
            else "exact_partial"
        )
        yield "exact_unequal" if r["w"] != r["v"] else "exact_equal"
        yield "exact_other" if int(r["other"]) else "exact_no_other"
        yield "exact_wider" if int(r["w"]) > int(r["v"]) else "exact_same_or_narrower"


def save(
    folder: Path, groups: dict[Key, Group], continued: dict[str, Extension]
) -> None:
    """Write compact, text-free evidence tables."""
    with (folder / "new.tsv").open("w", encoding="ascii") as f:
        print(
            "trial\tgroup\twritten\teligible\texact\tpages\thit_pages\tfirst_hit\tdisjoint\tforms\thit_forms\tbest_page\tten_pages",
            file=f,
        )
        for (trial, label), value in sorted(groups.items()):
            print(trial, label, *value.totals(), sep="\t", file=f)
    with (folder / "further.tsv").open("w", encoding="ascii") as f:
        print(
            "group\tmethod\tn\thas_seven\thas_twelve\tat_seven\tseven\tthrough_seven\ttwelve\tthrough_twelve",
            file=f,
        )
        for label, e in sorted(continued.items()):
            for name, counts in e.by_method.items():
                print(label, name, e.n, e.seven, e.twelve, *counts, sep="\t", file=f)


class Proposals:
    """Check counts using the disjoint output-side and author-side searches."""

    def __init__(self, t: Trial) -> None:
        """Use the original decisions to identify each proposed phrase."""
        self.data = numbers(t.inputs / "text")
        self.limit = (t.home / "links" / "index" / "counts").stat().st_size // 4 - 1
        self.replies = {x: numbers(t.work / f"replay.{x}") for x in ("next", "six")}
        self.events = rows(t.work / "events.tsv")
        self.exchanges = rows(t.work / "flanks.tsv")
        self.groups: dict[Key, Group] = {}
        self.further: dict[str, Extension] = {}

    def phrase(self, r: Row) -> Seq:
        """Look up the IDs of the originally reconstructed reply and verify hits."""
        n = int(r["cut"])
        visible = n + int(r["row"]) + 2
        a = self.replies[r["trial"]]
        k = bisect_left(a[::7], n) * 7
        if k >= len(a) or a[k] != n:
            raise ValueError("Unrecorded reply")
        step = 6 if r["trial"] == "six" else 1
        phrase = tuple(a[k + 1 : k + step + 1])
        actual = tuple(self.data[visible + 1 : visible + step + 1])
        if (phrase == actual) != bool(int(r["exact"])):
            raise ValueError("Result mismatch")
        if phrase == actual:
            check = next(self.events)
            if any(r[key] != value for key, value in check.items()):
                raise ValueError((r, check))
        return phrase if step == 6 else (self.data[visible], *phrase)

    def add(self, trial: str, labels: Iterable[str], r: Row, phrase: Seq) -> None:
        """Track joint outcome totals for each binary or ordinal question."""
        for label in labels:
            key = (trial, label)
            if key not in self.groups:
                self.groups[key] = Group()
            self.groups[key].add(r, phrase)

    def read(self, r: Row) -> None:
        """Require that the source exchange accounts for the correct receipt."""
        words = self.phrase(r)
        self.add(r["trial"], features(r, words, self.limit), r, words)
        if r["trial"] == "six":
            moved = next(self.exchanges)
            if any(
                moved[k] != r[k]
                for k in ("cut", "row", "page", "source", "exact", "clear")
            ):
                raise ValueError("Unmatched position")
            self.add("flanks", placements(moved), r, words)
            for label in follow(moved):
                if label not in self.further:
                    self.further[label] = Extension()
                self.further[label].add(moved)

    def verify(self, folder: Path) -> None:
        """Compare answer, eligibility and new target counts from the two directions."""
        if next(self.events, None) or next(self.exchanges, None):
            raise ValueError("Unmatched receipt")
        for r in rows(folder / "coverage.tsv"):
            if r["method"] == "combined":
                g = self.groups.get((r["trial"], "all"), Group())
                if g.n != int(r["new"]) or g.exact != int(r["new_hit"]):
                    raise ValueError("Different proposal totals")
        for r in rows(folder / "exposure.tsv"):
            labels = {
                "unknown_in_new_pair": "unknown_",
                "unknown_in_new_letters": "letters_unknown_",
                "left_unknown": "left_unknown_",
                "left_unknown_letters": "left_unknown_letters_",
            }
            if r["scope"] in labels:
                expected = self.groups.get(
                    ("next", labels[r["scope"]] + r["group"]), Group()
                ).exact
                if expected != int(r["after"]) or int(r["before"]):
                    raise ValueError("Pair status mismatch")
            if r["scope"] == "new" and r["group"] == "all":
                expected = self.groups.get((r["trial"], "all"), Group()).exact
                if expected != int(r["after"]) or int(r["before"]):
                    raise ValueError("Different author-side totals")
        save(folder, self.groups, self.further)


def write(t: Trial) -> None:
    """Read the two sets of evidence in parallel and verify them before publication."""
    p = Proposals(t)
    for r in rows(t.work / "issued.tsv"):
        p.read(r)
    p.verify(t.work)
