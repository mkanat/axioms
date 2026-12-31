"""Check meaning and acceptability after exchanging the ends in running text."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.opposition.run import DATA, HERE, rows

if TYPE_CHECKING:
    from ai.training.opposition.run import Pair, Triple


def panel(targets: dict[Triple, str]) -> dict[str, tuple[str, str, str]]:
    """Select 16 rewrites per midpoint and evidence group in a stable order."""
    groups: dict[Pair, list[Triple]] = defaultdict(list)
    for doc, row in rows(["wiki"]):
        if int(doc.removeprefix("train")) % 2:
            continue
        bounds = [-1, *(i for i, w in enumerate(row) if w in {".", "!", "?"})]
        for start, stop in pairwise(bounds):
            if not 6 <= stop - start <= 45:
                continue
            for i in range(start + 2, stop - 2):
                key = row[i], row[i + 1], row[i + 2]
                if key not in targets:
                    continue
                sentence = row[start + 1 : stop + 1]
                before = " ".join(sentence)
                j = i - start - 1
                sentence[j], sentence[j + 2] = sentence[j + 2], sentence[j]
                digest = sha256("/".join(key).encode()).hexdigest()[:12]
                groups[(key[1], targets[key])].append(
                    (digest, before, " ".join(sentence))
                )
    return {
        tag: (status, before, after)
        for (_, status), g in groups.items()
        for tag, before, after in sorted(g)[:16]
    }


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
    for status in ["same", "both"]:
        print(
            "Swaps",
            status,
            Counter(ratings[k] for k, (s, _, _) in examples.items() if s == status),
        )
