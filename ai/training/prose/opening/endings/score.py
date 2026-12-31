"""Measure stopping decisions against the original switches and all true positions."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.opening.audit import columns
from ai.training.prose.opening.compare import Table, trim
from ai.training.prose.opening.endings.proposals import INFO, NAMES, WORK, ordinary
from ai.training.prose.opening.ledger import CODE, DATA, Text, mapped, numbers
from ai.training.prose.opening.reference.counts import Spread
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.ledger import Tokens

type Proposals = dict[str, tuple[int, ...]]


@dataclass
class Count:
    """A change in the exact whole reply, pairing against the original transfer."""

    n: int = 0
    n6: int = 0
    first: int = 0
    six: int = 0
    through: int = 0
    changes: int = 0
    wins: int = 0
    losses: int = 0
    pages: Spread = field(default_factory=Spread)

    def add(self, page: int, truth: Tokens, proposal: Tokens, prior: Tokens) -> None:
        """Include early End when comparing wins and losses."""
        hit = truth == proposal
        old = truth == prior
        self.n += 1
        self.n6 += truth[-1] != 0
        self.first += truth[0] == proposal[0]
        self.six += hit and truth[-1] != 0
        self.through += hit
        self.changes += proposal != prior
        self.wins += hit and not old
        self.losses += old and not hit
        self.pages.add(page, int(hit) - int(old))

    def counts(self) -> Tokens:
        """Use the original transfer as the reference for paired full answers."""
        return (
            self.n,
            self.n6,
            self.pages.pages,
            self.first,
            self.six,
            self.through,
            self.changes,
            self.wins,
            self.losses,
            self.pages.up,
            self.pages.down,
        )


def type_of_end(one: Tokens, chosen: Tokens) -> str:
    """Characterize disagreement without consulting any reference tokens."""
    a, b = ordinary(one), ordinary(chosen)
    if a == b:
        return "neither" if a == 6 else "same_end"
    if a == 6:
        return "opening_stops"
    if b == 6:
        return "literal_stops"
    return "different_ends"


def groups(*, first: bool, returned: bool, truth: Tokens, kind: str) -> Iterator[str]:
    """Evaluate the same policies in every predeclared group."""
    where = "first" if first else "later"
    why = "return" if returned else "length"
    actual = f"remaining_{ordinary(truth)}"
    yield "all"
    yield where
    yield why
    yield kind
    yield f"{where}_{why}"
    yield f"{why}_{kind}"
    yield actual
    yield f"{where}_{actual}"


def tables(split: str) -> dict[str, Table]:
    """Include every switched address, whether a guard uses it or leaves One."""
    return {
        "primary": Table(DATA / f"{split}.primary"),
        **{k: Table(WORK / f"{split}.{k}") for k in ("one", *NAMES)},
    }


def replies(index: int, readers: dict[str, Table]) -> Proposals:
    """No guard may be applied outside the original intervention."""
    a = {name: reader.read(index) for name, reader in readers.items()}
    base = a["one"]
    if not base or not a["primary"]:
        raise ValueError("Missing original proposal")
    return {name: reply or base for name, reply in a.items()}


def common(split: str) -> None:
    """Run the independent all-cut scorer on the supplemental proposal."""
    with TemporaryDirectory(dir=WORK) as tmp:
        exe = compile_cpp(CODE.parent / "score.cpp", Path(tmp))
        with (WORK / f"{split}.total").open("w", encoding="ascii") as out:
            subprocess.run(
                [exe, ROOT, split, "one", "file", WORK / f"{split}.guard"],
                check=True,
                stdout=out,
            )


def validate(split: str, counts: dict[str, Count]) -> None:
    """Match full opening counts and changes against the original and common scores."""
    result = columns(WORK / f"{split}.total", ("group",))[("all",)]
    baseline = columns(DATA / f"{split}.total", ("rule", "baseline", "group"))[
        ("primary", "one", "all")
    ]
    for key, field_name in (("1", "first"), ("6", "six"), ("_full", "through")):
        for method, record in (("guard", result), ("primary", baseline)):
            change = getattr(counts[method], field_name) - getattr(
                counts["one"], field_name
            )
            if change != record["trial" + key] - record["base" + key]:
                raise ValueError(("Independent comparison mismatch", method, key))


def summarize(split: str) -> None:
    """Join hidden outcomes only to the fixed comparison files."""
    words = Text(ROOT / "prose" / split)
    pages = numbers(ROOT / "prose" / split / "pages")
    readers = tables(split)
    scores: dict[str, dict[str, Count]] = {}
    for raw in INFO.iter_unpack(mapped(WORK / f"{split}.requests")):
        i, r, q, h = map(int, raw)
        a = replies(i, readers)
        truth = trim((*words.row(r)[q : q + 6], 0))
        page = pages[r]
        first = r == 0 or pages[r - 1] != page
        kind = type_of_end(a["one"], a["primary"])
        for name in groups(first=first, returned=h < 6, truth=truth, kind=kind):
            if name not in scores:
                scores[name] = defaultdict(Count)
            counts = scores[name]
            for rule, reply in a.items():
                counts[rule].add(page, truth, reply, a["primary"])
    if any(t.current is not None for t in readers.values()):
        raise ValueError("Leftover proposal")
    validate(split, scores["all"])
    with (WORK / f"{split}.counts").open("w", encoding="ascii") as out:
        print(
            "panel rule n n6 pages first six through changes wins losses up down",
            file=out,
        )
        for panel, counts in sorted(scores.items()):
            for name, score in counts.items():
                if (
                    score.wins - score.losses
                    != score.through - counts["primary"].through
                ):
                    raise ValueError(("Lost paired change", panel, name))
                print(panel, name, *score.counts(), file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    common(args.split)
    summarize(args.split)
