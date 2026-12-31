"""Count competing orders as disjoint groups of training pages are combined."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.facts.encyclopedia import PANELS, SOURCE
from ai.training.facts.overlap import LATER, sample_key
from ai.training.facts.run import TEMPLATE, alignments, masses

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.facts.run import Bridge, Pair


def observe(source: Path, template: str = TEMPLATE) -> list[tuple[int, Bridge, Pair]]:
    """Preserve encounter order. Use the first three hash bits for eight groups."""
    left = template.casefold().partition("[]")[0].strip()
    anchors = left.split()
    events: list[tuple[int, Bridge, Pair]] = []
    with (
        source.with_suffix(".ids").open("rb") as ids,
        source.open(encoding="utf-8") as rows,
    ):
        for page, line in zip(map(int, ids), rows, strict=True):
            group = sample_key(page)[0] >> 5
            if left in line.casefold():
                for b, pair in alignments(masses(line), anchors):
                    events.append((group, b, pair))
    return events


def strongest(
    events: list[tuple[Bridge, Pair]], subjects: set[str]
) -> list[tuple[Bridge, int, int]]:
    """Rank by distinct other pairs and also count all their occurrences."""
    frames: dict[Bridge, Counter[Pair]] = defaultdict(Counter)
    for b, pair in events:
        pairs = frames[b]
        if pair[0] not in subjects:
            pairs[pair] += 1
    return [
        (b, len(pairs), pairs.total())
        for b, pairs in sorted(frames.items(), key=lambda row: -len(row[1]))
        if pairs
    ]


def split_counts(
    events: list[tuple[int, Bridge, Pair]], subjects: set[str], parts: int
) -> list[tuple[Bridge, int, int, int]]:
    """Sum distinct pairs within each part before merging neighboring groups."""
    wins: Counter[Bridge] = Counter()
    pairs: Counter[Bridge] = Counter()
    mentions: Counter[Bridge] = Counter()
    for part in range(parts):
        rows = [(b, p) for g, b, p in events if g * parts // 8 == part]
        ranked = strongest(rows, subjects)
        if ranked:
            wins[ranked[0][0]] += 1
        for b, distinct, total in ranked:
            pairs[b] += distinct
            mentions[b] += total
    return [(b, wins[b], n, mentions[b]) for b, n in pairs.most_common(3)]


def main() -> None:
    """Repeat discovery at four sizes on both sources."""
    print("source panel parts (interval, wins, summed distinct pairs, occurrences)")
    for source in (SOURCE, LATER):
        events = observe(source)
        for path in PANELS:
            subjects = {
                row.partition("\t")[0]
                for row in path.read_text(encoding="utf-8").splitlines()
            }
            for parts in (8, 4, 2, 1):
                result = split_counts(events, subjects, parts)
                print(source.parent.name, path.stem, parts, result)


if __name__ == "__main__":
    main()
