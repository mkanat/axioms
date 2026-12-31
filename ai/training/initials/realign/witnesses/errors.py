"""List every Reverse case where any of four checks missed the marked start."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from io import StringIO

from ai.training.initials.realign.predict import read
from ai.training.initials.realign.witnesses.labels import ROOT, save

METHODS = ("near", "of", "keep", "single")
FIELDS = ("row", "column", "short", "ref_row", "ref_col", "width")


def errors(split: str) -> None:
    """Retain coordinates and widths, leaving article passages with the corpus."""
    counts: Counter[tuple[str, ...]] = Counter()
    predictions = dict(read(split))
    output = StringIO()
    output.write("\t".join((*FIELDS, *METHODS)) + "\n")
    with (ROOT / f"{split}.labels.tsv").open(encoding="utf-8") as stream:
        for r in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["source"] != "train" or r["channel"] != "reverse":
                continue
            key = int(r["row"]), int(r["column"])
            widths = {m: len(predictions[key][m]) for m in METHODS}
            missed = tuple(m for m, n in widths.items() if n != int(r["width"]))
            counts[missed] += 1
            if missed:
                fields = (*(r[k] for k in FIELDS), *map(str, widths.values()))
                output.write("\t".join(fields) + "\n")
    save(ROOT / f"{split}.errors.tsv", output.getvalue())
    for group, n in sorted(counts.items()):
        print(split, "missed", "+".join(group) or "none", n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    errors(parser.parse_args().split)
