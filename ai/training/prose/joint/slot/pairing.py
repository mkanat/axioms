"""Count the effects of observations in the crossed and uncrossed positions."""

from __future__ import annotations

import argparse
import csv
import subprocess
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator


class Pair(NamedTuple):
    """Four counts of distinct training articles at the given distance."""

    xf: int
    yz: int
    xz: int
    yf: int

    def rules(self) -> dict[str, bool]:
        """Give each comparison its own scope."""
        repeated = self.xf >= 2 and self.yz >= 2
        crossed = bool(self.xz or self.yf)
        return {
            "specific": repeated and not crossed,
            "repeated": repeated,
            "uncrossed": not crossed,
            "x_only": self.xf >= 2 and not self.xz,
            "y_only": self.yz >= 2 and not self.yf,
            "larger": self.xf > self.xz and self.yz > self.yf,
        }


def approved(a: Pair, b: Pair) -> set[str]:
    """Keep the control using the opposite direction separate."""
    return (
        {"all"}
        | {name for name, ok in a.rules().items() if ok}
        | {"reversed_" + name for name, ok in b.rules().items() if ok}
    )


class Cut(NamedTuple):
    """The two specific predictions and the visible evidence at one opening."""

    number: int
    depth: int
    x: int
    y: int
    z: int
    exact: int
    every: int
    specific: set[str]
    basic: set[str]


def decisions(work: Path) -> Iterator[Cut]:
    """Link verified article counts to just the eligible donor choices."""
    layout = Struct("<55I")
    item = Struct("<17I")
    with (
        (work / "observations").open("rb") as ballot,
        (work / "pairing").open("rb") as support,
    ):
        while data := ballot.read(layout.size):
            a = layout.unpack(data)
            if not a[8]:
                continue
            r = item.unpack(support.read(item.size))
            if a[0] != r[0]:
                raise ValueError("Different pairing order")
            cells = [Pair(*r[k : k + 4]) for k in (1, 5, 9, 13)]
            yield Cut(
                a[0],
                a[2],
                a[4],
                a[5],
                a[6],
                a[8],
                a[12],
                approved(cells[0], cells[1]),
                approved(cells[2], cells[3]),
            )
        if support.read(1):
            raise ValueError("Unused pairing")


@dataclass
class Effect:
    """Count signed changes per request and per article."""

    n: int = 0
    pages: int = 0
    changes: int = 0
    before: int = 0
    after: int = 0
    gain: int = 0
    loss: int = 0
    up: int = 0
    down: int = 0
    article: int = -1
    delta: int = 0

    def close(self) -> None:
        """Close the previous article."""
        self.up += self.delta > 0
        self.down += self.delta < 0
        self.delta = 0

    def add(self, page: int, answer: int, old: int, new: int) -> None:
        """Score one accepted decision."""
        if page != self.article:
            self.close()
            self.pages += 1
            self.article = page
        self.n += 1
        self.changes += old != new
        self.before += old == answer
        self.after += new == answer
        self.gain += new == answer != old
        self.loss += old == answer != new
        self.delta += int(new == answer) - int(old == answer)

    def result(self) -> list[int]:
        """Finalize and return named public columns in order."""
        self.close()
        return [
            self.n,
            self.pages,
            self.changes,
            self.before,
            self.after,
            self.gain,
            self.loss,
            self.up,
            self.down,
        ]


class Cases:
    """Evaluate accepted choices without giving outcome access to the writer."""

    def __init__(self, split: str, *, pilot: bool) -> None:
        """Read only the evaluation fields required by the stated checks."""
        self.corpus = Corpus("pilot" if pilot else split)
        self.train = words(self.corpus.root / "links" / "index" / "text")
        self.pages = words(self.corpus.prose / split / "pages")
        self.letters = (self.corpus.prose / split / "letters").read_bytes()
        self.screen = words(self.corpus.prose / "overlap" / f"{split}.rows")
        self.ledgers = [words(folder(pilot=pilot) / f"{split}.next")]
        if not pilot:
            self.ledgers.append(
                words(self.corpus.prose / "literal" / f"{split}.strong_next")
            )
        self.cursors = [0] * len(self.ledgers)
        self.records: dict[tuple[str, str, str, str], Effect] = {}

    def baseline(self, i: int) -> int:
        """Use the live selection with its specified fallback."""
        for k, ledger in enumerate(self.ledgers):
            pos = self.cursors[k]
            while pos < len(ledger) and ledger[pos] < i:
                pos += 7
            self.cursors[k] = pos
            if pos < len(ledger) and ledger[pos] == i:
                return ledger[pos + 1]
        site = self.corpus.one[8 * i + 5]
        if not site:
            raise ValueError("No literal answer for known ending")
        return self.train[site + 1]

    def include(self, c: Cut) -> None:
        """Count both hypotheses as well as their direct overlap."""
        i = c.number
        row = bisect_right(self.corpus.first, i) - 1
        answer = self.corpus.text[i + row + 3]
        page = self.pages[row]
        selected = self.baseline(i)
        for method, f, rules, controls in (
            ("exact", c.exact, c.specific, {"donor": c.z, "combined": selected}),
            ("every", c.every, c.basic, {"donor": c.z, "combined": selected}),
            ("both", c.exact, c.specific & c.basic, {"every": c.every}),
        ):
            groups = ["all"]
            if not any(self.screen[2 * row : 2 * row + 2]):
                groups.append("clear")
            if c.depth > self.corpus.one[8 * i]:
                groups.append("new_xq")
            if all(self.letters[v] for v in (c.x, c.y, c.z, f)):
                groups.append("letters")
            for rule in rules:
                for name, old in controls.items():
                    for group in (*groups, "first"):
                        effect = self.records.setdefault(
                            (method, rule, group, name), Effect()
                        )
                        if group != "first" or effect.article != page:
                            effect.add(page, answer, old, f)

    def output(self, path: Path) -> None:
        """Export all nonempty comparisons."""
        with path.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "method",
                    "rule",
                    "group",
                    "baseline",
                    "n",
                    "pages",
                    "changed",
                    "before",
                    "after",
                    "gain",
                    "loss",
                    "up",
                    "down",
                ]
            )
            for key, effect in sorted(self.records.items()):
                writer.writerow([*key, *effect.result()])


def run(stage: str, split: str, *, pilot: bool) -> None:
    """File observations before measuring the responses."""
    work = WORK / "slot" / ("pilot" if pilot else split)
    with TemporaryDirectory(dir=work) as tmp:
        if stage == "write":
            dest = Path(tmp) / "pairing"
            subprocess.run(
                [program("slot/pairing"), home(pilot=pilot), work, dest], check=True
            )
        else:
            dest = Path(tmp) / "pairing.tsv"
            test = Cases(split, pilot=pilot)
            for cut in decisions(work):
                test.include(cut)
            test.output(dest)
        dest.replace(work / dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("write", "report"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    run(args.stage, args.split, pilot=args.pilot)
