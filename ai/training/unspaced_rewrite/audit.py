"""Inspect frequent new cuts and compare repaired answers by source ID."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict

from ai.training.unspaced_rewrite.cuts import edges, load, revised
from ai.training.unspaced_rewrite.learn import Source
from ai.training.unspaced_rewrite.review import outputs
from ai.training.unspaced_rewrite.score import reference, references
from ai.training.unspaced_rewrite.write import parse


def boundaries(panel: str) -> None:
    """Count every insertion of a boundary, including within partial words."""
    observations: Counter[str] = Counter()
    for row in Source("inferred", "full").rows("train"):
        observations.update(row)
    inferred = Source("inferred", "full").rows(panel)
    supplied = Source("given", "full").rows(panel)
    divisions = load("full", "again")
    total: Counter[str] = Counter()
    right: Counter[str] = Counter()
    for row, target in zip(inferred, supplied, strict=True):
        marks = set(edges(target))
        at = 0
        for word in row:
            if word in divisions:
                total[word] += 1
                right[word] += at + divisions[word] in marks
            at += len(word)
    print("Inserted gaps", right.total(), "/", total.total())
    for word, n in total.most_common(10):
        i = divisions[word]
        a, b = word[:i], word[i:]
        print(
            word,
            observations[word],
            a,
            observations[a],
            b,
            observations[b],
            right[word],
            "/",
            n,
        )


def compare(panel: str) -> None:
    """Check how often equal totals hide different individual successes."""
    truth = reference(panel)
    tags = references(panel, truth)
    divisions = load("full", "again")
    changes: dict[str, Counter[str]] = defaultdict(Counter)
    first = outputs(panel, "inferred")
    second = outputs(panel, "again")
    for k, (units, old), (refined, new) in zip(truth, first, second, strict=True):
        if tuple(revised(units, divisions)) != refined:
            raise ValueError("Unexpected second division")
        if k not in tags:
            continue
        raw = old["before"]
        final = new["before"]
        a = () if raw == "-" else tuple(revised(parse(raw).apply(units), divisions))
        b = () if final == "-" else parse(final).apply(refined)
        for label, ids in tags[k].items():
            if label[2:] in {"exchange", "far"}:
                accepted = {truth[uid].projected for uid in ids}
                key = "both" if a in accepted else "new only"
                if b not in accepted:
                    key = "repair only" if a in accepted else "neither"
                changes[label][key] += 1
    for label in sorted(changes):
        print(label, dict(changes[label]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    boundaries(args.panel)
    compare(args.panel)
