"""Write all predictions before scoring the opposite forms."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from typing import TYPE_CHECKING, Protocol

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.discover import VARIANTS
from ai.training.questions.panel import FORMS, HERE, WORK, Item, draw
from ai.training.questions.run import METHODS, Observations, Transfer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.questions.panel import Words


def authored(split: str = "changes") -> Iterator[Item]:
    """Show each side of every intervention separately, keeping a pair ID."""
    lines = (HERE / f"{split}.tsv").read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        label, statement, question = line.split("\t")
        for j, text in enumerate((statement, question)):
            words = tuple(tokenize(text).split())
            if words[-1] != ".?"[j]:
                raise ValueError("Wrong terminal in controlled set")
            yield Item(f"{i}.{j}", words, label, str(i // 2))


def requests(split: str) -> list[Item]:
    """Reset between requests. Repetition or pairing cannot provide evidence."""
    if split == "changes":
        return list(authored())
    samples = draw(split)
    return samples["ask"] + samples["tell"]


class Compare:
    """Keep paired controls and an independent pass using moved spellings."""

    def __init__(self, variant: str) -> None:
        """Apply the unchanged procedure to the text chosen by each control."""
        self.book = Observations(variant)
        self.first = Transfer(self.book)
        self.again = Transfer(self.book, extra="again")
        self.extra: dict[str, Transfer] = {}
        if variant == "full":
            self.extra = {
                k: Transfer(self.book, extra=k) for k in ("attached", "same", "broad")
            }
            self.extra["oneway"] = Transfer(self.book, extra="again", mutual=False)

    def outputs(self, words: Words) -> dict[str, Words]:
        """Give the writer just a row of English, including the terminal mark."""
        primary = self.again.rewrite(words)
        comparisons = {m: self.first.rewrite(words, m) for m in METHODS}
        if self.extra:
            comparisons.update({k: v.rewrite(words) for k, v in self.extra.items()})
            comparisons["first2"] = self.again.rewrite(words, "first")
            comparisons["raw2"] = self.again.rewrite(words, "raw")
        back = self.again.rewrite(primary)
        if back != tuple(w.casefold() for w in words):
            comparisons["roundtrip"] = ()
        else:
            comparisons["roundtrip"] = primary
        comparisons["again"] = primary
        return comparisons


class Writer(Protocol):
    """A family of transformations taking one isolated row at a time."""

    def outputs(self, words: Words) -> dict[str, Words]:
        """Return the attempted forms, or empty tuples to abstain."""
        ...


def predict(sample: list[Item], methods: Writer, dest: Path) -> None:
    """Preserve every example and abstention, in input order."""
    keys = ["uid", "direction", "owner", "component", "source"]
    methods_order: list[str] = []
    with dest.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        for i, row in enumerate(sample):
            outputs = methods.outputs(row.text)
            if i == 0:
                methods_order = list(outputs)
                if set(keys).intersection(outputs):
                    raise ValueError("Repeated prediction header")
                writer.writerow([*keys, *outputs])
            elif list(outputs) != methods_order:
                raise ValueError("Inconsistent prediction header")
            writer.writerow(
                [
                    row.uid,
                    FORMS[row.text[-1]],
                    row.owner,
                    row.group,
                    " ".join(row.text),
                    *(" ".join(answer) for answer in outputs.values()),
                ]
            )
    print(dest, sha256(dest.read_bytes()).hexdigest(), flush=True)


def main() -> None:
    """Build a complete table of output for the chosen samples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=["dev", "test", "changes"])
    parser.add_argument("--variants", nargs="+", choices=VARIANTS, default=VARIANTS)
    args = parser.parse_args()
    queries = {split: requests(split) for split in args.splits}
    for variant in args.variants:
        methods = Compare(variant)
        for split, items in queries.items():
            dest = WORK / f"{variant}-{split}.tsv"
            predict(items, methods, dest)


if __name__ == "__main__":
    main()
