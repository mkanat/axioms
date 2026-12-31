"""Measure overlap and disagreements between marks, titles and paragraph starts."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from io import StringIO
from typing import TYPE_CHECKING

from ai.training.initials.realign.assess import Summary, titles, trials
from ai.training.initials.realign.witnesses.labels import ROOT, save

if TYPE_CHECKING:
    from ai.training.initials.realign.assess import Labels

COMPARISONS = (
    ("reverse", "start"),
    ("reverse", "article"),
    ("reverse", "body"),
    ("article", "body"),
    ("reverse", "title"),
    ("start", "title"),
    ("agree", "title"),
)
HEADER = (
    "left",
    "right",
    "eligible",
    "left_only",
    "right_only",
    "same",
    "conflict",
    "neither",
)


def compare(left: Labels, right: Labels, n: int) -> tuple[int, ...]:
    """Keep the union separate from the set that both searches can settle."""
    shared = left.keys() & right.keys()
    same = sum(left[k] == right[k] for k in shared)
    return (
        n,
        len(left) - len(shared),
        len(right) - len(shared),
        same,
        len(shared) - same,
        n - len(left.keys() | right.keys()),
    )


def evidence(split: str) -> None:
    """Compare the independently produced label dictionaries without pooling."""
    rows = trials(split)
    eligible = {k for k, t in rows.items() if len(t.names) > 1}
    refs: dict[str, Labels] = defaultdict(dict)
    refs["title"] = titles(split, rows, Summary())
    with (ROOT / f"{split}.labels.tsv").open(encoding="utf-8") as source:
        for r in csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE):
            prefix = "dev_" if r["source"] == "dev" else ""
            channel = prefix + r["channel"]
            key = int(r["row"]), int(r["column"])
            code = str(10 - int(r["width"]))
            if key not in eligible or rows[key].names[code] != r["name"]:
                raise ValueError("Inconsistent source mapping")
            refs[channel][key] = code
    output = StringIO()
    output.write("\t".join(HEADER) + "\n")
    pairs = list(COMPARISONS)
    if split == "test":
        pairs.extend((c, "dev_" + c) for c in ("reverse", "start", "agree"))
    for a, b in pairs:
        counts = compare(refs[a], refs[b], len(eligible))
        output.write("\t".join((a, b, *map(str, counts))) + "\n")
    save(ROOT / f"{split}.sources.tsv", output.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    evidence(parser.parse_args().split)
