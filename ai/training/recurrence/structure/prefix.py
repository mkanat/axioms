"""Test the full prefix after X using only held-out visible positions."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.overlap import UNKNOWN, positions
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.structure.collect import WORK
from ai.training.recurrence.structure.search import release

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq


def openings(split: str) -> list[Seq]:
    """Read X widths and visible tokens, excluding candidate and reference replies."""
    result = []
    with (DATA / f"{split}.requests").open(encoding="utf-8") as f:
        for entry, t in zip(f, records(DATA / f"{split}.tsv"), strict=True):
            values = numbers(entry)
            r, q = values[:2]
            w = int(t["w"])
            if (r, q) != (int(t["row"]), int(t["cut"])) or q < w + 5:
                raise ValueError("Inconsistent opening")
            result.append(values[2 + w : 2 + q])
    return result


def locate(
    table: Index, first: int, words: list[str], missing: set[Seq]
) -> dict[Seq, tuple[int, int]]:
    """Keep one occurrence in the earliest shard containing the uninterrupted words."""
    hits = {}
    wanted = {x for phrase in missing for x in phrase}
    codes = {w: table.ids.get(words[w], UNKNOWN) for w in wanted}
    missed: Seq = ()
    for i, seq in enumerate(sorted(missing)):
        if i and i % 500 == 0:
            release(table)
        # Longer prefixes of an absent sequence are absent in the same shard.
        if missed and seq[: len(missed)] == missed:
            continue
        if any(codes[w] == UNKNOWN for w in seq):
            missed = seq
            continue
        pattern = array("I", (codes[w] for w in seq))
        p = next(positions(table, pattern), None)
        if p is not None:
            r = table.row(p)
            hits[seq] = (first + r, p - table.starts[r])
        else:
            missed = seq
    return hits


def run(split: str) -> None:
    """Probe every opening anywhere within a single training paragraph."""
    WORK.mkdir(parents=True, exist_ok=True)
    words = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    words.extend((DATA / f"{split}.new").read_text(encoding="utf-8").splitlines())
    items = openings(split)
    distinct = set(items)
    found: dict[Seq, tuple[int, int]] = {}
    for part in shards():
        found.update(
            locate(Index(part.directory), part.first, words, distinct - found.keys())
        )
        print(part.name, len(found), "/", len(distinct), flush=True)
    with (WORK / f"{split}.prefix").open("w", encoding="utf-8") as f:
        for item in items:
            print(*found.get(item, (-1, -1)), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
