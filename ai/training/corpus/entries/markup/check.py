"""Compare labels on directed pairs, preserving the source definition of each claim."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.markup.scan import read

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Pair = tuple[str, str]
SYN, ANT, NEAR = 1, 2, 4
BIT = {"synonyms": SYN, "antonyms": ANT, "near": NEAR}


class Claim(NamedTuple):
    """The source may offer multiple links on a definition."""

    head: str
    target: str
    kind: str
    record: int
    definition: int


class Inventory(NamedTuple):
    """Observed labels per ordered pair and conflicts on a single definition."""

    labels: dict[Pair, int]
    same: set[Pair]


def reported() -> Iterator[Claim]:
    """Use only the sense-level agreement panel from the parent study."""
    with connect() as db:
        for head, target, kind, entry, sense in db.execute(
            """
            SELECT e.head, r.target, r.kind, r.entry, r.sense
            FROM entries AS e JOIN relations AS r ON r.entry=e.id
            WHERE r.kind IN ('synonyms', 'antonyms') AND e.source=''
                AND r.source='' AND r.sense >= 0
            """
        ):
            yield Claim(head, target, kind, entry, sense)


def direct() -> Iterator[Claim]:
    """Keep the line of the source definition. No inferred matches between senses."""
    counts: Counter[str] = Counter()
    for link in read():
        counts[link.template] += 1
        yield Claim(link.head, link.target, link.kind, link.page, link.definition)
    print("markers", *sorted(counts.items()))


def index(claims: Iterable[Claim]) -> Inventory:
    """Remove only self-links, blank targets and repetitions of the same label."""
    labels: dict[Pair, int] = {}
    places: dict[tuple[int, int, str], int] = {}
    same: set[Pair] = set()
    for r in claims:
        if not r.target or r.target == r.head:
            continue
        pair = r.head, r.target
        key = r.record, r.definition, r.target
        bit = BIT[r.kind]
        labels[pair] = labels.get(pair, 0) | bit
        flags = places[key] = places.get(key, 0) | bit
        if flags & (SYN | ANT) == SYN | ANT:
            same.add(pair)
    return Inventory(labels, same)


def show(name: str, reference: Inventory, comparison: Inventory) -> None:
    """Count exact matches and overlapping signs for each category."""
    print(name, "pairs syn ant near syn_and_ant at_one_definition absent")
    for label, flag in (
        ("syn", SYN),
        ("ant", ANT),
        ("near", NEAR),
        ("both", SYN | ANT),
        ("one", 0),
    ):
        keys = (
            reference.same
            if flag == 0
            else {k for k, value in reference.labels.items() if value & flag == flag}
        )
        counts = Counter(comparison.labels.get(k, 0) for k in keys)
        flags = [
            sum(n for v, n in counts.items() if v & j == j)
            for j in (SYN, ANT, NEAR, SYN | ANT)
        ]
        print(label, len(keys), *flags, len(keys & comparison.same), counts[0])


def distance(groups: dict[tuple[str, str], set[Pair]], reference: Inventory) -> None:
    """Count terms on either side of the extractor's fixed argument cutoff."""
    print("kind fields pairs also_in_other_band reported reported_excluding_overlap")
    for (kind, band), keys in sorted(groups.items()):
        other = groups.get((kind, "late" if band == "early" else "early"), set())
        flag = ANT if kind == "antonyms" else SYN
        matched = {k for k in keys if reference.labels.get(k, 0) & flag}
        print(
            kind, band, len(keys), len(keys & other), len(matched), len(matched - other)
        )


if __name__ == "__main__":
    raw = index(direct())
    extracted = index(reported())
    show("reported_to_source", extracted, raw)
    show("source_to_reported", raw, extracted)
