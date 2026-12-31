"""Audit the return prompts from the article leads and the original ballots."""

from __future__ import annotations

import argparse
import csv
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
PUBLIC = ROOT / "encyclopedia"
STUDY = ROOT / "recurrence" / "encyclopedia"
AFTER = STUDY.parent / "after"
OUT = AFTER / "checks"
UNAVAILABLE = 2**32 - 1
type Words = tuple[int, ...]
type Row = dict[str, str]


def prefix(
    d: Row,
    line: Words,
    ids: dict[Words, int],
) -> Iterator[tuple[str, Words]]:
    """Recreate each requested row with no dependency on the post-return program."""
    head = (int(d["row"]), int(d["cut"]), int(d["w"]))
    cut, w = head[1:]
    x = line[:w]
    if (
        len(x) != w
        or not 0 < w <= 5
        or not w + int(d["b"]) + int(d["c"]) <= cut <= len(line)
    ):
        raise ValueError("Inconsistent Collections")
    origin = line[w : w + 2]
    old = ids[origin + line[cut - 3 : cut]]
    if old != int(d["frame"]):
        raise ValueError("Wrong old key")

    middle = (old, int(d["b"]), int(d["c"]))
    if line[cut : cut + w] == x:
        known = (*head, 0, *middle, old, UNAVAILABLE, 0)
        yield "observed", known + line[: cut + w]

    count, _, first, step = map(int, d["move_vote"].split())
    if count > 1 and step in range(6):
        moved = tuple(map(int, d["move"].split()))
        if moved[step : step + w] != x[: 6 - step]:
            raise ValueError("First vote and proposed return disagree")
        new = line[:cut] + moved[:step]
        yield (
            "generated",
            (
                *head,
                step,
                *middle,
                ids.get(origin + new[-3:], UNAVAILABLE),
                first,
                count,
                *new,
                *x,
            ),
        )


def history(
    lines: Iterator[str],
    choices: Iterator[Row],
    vocab: dict[str, int],
) -> Iterator[tuple[Row, Words]]:
    """Require an ordered ledger, while encoding *every* row in source order."""
    d = next(choices, None)
    for row, raw in enumerate(lines):
        line = tuple(vocab.setdefault(w, len(vocab)) for w in raw.casefold().split())
        previous = 0
        while d and int(d["row"]) == row:
            if int(d["cut"]) <= previous:
                raise ValueError("Repeated or unordered site")
            previous = int(d["cut"])
            yield d, line
            d = next(choices, None)
    if d is not None:
        raise ValueError("Unmatched site")


def run(split: str) -> None:
    """Check the entire inventory and prepare independent inputs for replay.cpp."""
    OUT.mkdir(exist_ok=True)
    with (PUBLIC / "index" / "words").open(encoding="utf-8") as words:
        vocab = {word.removesuffix("\n"): i for i, word in enumerate(words)}
    first = len(vocab)
    with (STUDY / "frames").open(encoding="utf-8") as keys:
        ids = {tuple(map(int, k.split()[:5])): i for i, k in enumerate(keys)}
    counts = {"observed": 0, "generated": 0}
    seen = 0
    with ExitStack() as stack:
        queries = {
            kind: stack.enter_context(
                (AFTER / f"{split}.{kind}").open(encoding="utf-8")
            )
            for kind in counts
        }
        primary = {
            kind: stack.enter_context(
                (OUT / f"{split}.{kind}.initial").open("w", encoding="utf-8")
            )
            for kind in counts
        }
        lines = stack.enter_context((PUBLIC / f"{split}.txt").open(encoding="utf-8"))
        table = stack.enter_context((STUDY / f"{split}.tsv").open(encoding="utf-8"))
        for d, line in history(lines, csv.DictReader(table, delimiter="\t"), vocab):
            seen += 1
            for kind, expected in prefix(d, line, ids):
                got = tuple(map(int, queries[kind].readline().split()))
                if got != expected:
                    raise ValueError(f"Mismatch in {kind} at {expected[:2]}")
                counts[kind] += 1
                print(
                    *(
                        d[k]
                        for k in (
                            "row",
                            "cut",
                            "sites",
                            "pages",
                            "repeats",
                            "move",
                            "move_vote",
                        )
                    ),
                    sep="\t",
                    file=primary[kind],
                )
        if any(f.read(1) for f in queries.values()):
            raise ValueError("Unaccounted opening")
    with (STUDY / f"{split}.new").open(encoding="utf-8") as additions:
        new = [w for w in vocab if vocab[w] >= first]
        if new != [w.removesuffix("\n") for w in additions]:
            raise ValueError("New Masses out of order")
    (OUT / f"{split}.letters").write_bytes(bytes(word.isalpha() for word in vocab))
    print(
        split,
        "old choices",
        seen,
        "observed",
        counts["observed"],
        "generated",
        counts["generated"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
