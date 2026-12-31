"""Test return of the first Collection with only a final alignment in common."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import DATA, SIMPLE, SOURCE, load, numbers, records
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.openings import Vocab

OUTPUT = SIMPLE / "returns"


def legal(v: Vocab, visible: Seq) -> int:
    """Mark every possible opening width, regardless of the two anchors."""
    mask = 0
    rare = False
    if v.words[visible[0]].isalpha():
        for w, x in enumerate(visible[:5], 1):
            if v.words[x].isalpha():
                if x >= v.first_new or v.counts[x + 1] - v.counts[x] < 100000:
                    rare = True
                if rare:
                    mask |= 1 << w
    return mask


def write(split: str) -> None:
    """Read widths from prior writers. The rest of each request is visible text."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    v = load(split)
    with (
        (DATA / f"{split}.requests").open(encoding="ascii") as prompts,
        (OUTPUT / f"{split}.requests").open("w", encoding="ascii") as out,
    ):
        main = records(DATA / f"{split}.tsv")
        suffix = records(SIMPLE / f"{split}.tsv")
        for prompt, a, b in zip(prompts, main, suffix, strict=True):
            p = numbers(prompt)
            r, q = p[:2]
            if any((int(d["row"]), int(d["cut"])) != (r, q) for d in (a, b)):
                raise ValueError("Different openings")
            words = p[2 : 2 + q]
            print(r, q, b["width"], a["c"], a["w"], legal(v, words), *words, file=out)


def run(split: str) -> None:
    """Apply all six start comparisons, plus a matched check on the chosen C."""
    write(split)
    exe = compile_program("suffix/returns/write")
    subprocess.run([exe, SOURCE / "index", DATA, OUTPUT / split], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
