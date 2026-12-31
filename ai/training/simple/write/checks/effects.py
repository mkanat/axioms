"""Keep the same questions when intervening on a proposed landing."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.checks.competition import CONTROLS, DIR, METHODS
from ai.training.simple.write.checks.replay import OUT, SPLITS, Align, Claim, load, rows
from ai.training.simple.write.checks.report import (
    Comparison,
    Panel,
    Result,
    assess,
    ballots,
    digest,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.write.checks.replay import Pair, Support


class Proposal(NamedTuple):
    """Use proposed control positions from the same sealed ledger."""

    label: str
    claim: Claim
    positions: tuple[int, ...]

    def test(self) -> Iterator[tuple[str, int]]:
        """Hold the decision to move fixed, including when the control returns to u."""
        yield "copy", self.claim.u
        yield "fixed", self.claim.u + self.claim.fixed
        yield "before", self.claim.d - 1
        yield "after", self.claim.d + 1
        yield from zip(CONTROLS, self.positions, strict=True)


def read(path: Path) -> Iterator[Proposal]:
    """Reject unknown methods, duplicate questions and disorder."""
    previous = (-1, 0, 0)
    with path.open(encoding="utf-8", newline="") as f:
        inp = csv.reader(f, delimiter="\t")
        if next(inp) != ["method", *Claim._fields, *CONTROLS]:
            raise ValueError(f"Wrong header for {path}")
        for label, *values in inp:
            if len(values) != len(Claim._fields) + len(CONTROLS):
                raise ValueError("Wrong column count")
            item = Claim(*map(int, values[: len(Claim._fields)]))
            key = item.page, METHODS.index(label), item.cut
            if previous >= key:
                raise ValueError(f"Duplicated or unordered rows at {key}")
            previous = key
            yield Proposal(label, item, tuple(map(int, values[len(Claim._fields) :])))


def verify(path: Path, replay: Path) -> None:
    """Require every two-position majority decision to agree with the first replay."""
    original = (p.claim for p in read(path) if p.label == "all2")
    for x, y in zip(original, ballots(replay), strict=True):
        if x != y:
            raise ValueError((x, y))


@dataclass(slots=True)
class Contrast:
    """Compare an intervention versus the proposed movement on matched questions."""

    counts: Counter[str] = field(default_factory=Counter)
    delta: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, available: Result, move: Result, other: Result) -> None:
        """Count wins and losses directly."""
        self.delta[page] += int(move.two) - int(other.two)
        self.counts["cuts"] += 1
        for name, values in (
            ("available", available),
            ("move", move),
            ("other", other),
        ):
            for k, hit in zip(Result._fields, values, strict=True):
                self.counts[f"{name}_{k}"] += hit
        self.counts["won"] += move.two and not other.two
        self.counts["lost"] += other.two and not move.two
        self.counts["both"] += move.two and other.two
        self.counts["neither"] += available.two and not (move.two or other.two)

    def export(self) -> dict[str, int]:
        """Check totals on all proposals and the two-real-token partition."""
        x = self.counts
        if (
            self.delta.total() != x["move_two"] - x["other_two"]
            or x["won"] + x["both"] != x["move_two"]
            or x["lost"] + x["both"] != x["other_two"]
            or x["won"] + x["lost"] + x["both"] + x["neither"] != x["available_two"]
        ):
            raise ValueError("Unbalanced alternative")
        return {
            "pages": len(self.delta),
            "up": sum(v > 0 for v in self.delta.values()),
            "down": sum(v < 0 for v in self.delta.values()),
            **x,
            "net": self.delta.total(),
        }


@dataclass(slots=True)
class Effects:
    """Collect direct page-level differences without treating overlapping cuts as independent."""

    rival: Panel
    results: dict[str, Comparison] = field(
        default_factory=lambda: {label: Comparison() for label in METHODS}
    )
    contrasts: dict[str, Contrast] = field(
        default_factory=lambda: defaultdict(Contrast)
    )
    copy: dict[str, Counter[int]] = field(default_factory=lambda: defaultdict(Counter))
    literal: int = 0

    def intervene(self, pair: Pair, item: Proposal, scores: dict[str, Result]) -> None:
        """Change only the proposed position and check all matched denominators."""
        claim, label = item.claim, item.label
        for control, where in item.test():
            if control in {"copy", "fixed"}:
                other = scores[control]
            elif where == claim.d:
                other = scores["move"]
            else:
                other = assess(pair, claim._replace(d=where))["move"]
            name = f"{label}_{control}"
            trial = pair.page, scores["available"], scores["move"], other
            self.contrasts[name].add(*trial)
            if where != claim.d:
                self.contrasts[f"{name}_changed"].add(*trial)

    def one(self, pair: Pair, proposals: Iterable[Proposal]) -> None:
        """Score every proposal, regardless of whether either place could be correct."""
        s, t = pair.source, pair.target
        aligned = dict(Align(s).walk(t))
        self.literal += sum(
            n + 2 <= len(t) and s[u : u + 2] == t[n : n + 2] for n, u in aligned.items()
        )
        rival = {}
        for item in proposals:
            label, claim, _ = item
            if item.claim.u != aligned[claim.cut] or claim.page != pair.page:
                raise ValueError("Unaligned question")
            now = assess(pair, claim)
            self.results[label].count(pair.page, now)
            self.copy[label][pair.page] += int(now["move"].two) - int(now["copy"].two)
            if label in {"all2", "rival2"}:
                self.intervene(pair, item, now)
            if label == "rival2":
                rival[(pair.page, claim.cut)] = claim
        self.rival.observe(pair, rival)
        if rival:
            raise ValueError("Unconsumed claims")

    def summary(self) -> dict[str, dict[str, int]]:
        """Maintain the same literal fallback for every unissued, aligned question."""
        out = {}
        for name, result in self.results.items():
            diff = self.copy[name]
            values = result.summarize()
            if values["net_copy"] != diff.total():
                raise ValueError("Control and page totals disagree")
            out[name] = {
                "all_two": self.rival.broad["all"]["two_real"],
                "aligned_two": self.rival.broad["aligned"]["two_real"],
                "literal": self.literal,
                "with_move": self.literal + diff.total(),
                "copy_up": sum(v > 0 for v in diff.values()),
                "copy_down": sum(v < 0 for v in diff.values()),
                **values,
            }
        return out

    def publish(self, folder: Path) -> None:
        """Output only aggregates."""
        folder.mkdir(parents=True, exist_ok=True)
        write(folder / "summary.tsv", self.summary())
        write(
            folder / "controls.tsv", {k: v.export() for k, v in self.contrasts.items()}
        )
        write(
            folder / "rival2_groups.tsv",
            {k: v.summarize() for k, v in self.rival.groups.items()},
        )
        write(
            folder / "rival2_coverage.tsv",
            {k: dict(v) for k, v in self.rival.broad.items()},
        )


def score(
    table: Support, input_rows: Iterable[Pair], reader: Iterable[Proposal]
) -> Effects:
    """Group the verified ledger one page at a time in ordinary article order."""
    effects = Effects(Panel(table))
    ledgers = groupby(reader, key=lambda p: p.claim.page)
    block = next(ledgers, None)
    for pair in input_rows:
        if block is not None and block[0] == pair.page:
            effects.one(pair, block[1])
            block = next(ledgers, None)
        else:
            effects.one(pair, ())
    if block is not None:
        raise ValueError("Surplus proposals")
    return effects


def main() -> None:
    """Compare sealed outputs with the original independent replay before scoring."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--different", action="store_true")
    a = parser.parse_args()
    name = ("different-" if a.different else "") + a.split
    folder = DIR / name
    path = DIR / f"{name}.tsv"
    original = OUT / f"{name}.tsv"
    marks = []
    for file in (original, path, *(DIR / f"{k}.json" for k in (*METHODS, "right"))):
        code = digest(file)
        if (
            code
            != file.with_name(file.name + ".sha256")
            .read_text(encoding="utf-8")
            .split()[0]
        ):
            raise ValueError(f"Changed evidence in {file}")
        marks.append(f"{code}  {file}")
    verify(path, original)
    effects = score(
        load(DIR / "rival2.json"), rows(a.split, different=a.different), read(path)
    )
    effects.publish(folder)
    (folder / "verified.txt").write_text("\n".join(marks) + "\n", encoding="utf-8")
    for label, result in effects.summary().items():
        print(
            name,
            label,
            *(
                result.get(k, 0)
                for k in (
                    "available_two",
                    "move_two",
                    "copy_two",
                    "fixed_two",
                    "net_copy",
                    "net_fixed",
                )
            ),
        )


if __name__ == "__main__":
    main()
