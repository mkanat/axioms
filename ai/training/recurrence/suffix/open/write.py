"""Let the first Collection return on any opening with a supported suffix."""

from __future__ import annotations

import argparse
import csv
import subprocess
from typing import TYPE_CHECKING

from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.returns.write import legal
from ai.training.recurrence.suffix.write import INDEX, OUT, SOURCE
from ai.training.recurrence.survey import compile_program, prepare

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Record, Seq

OUTPUT = OUT / "open"


def request(v: Vocab, prefix: Seq, d: Record) -> Seq:
    """Pass only the spelling at Start, the suffix and its earlier literal tally."""
    r, q = int(d["row"]), int(d["cut"])
    if q != len(prefix):
        raise ValueError("Different prefix lengths")
    length = int(d["width"])
    if not 0 < length < q:
        return ()
    first = prefix[: min(5, q - length)]
    allowed = legal(v, first)
    if not allowed:
        return ()
    whole = tuple(map(int, d["whole"].split()))
    padded = whole + (0,) * (6 - len(whole))
    return (r, q, length, int(d["sites"]), allowed, *first, *prefix[-length:], *padded)


def requests(split: str) -> None:
    """Use only the shared literal table and the visible ends of each prefix."""
    v = Vocab(INDEX)
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as rows,
        (OUT / f"{split}.all.tsv").open(encoding="ascii") as table,
        (OUTPUT / f"{split}.requests").open("w", encoding="ascii") as work,
    ):
        decisions = csv.DictReader(table, delimiter="\t")
        for r, raw in enumerate(rows):
            line = tuple(v.encode(raw))
            for q in range(1, len(line) + 1):
                d = next(decisions)
                if (int(d["row"]), int(d["cut"])) != (r, q):
                    raise ValueError("Wrong literal answer")
                data = request(v, line[:q], d)
                if data:
                    print(*data, file=work)
        if next(decisions, None):
            raise ValueError("Unconsumed suffixes")


def run(split: str) -> None:
    """Estimate returns without the five-position frame table."""
    prepare(INDEX, OUTPUT)
    requests(split)
    exe = compile_program("suffix/open/write")
    subprocess.run([exe, INDEX, OUTPUT, OUTPUT / split], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
