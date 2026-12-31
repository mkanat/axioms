"""Check meaning and acceptability after exchanging the ends in running text."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, pairwise
from typing import TYPE_CHECKING

from ai.training.opposition.run import DATA, HERE, rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.opposition.run import Pair, Triple


def sentences(
    targets: dict[Triple, str], frequency: Counter[str] | None = None
) -> Iterator[tuple[str, Triple, list[str], int]]:
    """Find complete spans for eligible exchanges in even articles."""
    midpoints = {m for _, m, _ in targets}
    for doc, row in rows(["wiki"]):
        if int(doc.removeprefix("train")) % 2:
            continue
        if frequency is not None:
            frequency.update(row)
        if midpoints.isdisjoint(row):
            continue
        bounds = [-1, *(i for i, w in enumerate(row) if w in {".", "!", "?"})]
        for start, stop in pairwise(bounds):
            if not 6 <= stop - start <= 45:
                continue
            for i in range(start + 2, stop - 2):
                key = row[i], row[i + 1], row[i + 2]
                if key in targets:
                    yield doc, key, row[start + 1 : stop + 1], i - start - 1


def exchange(key: Triple, sentence: list[str], j: int) -> Triple:
    """Return an identifier and both versions, changing exactly two positions."""
    digest = sha256("/".join(key).encode()).hexdigest()[:12]
    edited = sentence.copy()
    edited[j], edited[j + 2] = edited[j + 2], edited[j]
    return digest, " ".join(sentence), " ".join(edited)


def panel(targets: dict[Triple, str]) -> dict[str, tuple[str, str, str]]:
    """Select 16 rewrites per midpoint and evidence group in a stable order."""
    groups: dict[Pair, list[Triple]] = defaultdict(list)
    for _, key, sentence, j in sentences(targets):
        groups[(key[1], targets[key])].append(exchange(key, sentence, j))
    return {
        tag: (status, before, after)
        for (_, status), g in groups.items()
        for tag, before, after in sorted(g)[:16]
    }


def check_order(examples: dict[str, tuple[str, str, str]]) -> None:
    """Report group clustering and visible imbalances in the first reading."""
    groups = [examples[k][0] for k in sorted(examples)]
    runs = [(group, len(list(chunk))) for group, chunk in groupby(groups)]
    print("First and last runs in the reading order", runs[0], runs[-1])
    short: Counter[str] = Counter()
    repeated: Counter[str] = Counter()
    for group, source, edit in examples.values():
        after = edit.split()
        i, j = [
            i
            for i, (x, y) in enumerate(zip(source.split(), after, strict=True))
            if x != y
        ]
        short[group] += min(len(after[i]), len(after[j])) < 3
        repeated[group] += after[i - 1] == after[i] or after[j] == after[j + 1]
    print("Short endpoint", short, "adjacent repetition", repeated)


def check_swaps(targets: dict[Triple, str]) -> None:
    """Recreate the rating sheet under tmp and verify the checked-in decisions."""
    examples = panel(targets)
    path = DATA / "opposition" / "rewrites.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(f"{tag}\t{a}\t{b}\n" for tag, (_, a, b) in sorted(examples.items())),
        encoding="utf-8",
    )
    ratings = {}
    for line in (HERE / "swaps.tsv").read_text().splitlines():
        tag, a, b = line.split()
        ratings[tag] = a + b
    if ratings.keys() != examples.keys():
        raise ValueError("Rewrite sample has changed")
    check_order(examples)
    for status in ["same", "both"]:
        print(
            "Swaps",
            status,
            Counter(ratings[k] for k, (s, _, _) in examples.items() if s == status),
        )
