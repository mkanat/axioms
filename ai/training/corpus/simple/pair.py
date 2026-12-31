"""Assign paired page identities and partitions before seeing either body."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.prepare import check
from ai.training.corpus.prepare import ROOT, number
from ai.training.corpus.simple.source import DEST, ROSTER, assignments, saved

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.corpus.simple.source import Properties

TRAINING = ("train", "calibrate", "dev")
EVALUATION = ("reserve", "test")
SPLITS = (*TRAINING, *EVALUATION)
COHORTS = ("same", "different")
TITLE_DIGESTS = {
    "simple": "42fddf9509c48b6a8220ff339ebbe019ba0524fa3d2fe3fb498c68df089d6469",
    "en": "df620e9712aa926bc9e33922f5ddc03b5fc3f967eff91adb4400644788c26190",
}


def split(page: int) -> str:
    """Respect the original page split and further divide only its training IDs."""
    old = encyclopedia.split(str(page))
    if old != "train":
        return old
    key = number(f"simple:{page}") % 100
    if key < 10:
        return "reserve"
    return "calibrate" if key < 15 else "train"


class Pair(NamedTuple):
    """A page correspondence for the source-selection and audit processes."""

    en: int
    simple: int
    original: str
    ordinal: int
    item: int
    en_title: str
    simple_title: str

    @property
    def cohort(self) -> str:
        """Separate the title-matched and differently named portions."""
        return "same" if self.en_title == self.simple_title else "different"

    @property
    def part(self) -> str:
        """Use the ordinary English page ID on both sides."""
        return split(self.en)

    def meta(self) -> str:
        """Include stable page links independently of title changes."""
        return (
            f"{self.en}\t{self.simple}\t{self.original}\t{self.ordinal}\tQ{self.item}\t"
            f"{self.en_title}\t{self.simple_title}\t"
            f"https://en.wikipedia.org/?curid={self.en}\t"
            f"https://simple.wikipedia.org/?curid={self.simple}"
        )

    @classmethod
    def read(cls, line: str) -> Pair:
        """Read an emitted metadata row and check the canonical representation."""
        a, b, orig, i, q, x, y, _, _ = line.removesuffix("\n").split("\t")
        row = cls(int(a), int(b), orig, int(i), int(q[1:]), x, y)
        if line != row.meta() + "\n":
            raise ValueError("Corrupt metadata")
        return row


def folder(base: Path, cohort: str) -> Path:
    """Use a separate directory for differently named topics."""
    if cohort not in COHORTS:
        raise ValueError(cohort)
    return base if cohort == "same" else base / cohort


def titles(path: Path) -> Iterator[tuple[int, str]]:
    """Read raw page ID and original title."""
    with path.open(encoding="utf-8") as rows:
        for line in rows:
            page, name = line.removesuffix("\n").split("\t")
            yield int(page), name


def entities(path: Path) -> Iterator[tuple[int, int]]:
    """Read only page and entity IDs, skipping rows with no entity."""
    if path == ROSTER:
        for _, page, q, _ in saved():
            if page:
                yield page, q
        return
    for part in encyclopedia.SPLITS:
        with (path / f"{part}.entities").open(encoding="ascii") as rows:
            for line in rows:
                page, _, entity = line.removesuffix("\n").split("\t")
                if entity == "-":
                    continue
                if not entity.startswith("Q") or int(entity[1:]) < 1:
                    raise ValueError("Malformed entity")
                yield int(page), int(entity[1:])


def retained(path: Path, pages: set[int]) -> dict[int, tuple[str, int]]:
    """Look up ordinals solely in the already assigned English page-ID streams."""
    index: dict[int, tuple[str, int]] = {}
    for part in encyclopedia.SPLITS:
        with (path / f"{part}.ids").open("rb") as ids:
            for i, line in enumerate(ids):
                page = int(line)
                if page in pages:
                    if page in index or encyclopedia.split(str(page)) != part:
                        raise ValueError("Duplicate or misassigned page")
                    index[page] = (part, i)
    return index


class Matches(NamedTuple):
    """Record the independent item assignments and title comparisons."""

    item_page: dict[int, int]
    by_title: dict[int, int]


def compare(
    rows: Iterable[tuple[int, int]], items: set[int], targets: set[int]
) -> Matches:
    """Disallow any item with multiple English pages in the reference metadata."""
    item_page: dict[int, int] = {}
    by_title: dict[int, int] = {}
    for page, q in rows:
        if page in targets:
            if page in by_title:
                raise ValueError("Duplicate title lookup")
            by_title[page] = q
        if q in items:
            item_page[q] = page if q not in item_page else 0
    return Matches(item_page, by_title)


def relation(q: int, page: int | None, same: Matches) -> str:
    """Count what would happen from exact original titles alone."""
    if page is None:
        return "title_absent"
    if not q or page not in same.by_title:
        return "title_missing_item"
    if q == same.by_title[page]:
        return "title_items_match"
    return "title_items_conflict"


class Catalogue(NamedTuple):
    """Compact page correspondences indexed by Simple page ID."""

    selected: dict[int, Pair]
    totals: Counter[str]


def exact_titles(base: Path) -> tuple[dict[int, str], dict[str, int]]:
    """Require a unique raw title on both sides of a literal match."""
    simple = dict(titles(base / "simple.titles"))
    if len(simple) != len(set(simple.values())):
        raise ValueError("Ambiguous Simple title")
    names = dict.fromkeys(simple.values(), 0)
    for page, title in titles(base / "en.titles"):
        if title in names:
            if names[title]:
                raise ValueError("Ambiguous matching English title")
            names[title] = page
    return simple, names


def tally(
    totals: Counter[str], pair: Pair, props: Properties, names: dict[str, int]
) -> None:
    """Flag cases where matching by raw title alone could suggest another page."""
    totals[pair.cohort + "/" + pair.part] += 1
    if pair.simple in props.ambiguous:
        totals[pair.cohort + "_disambiguation"] += 1
    if pair.cohort == "different" and names[pair.simple_title]:
        totals["different_exact_english_rival"] += 1
    if pair.cohort == "different" and pair.en_title in names:
        totals["different_exact_simple_rival"] += 1


def build(base: Path, props: Properties, items: Path, english: Path) -> Catalogue:
    """Determine eligible pairs independently of prose length, style or accuracy."""
    simple, names = exact_titles(base)
    counts = Counter(props.entities.values())
    relevant = {props.entities[s] for s in simple if s in props.entities}
    lookup = compare(entities(items), relevant, set(names.values()))
    pages = set(lookup.item_page.values()) - {0}
    labels = {p: t for p, t in titles(base / "en.titles") if p in pages}
    locations = retained(english, pages)
    selected: dict[int, Pair] = {}
    totals: Counter[str] = Counter()
    for s, title in simple.items():
        q = props.entities.get(s, 0)
        totals[relation(q, names[title] or None, lookup)] += 1
        page = lookup.item_page.get(q)
        if not q:
            totals["unlinked_simple"] += 1
        elif counts[q] != 1:
            totals["ambiguous_simple"] += 1
        elif page is None:
            totals["unlinked_english"] += 1
        elif not page:
            totals["ambiguous_english"] += 1
        elif page not in labels:
            totals["english_page_absent"] += 1
        elif page not in locations:
            totals["english_lead_excluded"] += 1
        else:
            old, i = locations[page]
            pair = Pair(page, s, old, i, q, labels[page], title)
            selected[s] = pair
            tally(totals, pair, props, names)
    if len(selected) != len({pair.en for pair in selected.values()}):
        raise ValueError("Repeated English article")
    return Catalogue(selected, totals)


def catalogue(*, roster: bool = False) -> Catalogue:
    """Read the pinned mappings and report only metadata-level totals."""
    for prefix, sha in TITLE_DIGESTS.items():
        check(DEST / f"{prefix}.titles", sha)
    labels = ROSTER if roster else ROOT / "descriptions"
    result = build(DEST, assignments(roster=roster), labels, encyclopedia.DEST)
    print(json.dumps(result.totals, sort_keys=True, indent=2), flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", action="store_true")
    catalogue(roster=parser.parse_args().roster)
