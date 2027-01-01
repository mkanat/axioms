"""Compare two blind readings of precisely the same proposed words."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import starmap
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.single.common import table
from ai.training.mobility.transfer.single.outcomes import paired

from .generate import HERE
from .score import COLUMNS, Item, checked, rates, samples, save, singles_by_result

if TYPE_CHECKING:
    from .score import Results, Samples


def marked_samples(first: Samples) -> Samples:
    """Join the independent second reading to the original coordinates."""
    votes = checked(marked=True)
    output = defaultdict[(str, list[Item])](list)
    for r in table(HERE / "marked.tsv"):
        tag = r["panel"]
        index = int(r["draw"])
        previous = first[tag][index]
        if previous["source"] != r["source"] or index != len(output[tag]):
            raise ValueError(r)
        v = votes[r["id"]]
        output[tag].append(
            previous | {"id": r["id"], "final": v["final"], "agreed": v["a"] + v["b"]}
        )
    return output


def status(items: Samples, index: int) -> str:
    """Describe whether the triple passed and whether it followed passing singles."""
    labels = {items[f"single{i}"][index]["final"] for i in range(3)}
    if labels != {"P"}:
        return "single_fail" if "F" in labels else "single_unclear"
    return "triple_" + items["paragraph"][index]["final"]


def counts_by_words(first: Samples, second: Samples) -> None:
    """Compare candidates using distinct source words and repeated occurrences."""
    groups = defaultdict[(str, list[Item])](list)
    for r in table(HERE / "sample-novelty.tsv"):
        label = r["panel"]
        if label == "book":
            continue
        for name, data in (("first", first), ("marked", second)):
            group = "distinct" if r["words"] == "3" else "repeated"
            groups[f"{name}_{label}_{group}"].append(data[label][int(r["draw"])])
    save("word-counts", COLUMNS, list(starmap(rates, groups.items())))


def main() -> None:
    """Show paired gains and losses, keeping each panel's conditional base."""
    first = samples()
    second = marked_samples(first)
    counts_by_words(first, second)
    patterns = Counter((status(first, i), status(second, i)) for i in range(1000))
    save(
        "transitions",
        "first marked draws",
        [[a, b, n] for (a, b), n in sorted(patterns.items())],
    )
    first.update(singles_by_result(first))
    second.update(singles_by_result(second))
    changes: Results = []
    for panel, rows in second.items():
        if panel.startswith("singles_"):
            continue
        before = first[panel][: len(rows)]
        if any(
            x["source"] != y["source"] or x["edits"] != y["edits"]
            for x, y in zip(before, rows, strict=True)
        ):
            raise ValueError(panel)
        changes.append(
            [
                panel,
                *paired(before, rows),
                sum(x["final"] == "P" for x in before),
                sum(y["final"] == "P" for y in rows),
            ]
        )
    save(
        "marked-changes",
        "panel n both_pass lost gained neither net_pp before after",
        changes,
    )
    for panel in ("paragraph", "raw"):
        matched = [
            second[panel][j]
            for j, r in enumerate(second[panel + "_control"])
            if r["final"] == "P"
        ]
        second[panel + "_original_P"] = matched
    save("marked-results", COLUMNS, list(starmap(rates, second.items())))


if __name__ == "__main__":
    main()
