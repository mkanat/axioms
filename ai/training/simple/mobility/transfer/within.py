"""Check the signed chooser on two unseen placements from the same article."""

from __future__ import annotations

import argparse
import struct
import subprocess
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.transfer.report import lookup
from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    OUT,
    PARTS,
    compile_tool,
    digest,
)
from ai.training.simple.mobility.transfer.score import verified

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

RULES = {
    "first": 0,
    "second": 1,
    "third": 2,
    "reverse": 3,
    "farther": 4,
    "Y_any": 10,
    "permute": 11,
    "skip": 12,
    "weak_first": 14,
    "outside": 16,
    "unpaired": 17,
}
type Record = tuple[int, ...]


def read(file: Path, n: int) -> Iterator[Record]:
    """Unpack little-endian unsigned records of fixed length."""
    layout = struct.Struct(f"<{n}I")
    with file.open("rb") as stream:
        while chunk := stream.read(layout.size * 4096):
            for values in layout.iter_unpack(chunk):
                yield tuple(int(w) for w in values)


class Exercise(NamedTuple):
    """Two placements and the recorded answers of the original chooser."""

    q: Record
    key: Record
    flags: Record

    def sign(self) -> int:
        """Measure the occupant from the edge of Y."""
        match self.q[8]:
            case 0:
                return 1
            case 4:
                return -1
            case _:
                raise ValueError("Unexpected displacement")

    def decide(self, method: str) -> int:
        """Determine which assignment has more supported positions."""
        mask = 1 << RULES[method]
        a, b, c, d = (int(bool(n & mask)) for n in self.flags[:4])
        margin = (a + d - b - c) * (-1 if self.key[2] else 1)
        return (margin > 0) - (margin < 0)

    def verify(self, text: array[int], starts: list[int], *, cross: bool) -> int:
        """Check the actual words and page membership of both assignments."""
        p, q, flip = self.key
        pages = set()
        width = 0
        for k, pos in enumerate((p, q)):
            phrase = tuple(w for w in self.q[3 * k : 3 * k + 3] if w)
            if (width and len(phrase) != width) or not phrase:
                raise ValueError("Unmatched origin widths")
            width = len(phrase)
            if tuple(text[pos + 1 - width : pos + 1]) != phrase:
                raise ValueError("Incorrect origin")
            at = pos + 1 if self.sign() > 0 else pos - width
            if text[at] != self.q[6 + (flip ^ k)]:
                raise ValueError("Incorrect occupant")
            pages.add(bisect_right(starts, pos) - 1)
        if cross != (len(pages) == 2) or (not cross and abs(p - q) <= width):
            raise ValueError("Invalid pairing")
        return min(pages)


def items(folder: Path) -> Iterator[Exercise]:
    """Read after all choices have been made."""
    for q, key, flags in zip(
        read(folder / "questions", 9),
        read(folder / "solutions", 3),
        read(folder / "choices", 6),
        strict=True,
    ):
        yield Exercise(q, key, flags)


@dataclass
class Counts:
    """Track the chooser's votes alone and the additional wins on ties at Y."""

    n: int = 0
    win: int = 0
    loss: int = 0
    y_win: int = 0
    y_loss: int = 0
    tie_win: int = 0
    tie_loss: int = 0

    def add(self, x: int, y: int) -> None:
        """Preserve the original label and both hypothetical placements."""
        self.n += 1
        self.win += int(x > 0)
        self.loss += int(x < 0)
        self.y_win += int(y > 0)
        self.y_loss += int(y < 0)
        if not y:
            self.tie_win += int(x > 0)
            self.tie_loss += int(x < 0)

    def row(self) -> Record:
        """Include explicit ties and residual indecisions."""
        return (
            self.n,
            self.win,
            self.n - self.win - self.loss,
            self.loss,
            self.y_win,
            self.n - self.y_win - self.y_loss,
            self.y_loss,
            self.tie_win,
            self.tie_loss,
        )


type Results = dict[tuple[int, str, str], Counts]


