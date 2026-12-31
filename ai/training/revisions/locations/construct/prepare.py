"""Remove positions from the later extraction and publish two unlabeled arrays."""

from __future__ import annotations

import argparse
import hashlib
from itertools import groupby, starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.audit import priority, sample
from ai.training.corpus.revisions.controls import collections, withheld
from ai.training.corpus.revisions.pairs import pairs
from ai.training.revisions.locations.write import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.controls import Paragraph
    from ai.training.revisions.locations.construct.paths import Text

CASES = ("occurrences", "families", "blocks", "none", "article")


def draw(kind: str, *coords: int) -> int:
    """Use independent coordinate salts, with no dependence on the source spelling."""
    body = "/".join(map(str, coords))
    return hashlib.sha256(f"construct/{kind}/{body}".encode()).digest()[0]


def remove(case: str, page: int, number: int, later: Paragraph) -> set[int]:
    """Select exact earlier-to-later test coordinates on the intact later row."""
    sites = range(len(later))
    if case in {"occurrences", "article"}:
        return {j for j in sites if draw("place", page, number, j) % 8 == 0}
    if case == "families":
        return {j for j in sites if withheld(later[j])}
    if case == "blocks":
        offset = draw("shift", page, number) % 4
        return {
            p
            for k, group in groupby(sites, key=lambda j: (j + offset) // 4)
            if draw("block", page, number, k) % 8 == 0
            for p in group
        }
    if case == "none":
        return set()
    raise ValueError("Unknown presentation")


def contract(later: Paragraph, hidden: set[int]) -> Paragraph:
    """Leave no marks or vacancies."""
    return tuple(word for i, word in enumerate(later) if i not in hidden)


def local(ids: dict[str, int], row: Paragraph) -> Text:
    """Assign numbers only to visible forms in order of first occurrence."""
    return tuple(ids.setdefault(word, len(ids) + 1) for word in row)


class Row(NamedTuple):
    """Private scoring information is kept in a separate file from writer input."""

    page: int
    rev: int
    old: int
    new: int
    hidden: set[int]
    x: Paragraph
    y: Paragraph

    def prompt(self) -> str:
        """Emit the two lengths and arrays only."""
        ids: dict[str, int] = {}
        left = local(ids, self.x)
        right = local(ids, self.y)
        return " ".join(map(str, (len(left), len(right), *left, *right))) + "\n"

    def key(self) -> str:
        """Give the evaluator the addresses and actual positions to restore."""
        return (
            "\t".join(
                map(
                    str, (self.page, self.rev, self.old, self.new, *sorted(self.hidden))
                )
            )
            + "\n"
        )


def leads(split: str, case: str, divisor: int) -> Iterator[Row]:
    """Match at the first position even for an empty or entirely different lead."""
    for item in pairs(split):
        if priority("page-check", item.page) % divisor:
            continue
        later = tuple(item.new.split())
        hidden = remove(case, item.page, 0, later)
        yield Row(
            item.page,
            item.revision,
            item.old_row,
            item.new_row,
            hidden,
            tuple(item.old.split()),
            contract(later, hidden),
        )


def articles(split: str, divisor: int) -> Iterator[Row]:
    """Choose an earlier paragraph based only on contracted later observations."""
    with Paragraphs(split) as later:
        for source in sample(split, Articles(split), divisor):
            info = later.by_row(source.new)
            hidden = [
                remove("article", info.page, j, line) for j, line in enumerate(source.y)
            ]
            visible = list(starmap(contract, zip(source.y, hidden, strict=True)))
            rows = collections(visible, source.x, hide=False)["ordered"]
            for j, line in enumerate(visible):
                i = rows.pick(j).row
                yield Row(
                    info.page,
                    info.revision,
                    source.old + i if i >= 0 else -1,
                    source.new + j,
                    hidden[j],
                    source.x[i] if i >= 0 else (),
                    line,
                )


def base(split: str, case: str) -> Path:
    """Separate the rehearsal from the complete partitions."""
    if split not in {"dev", "test", "pilot"} or case not in CASES:
        raise ValueError("Unknown panel")
    folder = DEST / "construct" / split / case
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def prepare(split: str, case: str) -> None:
    """Publish a private scoring key and a plain integer input for an isolated writer."""
    work = base(split, case)
    part, divisor = ("dev", 16) if split == "pilot" else (split, 1)
    prompts = (
        articles(part, divisor) if case == "article" else leads(part, case, divisor)
    )
    count = 0
    with TemporaryDirectory(dir=work) as folder:
        inputs, labels = Path(folder) / "requests", Path(folder) / "key"
        with (
            inputs.open("w", encoding="ascii") as writer,
            labels.open("w", encoding="ascii") as evaluator,
        ):
            for query in prompts:
                writer.write(query.prompt())
                evaluator.write(query.key())
                count += 1
        labels.replace(work / "key")
        inputs.replace(work / "requests")
    print(split, case, count, "paragraphs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "pilot"))
    parser.add_argument("case", choices=CASES)
    args = parser.parse_args()
    prepare(args.split, args.case)
