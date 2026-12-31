"""Compare the matched origins on identical issued requests."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.editions.write.books.run import ARMS, manifest, selected
from ai.training.editions.write.books.split import DATA, HOLDOUT, SCHEMES
from ai.training.editions.write.ledger import new_words, trials
from ai.training.editions.write.run import WIDE
from ai.training.editions.write.score import Exposure, distinct

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.editions.write.ledger import Record
    from ai.training.editions.write.run import Direction, Seq


def pairings() -> Iterator[tuple[str, str]]:
    """Count gains for the first member of a pair."""
    yield "once", "raw"
    yield "twice", "once"
    yield "twice", "raw"
    for k in (1, 2):
        yield f"away{k}", f"size{k}"
        yield f"away{k}", "raw"
        yield f"away{k}", ("once" if k == 1 else "twice")
        for scheme in SCHEMES:
            yield f"{scheme}-other{k}", f"{scheme}-same{k}"
            yield f"{scheme}-other{k}", "raw"
    for arm in HOLDOUT:
        yield f"{arm}2", f"{arm}1"


def ledger(d: Direction, split: str) -> Iterator[tuple[Record, list[Seq]]]:
    """Cross-check both common controls against the earlier sealed ledgers."""
    path = DATA / f"{split}.{d.name}"
    with ExitStack() as stack:
        files = [
            stack.enter_context((path / f"{name}.txt").open(encoding="utf-8"))
            for name in ARMS
        ]
        for rec in trials(d, split):
            answers = [tuple(next(f).split()) for f in files]
            if answers[0] != rec.answer("seed") or answers[2] != rec.answer("training"):
                raise ValueError("Common controls disagree")
            yield rec, answers
        if any(next(f, None) is not None for f in files):
            raise ValueError("Unexpected extra forecasts")


@dataclass
class Hits:
    """Store one bit per graded request until all paired responses are available."""

    next_token: int = 0
    exact: int = 0
    positions: bytearray = field(default_factory=bytearray)


LABELS = ("six", "one_new", "two_new", "clear", "hard", "at6")


@dataclass
class Study:
    """Read identical panels under all choices of origins."""

    arms: list[Hits] = field(default_factory=lambda: [Hits() for _ in ARMS])
    panels: list[bytearray] = field(
        default_factory=lambda: [bytearray() for _ in LABELS]
    )
    n: int = 0

    def add(self, t: Record, outputs: list[Seq], exposure: Exposure) -> None:
        """Keep every opening, including after the actual last position."""
        self.n += 1
        enough = len(t.y) - t.q >= WIDE
        common = enough and t.q == WIDE
        gold = t.actual
        target = gold[:WIDE]
        if enough:
            clear = t.row not in exposure.flags
            n = len(new_words(target, t.x, t.prefix))
            hard = clear and n >= 2 and distinct(target, t, exposure)
            for panel, entered in zip(
                self.panels, (True, n > 0, n > 1, clear, hard, common), strict=True
            ):
                panel.append(entered)
        for s, a in zip(self.arms, outputs, strict=True):
            s.next_token += a[0] == gold[0]
            if enough:
                s.positions.append(a[:WIDE] == target)
            s.exact += common and a == gold

    def report(self, d: Direction, split: str, totals: TextIO, paired: TextIO) -> None:
        """Calculate gains and losses on the same real six positions."""
        counts = manifest(DATA / f"{split}.{d.name}")
        panels = tuple(int.from_bytes(m) for m in self.panels)
        print(
            d.name,
            "available",
            0,
            0,
            self.n,
            self.n,
            panels[-1].bit_count(),
            *(m.bit_count() for m in panels),
            sep="\t",
            file=totals,
        )
        records = {}
        for arm, s in zip(ARMS, self.arms, strict=True):
            bits = int.from_bytes(s.positions)
            if counts[arm][-1] != self.n or len(s.positions) != panels[0].bit_count():
                raise ValueError("Incomplete requests")
            records[arm] = bits
            print(
                d.name,
                arm,
                *counts[arm],
                s.next_token,
                s.exact,
                *((bits & m).bit_count() for m in panels),
                sep="\t",
                file=totals,
            )
        for a, b in pairings():
            gain = records[a] & ~records[b]
            loss = records[b] & ~records[a]
            print(
                d.name,
                a,
                b,
                *((x & m).bit_count() for m in panels for x in (gain, loss)),
                sep="\t",
                file=paired,
            )


def score(split: str) -> None:
    """Report training changes separately from writing performance."""
    ex = Exposure.build(split, words_only=False)
    with (
        (DATA / f"{split}.counts.tsv").open("w", encoding="utf-8") as totals,
        (DATA / f"{split}.pairs.tsv").open("w", encoding="utf-8") as paired,
    ):
        print(
            "direction",
            "method",
            "changed_rows",
            "sites",
            "requests",
            "one",
            "full",
            *LABELS,
            sep="\t",
            file=totals,
        )
        print(
            "direction",
            "first",
            "second",
            *(k + "_" + g for k in LABELS for g in ("gain", "loss")),
            sep="\t",
            file=paired,
        )
        for d in selected(split):
            study = Study()
            for t, answers in ledger(d, split):
                study.add(t, answers, ex)
            study.report(d, split, totals, paired)
            print(split, d.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    score(parser.parse_args().split)
