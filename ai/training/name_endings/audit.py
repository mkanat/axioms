"""Check novel puzzle completions directly against every training introduction."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterable


def raw(
    rows: Iterable[str], required: dict[str, set[str]], patterns: dict[str, list[str]]
) -> tuple[set[str], set[str], set[str]]:
    """Find exact sequences, punctuation-free matches and unordered coexistence."""
    found: set[str] = set()
    loose: set[str] = set()
    co: set[str] = set()
    anchors = set(patterns)
    for line in rows:
        words = line.casefold().split()
        present = set(words)
        for pivot in anchors.intersection(present):
            for target in patterns[pivot]:
                if target in found or not required[target].issubset(present):
                    continue
                co.add(target)
                phrase = " " + target + " "
                if phrase in " " + " ".join(words) + " ":
                    found.add(target)
                    loose.add(target)
                elif target not in loose:
                    body = " ".join(w for w in words if any(c.isalnum() for c in w))
                    if phrase in " " + body + " ":
                        loose.add(target)
    return found, loose, co


def scan(index: Index, split: str) -> None:
    """Use word frequencies only to skip impossible rows, then compare the index."""
    required = {}
    anchors: dict[str, list[str]] = defaultdict(list)
    with (OUT / f"{split}.reference").open(encoding="utf-8") as records:
        for row in records:
            _, target = row.rstrip().casefold().split("\t")
            if target in required:
                continue
            words = target.split()
            rare = min(words, key=lambda w: index.frequency(index.ids.get(w, -1)))
            anchors[rare].append(target)
            required[target] = set(words)
    with (SOURCE / "train.txt").open(encoding="utf-8") as stream:
        found, loose, co = raw(stream, required, anchors)
    output = []
    for target in sorted(required):
        if (target in found) != index.contains(index.encode(target.split())):
            raise ValueError(f"Disagreement at {target}")
        kind = (
            "exact"
            if target in found
            else "punctuation"
            if target in loose
            else "same"
            if target in co
            else "separate"
        )
        output.append(f"{kind}\t{target}\n")
    (OUT / f"{split}.reuse").write_text("".join(output), encoding="utf-8")


def report(split: str) -> None:
    """Keep all reference rows in the denominator, including repeated spellings."""
    records = (OUT / f"{split}.reuse").read_text(encoding="utf-8").splitlines()
    labels = {target: group for group, target in (r.split("\t") for r in records)}
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        (OUT / f"{split}.reference").open(encoding="utf-8") as answers,
        (OUT / f"{split}.written").open(encoding="utf-8") as predictions,
    ):
        methods = next(predictions).split()
        for row, guesses in zip(answers, predictions, strict=True):
            page, name = row.rstrip().split("\t")
            label = labels[name.casefold()]
            target = " ".join(name.casefold().split()[1:])
            counts[label]["total"] += 1
            for method, tail in zip(
                methods, guesses.rstrip("\n").split("\t"), strict=True
            ):
                counts[label][method] += tail == target
                if label != "exact" and method == "joined" and tail == target:
                    print(label, page, name)
    for label, c in sorted(counts.items()):
        print(label, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--scan", action="store_true")
    args = parser.parse_args()
    if args.scan:
        scan(Index(SOURCE / "index"), args.split)
    else:
        report(args.split)