def check_blocks(blocks: dict[int, list[tuple[int, Record]]]) -> None:
    """Require identical observations before and after exchanging competitors."""
    for group in blocks.values():
        counts = [
            Counter(pos for kind, key in group if kind == cohort for pos in key[:2])
            for cohort in (0, 1)
        ]
        if len(group) != 4 or counts[0] != counts[1] or len(counts[0]) != 4:
            raise ValueError("Mismatched observations")


def score(folder: Path) -> Results:
    """For each direction only one original question per page can survive."""
    root = folder / "within"
    text = array("I")
    text.frombytes((folder / "given").read_bytes())
    starts = [i + 1 for i, w in enumerate(text) if not w]
    pages: set[tuple[int, int]] = set()
    blocks: dict[int, list[tuple[int, Record]]] = defaultdict(list)
    result = {
        (d, s, m): Counts()
        for d in (1, -1)
        for s in ("within", "matched", "cross")
        for m in RULES
    }
    for case, (cross, block) in zip(items(root), read(root / "groups", 2), strict=True):
        page = case.verify(text, starts, cross=bool(cross))
        sign = case.sign()
        if not cross:
            if (page, sign) in pages:
                raise ValueError("Repeated article")
            pages.add((page, sign))
        if block:
            blocks[block].append((cross, case.key))
        cohorts = (
            ("cross",) if cross else ("within", "matched") if block else ("within",)
        )
        y = case.decide("Y_any")
        for method in RULES:
            x = case.decide(method)
            for sub in cohorts:
                result[(sign, sub, method)].add(x, y)
    check_blocks(blocks)
    for d in (1, -1):
        counts = lookup(root / "counts.tsv", offset=str(d))
        for group in ("within", "matched", "cross"):
            tally = int(counts["retained" if group == "within" else "matched"])
            if result[(d, group, "third")].n != tally:
                raise ValueError("Counts disagree")
    return result


def check_decoder(folder: Path) -> None:
    """Confirm the independent reader reproduces the original study at +1."""
    controls = {m: Counts() for m in RULES}
    for trial in items(folder):
        if trial.q[8] != 0:
            continue
        y = trial.decide("Y_any")
        for name, counter in controls.items():
            counter.add(trial.decide(name), y)
    for name, counter in controls.items():
        first = lookup(folder / "positions.tsv", subset="all", offset="1", method=name)
        joint = lookup(
            folder / "joint.tsv",
            subset="all",
            offset="1",
            method=name,
            order="Y_then_X",
        )
        if counter.row()[:4] != tuple(
            int(first[k]) for k in ("n", "win", "tie", "loss")
        ) or counter.row()[-2:] != tuple(int(joint[k]) for k in ("improved", "worse")):
            raise ValueError(f"Unreproduced original decisions for {name}")


def evaluate(writer: Path, judge: Path, dest: Path, folder: Path, side: str) -> None:
    """Record new questions and conceal assignments from the unchanged judge."""
    root = folder / "within"
    root.mkdir(exist_ok=True)
    subprocess.run([writer, dest, folder / "given", side, root], check=True)
    digest(
        [root / f for f in ("groups", "questions", "solutions", "counts.tsv")],
        root / "sampled.sha256",
    )
    subprocess.run(
        [judge, dest, root / "questions", side, root / "choices"], check=True
    )
    digest([root / "choices"], root / "chosen.sha256")
    check_decoder(folder)
    results = score(folder)
    with (folder / "within.tsv").open("w", encoding="utf-8") as out:
        print(
            "offset\tsubset\tmethod\tn\twin\ttie\tloss\ty_win\ty_tie\ty_loss\ttie_win\ttie_loss",
            file=out,
        )
        for (d, subset, method), values in results.items():
            print(d, subset, method, *values.row(), sep="\t", file=out)
    digest([folder / "within.tsv"], root / "checked.sha256")


def main() -> None:
    """Run a separately identified postcalibration control."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=PARTS)
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    root = OUT / "different" if args.different else OUT
    verified(OUT / "train.sha256")
    verified(OUT / "strong.sha256")
    writer = compile_tool(OUT, "within")
    judge = compile_tool(OUT, "assign")
    for part in args.part:
        for side in (args.side,) if args.side else EDITIONS:
            folder = root / f"{part}.{side}"
            print(folder, flush=True)
            evaluate(writer, judge, OUT, folder, side)


if __name__ == "__main__":
    main()
