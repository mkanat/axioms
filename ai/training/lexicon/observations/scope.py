"""Measure availability across the original open vocabulary after seeing the results."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.entries.lookup import connect, relations, url
from ai.training.lexicon.observations.derive import METHODS
from ai.training.lexicon.observations.labels import extract, rows
from ai.training.meaning.open_transfer import read
from ai.training.meaning.run import probes

if TYPE_CHECKING:
    from ai.training.lexicon.observations.labels import Labels


def check(labels: Labels, sources: set[str], targets: set[str]) -> None:
    """Count only possible direct witnesses, keeping scores for all targets."""
    witness: defaultdict[str, set[str]] = defaultdict(set)
    for x, y in labels.direct:
        if x in sources and y in sources:
            witness[x].add(y)
            witness[y].add(x)
    available = {x for x in targets if witness[x]}
    print(
        len(sources),
        "sources",
        len(targets),
        "targets",
        sum(bool(labels.parts[x]) for x in targets),
        "targets with entries",
    )
    print(len(available), "with any synonym among other eligible sources")
    print(sum(len(witness[x]) for x in available), "directed opportunities")
    hit: defaultdict[str, set[tuple[str, str]]] = defaultdict(set)
    for mode, x, y, *_ in rows("ranked"):
        if y in witness[x]:
            hit[mode].add((x, y))
    for mode in METHODS:
        print(
            mode,
            len({x for x, _ in hit[mode]}),
            "targets",
            len(hit[mode]),
            "directed proposals supported",
        )


def examples() -> None:
    """Find the exact English entry and sense, preserving conflicting claims."""
    with connect() as db:
        for x, y in (
            ("angry", "mad"),
            ("ill", "sick"),
            ("sick", "ill"),
            ("allow", "permit"),
            ("tell", "ask"),
            ("mother", "father"),
        ):
            for r in relations(db, head=x):
                if (
                    r.source
                    or r.entry_source
                    or r.target != y
                    or r.kind not in {"synonyms", "antonyms"}
                ):
                    continue
                print(r.entry, r.sense, r.ordinal, x, r.kind, y, url(db, r.entry))


def run() -> None:
    """Describe the vocabulary coverage without using it for selection."""
    words = set(read().words)
    forbidden = {
        w
        for file in ("probes.txt", "replication.txt")
        for _, group in probes(file)
        for w in group
    }
    targets = words - forbidden
    if {c[1] for c in rows("ranked")} != targets:
        raise ValueError("Different target list")
    with connect() as db:
        labels = extract(db, words)
    check(labels, words, targets)


if __name__ == "__main__":
    run()
    examples()
