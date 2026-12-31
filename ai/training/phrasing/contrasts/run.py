"""Make and score a two-choice position test from separate Wikipedia articles."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.contrasts.learn import Request, compare, infer, rotated
from ai.training.phrasing.contrasts.position import extract, pair
from ai.training.phrasing.data import OUT as PREVIOUS
from ai.training.subjects.case import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.phrasing.contrasts.learn import Learned
    from ai.training.phrasing.contrasts.position import Slot

OUT = PREVIOUS / "contrasts"


def record(path: Path, rows: Iterator[dict[str, int | str]]) -> None:
    """Save records in one order, with their digest for replication."""
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for i, row in enumerate(rows):
            if i == 0:
                writer.writerow(row)
            writer.writerow(row.values())
    print(path, sha256(path.read_bytes()).hexdigest(), flush=True)


def locations(book: Corpus, slots: list[Slot]) -> Iterator[dict[str, int | str]]:
    """Identify each held-out position for overlap and novelty checks."""
    for s in slots:
        yield {
            "row": s.row,
            "at": s.start,
            "phrase": " ".join(book.table.words[x] for x in s.phrase),
            "heading": s.title,
        }


def prompts(items: list[tuple[Slot, Slot]]) -> Iterator[Request]:
    """Make the order of the alternatives independent of the completion."""
    for a, b in items:
        first, second = sorted([a.title, b.title])
        for phrase in sorted([a.phrase, b.phrase]):
            yield Request(phrase, (first, second))


def proposals(
    book: Corpus, observations: list[Learned]
) -> Iterator[dict[str, int | str]]:
    """Compare names using the prompts and openings alone."""
    replacements = rotated(observations)
    usage = Counter(x for item in observations for x in item.ranked)
    widespread = {x for x, n in usage.items() if n * 100 >= len(observations)}
    for i, (item, shifted) in enumerate(zip(observations, replacements, strict=True)):
        p = item.question
        yield {
            "i": i,
            "phrase": " ".join(book.table.words[x] for x in p.phrase),
            "a": p.names[0],
            "b": p.names[1],
            "after_n": item.count,
            "before_n": item.reverse_count,
            "words": " ".join(item.ranked),
            "reversed": " ".join(item.before),
            "counts": " ".join(item.frequent),
            **compare(book, item, shifted, widespread),
        }


def run(source: str, split: str) -> None:
    """Prepare the position blocks and learn from unrelated headings in train."""
    folder = ROOT / source
    book = Corpus(folder)
    case = read(folder, len(book.table.words))
    out = OUT / f"{source}-{split}"
    out.mkdir(exist_ok=True, parents=True)
    slots = list(extract(folder / f"{split}.txt", book, case))
    record(out / "available.tsv", locations(book, slots))
    blocked = {x.title for x in slots}
    blocks = list(pair(book.table, slots))
    print(
        len(slots),
        "placements,",
        len(blocked),
        "excluded names,",
        len(blocks),
        "pairs",
        flush=True,
    )
    keys = [x for group in blocks for x in sorted(group, key=lambda s: s.phrase)]
    record(out / "keys.tsv", locations(book, keys))
    learned = []
    for i, question in enumerate(prompts(blocks)):
        learned.append(infer(book, case, question, blocked))
        if (i + 1) % 1000 == 0:
            print(i + 1, flush=True)
    record(out / "comparison.tsv", proposals(book, learned))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    run(args.source, args.split)
