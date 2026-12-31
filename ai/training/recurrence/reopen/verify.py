"""Replay every decision from the visible prompt, including after wrong answers."""

from __future__ import annotations

import argparse
import os
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.openings import Vocab, eligible, read_frames
from ai.training.recurrence.reopen.chain import NAMES, OUT, SIZES, visit
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq

BUDGET = 36
INDEX = SOURCE / "index"


class Decision(NamedTuple):
    """Append one reply to the supplied visible prompt."""

    visible: Seq
    width: int
    offset: int
    reply: Seq


class Trail(NamedTuple):
    """Every actual decision by one writer at one opening."""

    row: int
    arm: int
    steps: list[Decision]

    @property
    def written(self) -> Seq:
        """Read the complete reply, including any End."""
        return tuple(x for d in self.steps for x in d.reply)


def trails(split: str) -> Iterator[Trail]:
    """Demand the entire declared sample in order and reconstruct intermediate prompts."""
    with (
        (OUT / f"{split}.prompts").open(encoding="ascii") as prompts,
        (OUT / f"{split}.trace").open(encoding="ascii") as trace,
    ):
        for row in prompts:
            p = numbers(row)
            if len(p) != p[1] + 2 or min(p[2:]) <= 0:
                raise ValueError("Invalid starting words")
            for arm, size in enumerate(SIZES):
                visible = p[2:]
                steps = []
                while len(visible) < p[1] + BUDGET:
                    item = numbers(next(trace))
                    if item[:3] != (p[0], len(visible), arm):
                        raise ValueError("Missing decision")
                    width, h = item[3:5]
                    block = item[5:]
                    if (
                        width > len(visible)
                        or h > 6
                        or len(block) > size
                        or 0 in block[:-1]
                    ):
                        raise ValueError("Invalid decision")
                    steps.append(Decision(visible, width, h, block))
                    if not block or block[-1] == 0:
                        break
                    if len(block) != size:
                        raise ValueError("Short answer without End")
                    visible += block
                yield Trail(p[0], arm, steps)
        if next(trace, None):
            raise ValueError("Extra replies")


def visible_vocab(split: str) -> Vocab:
    """Reconstruct prompt IDs before consulting any answers."""
    v = Vocab(INDEX)
    with (OUT / f"{split}.words").open(encoding="utf-8") as words:
        for i, s in enumerate(words, v.first_new):
            if v.encode(s) != [i]:
                raise ValueError("Inconsistent spelling table")
    return v


def panels(split: str) -> dict[int, str]:
    """Label assignments only after the writer has finished."""
    return {
        int(r): label
        for r, label in (
            s.split()
            for s in (OUT / f"{split}.sample").read_text(encoding="ascii").splitlines()
        )
    }


def decisions(split: str) -> Iterator[tuple[int, Decision]]:
    """Read the exact history on which each proposal was made."""
    for t in trails(split):
        for d in t.steps:
            yield t.arm, d


def prepare(split: str) -> None:
    """Repeat the original request construction on the full, generated histories."""
    v = visible_vocab(split)
    table = read_frames(DATA / "frames")
    with (
        (OUT / f"{split}.plain").open("w", encoding="ascii") as plain,
        (OUT / f"{split}.requests").open("w", encoding="ascii") as moved,
    ):
        for i, (_, d) in enumerate(decisions(split)):
            line = list(d.visible)
            print(i, len(line), *line, file=plain)
            for q, pairs in eligible(v, table, line):
                if q == len(line):
                    print(
                        i,
                        q,
                        *line,
                        len(pairs),
                        *(x for pair in pairs for x in pair),
                        file=moved,
                    )


def check(split: str) -> None:
    """Compare full blocks, End or abstention, exact suffix width and X offset."""
    literal = records(OUT / f"{split}.literal.tsv")
    sparse = zip(
        records(OUT / f"{split}.tsv"), records(OUT / f"{split}.nearest"), strict=True
    )
    item = next(sparse, None)
    counts = dict.fromkeys(NAMES, 0)
    for i, ((arm, d), f) in enumerate(zip(decisions(split), literal, strict=True)):
        key = str(i), str(len(d.visible))
        if (f["row"], f["cut"]) != key or int(f["width"]) != d.width:
            raise ValueError("Different suffix alignment")
        if item and int(item[0]["row"]) == i:
            if any((e["row"], e["cut"]) != key for e in item):
                raise ValueError("Different frame")
            choice = visit(f, *item)
            item = next(sparse, None)
        else:
            choice = visit(f, None, None)
        offset = choice.offsets[arm // 2] if arm % 2 else 6
        if choice.blocks[arm] != d.reply or d.offset != offset:
            raise ValueError(f"Different reply or choice at {i} for {NAMES[arm]}")
        counts[NAMES[arm]] += 1
    if item:
        raise ValueError("Unused request")
    print("Verified", counts)


def replay(split: str) -> None:
    """Use unmodified source writers, with all outputs and executables in scratch."""
    prepare(split)
    name = os.path.relpath(OUT / split, DATA)
    subprocess.run(
        [
            compile_program("suffix/write", OUT),
            INDEX,
            OUT / f"{split}.plain",
            OUT / f"{split}.literal",
            "--all",
        ],
        check=True,
    )
    subprocess.run([compile_program("write", OUT), INDEX, DATA, name], check=True)
    subprocess.run(
        [
            compile_program("structure/nearest", OUT),
            INDEX,
            DATA,
            name,
            OUT / f"{split}.nearest",
        ],
        check=True,
    )
    check(split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    replay(parser.parse_args().split)
