"""Check paired changes and remove overlaps without rebuilding the index."""

from __future__ import annotations

import csv
from collections import Counter
from hashlib import sha256

from ai.training.completion.evaluate import PANEL
from ai.training.definitions.study import METHODS, OUT, hits, questions

type Row = dict[str, str]
type Pair = tuple[Row, Row]


def first(row: Row, method: str, label: str = "") -> bool:
    """Compare only the actual winner against either reference in the pair."""
    return hits(row[method].split(" | "), label or row["answer"], method) == 1


def check(pairs: list[Pair], method: str) -> Counter[str]:
    """Count crossed hits, identical outputs, gains and losses relative to combined."""
    stats: Counter[str] = Counter()
    for a, b in pairs:
        stats["pairs"] += 1
        stats["both"] += first(a, method) and first(b, method)
        stats["same"] += a[method].partition(" | ")[0] == b[method].partition(" | ")[0]
        for row, other in ((a, b), (b, a)):
            correct = first(row, method)
            stats["right"] += correct
            stats["new3"] += correct and row["after3"] == "0"
            stats["new1"] += correct and row["after"] == "0"
            stats["crossed"] += first(row, method, other["answer"])
            stats["combined_only"] += not correct and first(row, "combined")
            stats["alternative_only"] += correct and not first(row, "combined")
    return stats


def fresh(source: str) -> list[Pair]:
    """Keep pairs intact and reject any accidental misalignment of predictions."""
    data = OUT / f"{source}-fresh.tsv"
    with data.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    content = "".join(
        "\t".join([row["i"], *(row[m] for m in METHODS)]) + "\n" for row in rows
    )
    if content.encode() != data.with_suffix(".predictions").read_bytes():
        raise ValueError("Changed predictions")
    print(source, sha256(content.encode()).hexdigest())
    pairs = list(zip(rows[::2], rows[1::2], strict=True))
    for a, b in pairs:
        if (
            a["group"] != b["group"]
            or a["answer"] == b["answer"]
            or a["prompt"].split()[-2:] != b["prompt"].split()[-2:]
        ):
            raise ValueError("Mismatched prompts")
    return pairs


def subsets(pairs: list[Pair]) -> dict[str, list[Pair]]:
    """Remove the entire pair for any previously seen prompt or reference."""
    dev = [*questions(PANEL), *questions(PANEL.with_name("replication.tsv"))]
    previous = {t.prompt.casefold() for t in dev}
    targets = {t.expected for t in dev}
    groups = {
        label: [p for p in pairs if p[0]["group"] == label]
        for label in sorted({a["group"] for a, _ in pairs})
    }
    groups["new prompts"] = [
        p for p in pairs if all(r["prompt"].casefold() not in previous for r in p)
    ]
    groups["new answers"] = [
        p for p in groups["new prompts"] if all(r["answer"] not in targets for r in p)
    ]
    groups["unseen"] = [
        p for p in groups["new answers"] if all(r["exact"] == "0" for r in p)
    ]
    return groups


def main() -> None:
    """Read only saved predictions and retain failures in every denominator."""
    for source in ("encyclopedia", "structured"):
        pairs = fresh(source)
        for method in METHODS:
            print(method, dict(check(pairs, method)))
        for label, group in subsets(pairs).items():
            print(label, dict(check(group, "combined")), check(group, "close")["right"])


if __name__ == "__main__":
    main()
