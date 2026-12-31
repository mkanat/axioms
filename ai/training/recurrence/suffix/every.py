"""Score both fixed literal controls at every cut, even cuts without a witness."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import clean, records
from ai.training.recurrence.suffix.score import LENGTHS
from ai.training.recurrence.suffix.write import INDEX, OUT, SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record

METHODS = ("whole", "column")


def complete(split: str) -> Iterator[tuple[int, Record, tuple[str, ...]]]:
    """Read successive targets and verify every shared prediction with the subset run."""
    sub = records(OUT / f"{split}.tsv")
    primary = next(sub, None)
    rows = records(OUT / f"{split}.all.tsv")
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as f:
        for r, line in enumerate(f):
            tokens = (*line.casefold().split(), "")
            for q in range(1, len(tokens)):
                row = next(rows)
                if (r, q) != (int(row["row"]), int(row["cut"])):
                    raise ValueError("Wrong sequence of cuts")
                if primary and (r, q) == (int(primary["row"]), int(primary["cut"])):
                    if any(primary[k] != v for k, v in row.items()):
                        raise ValueError("Different predictions for the same opening")
                    primary = next(sub, None)
                yield r, row, tokens[q : q + 6]
    if primary or next(rows, None):
        raise ValueError("Excess predictions")


def measure(
    c: Counter[str], actual: tuple[str, ...], row: Record, words: list[str]
) -> None:
    """Count an abstention as a miss, including before an actual End."""
    c["cuts"] += 1
    c["actual_end"] += actual[0] == ""
    width = int(row["width"])
    c["supported"] += bool(width)
    c[f"width_{min(width, 3)}"] += 1
    if bool(width) != (int(row["pages"]) >= 3):
        raise ValueError("Insufficient support")
    real = len(actual) - int(actual[-1] == "")
    for k in LENGTHS:
        c[f"actual_{k}"] += k <= real
    for arm in METHODS:
        seq = tuple(words[int(x)] for x in row[arm].split())
        if bool(seq) != bool(width):
            raise ValueError("Expected a continuation at every supported position")
        c[f"end_{arm}"] += seq[:1] == ("",)
        c[f"correct_end_{arm}"] += actual[:1] == seq[:1] == ("",)
        c[f"one_{arm}"] += actual[:1] == seq[:1]
        c[f"full_{arm}"] += actual == seq
        for k in LENGTHS:
            if k <= real:
                c[f"real_{k}_{arm}"] += seq[:k] == actual[:k]


def run(split: str) -> None:
    """Split counts by overlap, then add them to report all leads."""
    words = (INDEX / "words").read_text(encoding="utf-8").splitlines()
    keep = clean(split)
    clear: Counter[str] = Counter()
    flagged: Counter[str] = Counter()
    for r, row, answer in complete(split):
        target = clear if r in keep else flagged
        if row["cut"] == "1":
            target["rows"] += 1
        measure(target, answer, row, words)
    print("measure all clear")
    for k in sorted(clear.keys() | flagged.keys()):
        print(k, clear[k] + flagged[k], clear[k])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
