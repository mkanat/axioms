"""Compare two new readings of the original edits after reordering them."""

from __future__ import annotations

from collections import Counter
from statistics import median

from ai.training.movement.moves import common_ending, discover
from ai.training.movement.recheck.read import (
    HERE,
    NAMES,
    Edit,
    chunks,
    ratings,
    read,
    summarize,
)
from ai.training.movement.run import OUT, candidates, sample


def main() -> None:
    """Recover the original membership, match every display, then compare scores."""
    training = discover(0)
    groups = candidates("test", training, common_ending(training.leading()))
    original = sample(groups, training)
    packet = read(OUT / "test.tsv")
    rows = {
        c.key(): Edit(c.key(), " ".join(c.words), c.swap())
        for group in original.values()
        for c in group
    }
    if sorted(rows.values()) != packet:
        raise ValueError(
            "The first packet is not the expected set of edits in key order"
        )
    first = ratings(HERE.parent / "judgments.tsv", set(rows))
    second = ratings(HERE / "repeat.tsv", {e.code() for e in packet})
    now = {e.key: second[e.code()] for e in packet}
    sequences = {"original": packet}
    for name in NAMES:
        sequences[name] = [e for group in chunks(packet, name).values() for e in group]
    for method, group in original.items():
        ids = {c.key() for c in group}
        print(method)
        for label, seq in sequences.items():
            indices = [i for i, item in enumerate(seq, 1) if item.key in ids]
            print(
                label,
                min(indices),
                median(indices),
                max(indices),
                "last 40",
                sum(i > 100 for i in indices),
            )
        for ratings_table in [first, now]:
            summarize([ratings_table[tag] for tag in ids])
        print("Retained on both readings", sum(first[k] == now[k] == "rr" for k in ids))
        print("No prior movement")
        summarize([now[c.key()] for c in group if not training.shifts[c.frame[1]]])
    for close in (False, True):
        pairs = Counter()
        for a, b in zip(original["transfer"], original["control"], strict=True):
            fa, fb = training.counts[a.frame[1]], training.counts[b.frame[1]]
            if close and max(fa, fb) > 2 * min(fa, fb):
                continue
            pairs[(now[a.key()] == "rr", now[b.key()] == "rr")] += 1
        print("Within factor two" if close else "All", pairs)


if __name__ == "__main__":
    main()
