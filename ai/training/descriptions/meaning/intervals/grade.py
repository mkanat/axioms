"""Measure issued two-ended phrases, with no claim about paragraph Start or End."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import zip_longest
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.intervals.choose import POLICIES
from ai.training.descriptions.meaning.intervals.learn import folder
from ai.training.descriptions.meaning.intervals.phrase import Phrase, starts
from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import DATA, WORK
from ai.training.descriptions.meaning.write.breadth import Coverage
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import source
from ai.training.descriptions.meaning.write.score import lines, text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.lineage.history import Details
    from ai.training.descriptions.meaning.write.effects import Trace
    from ai.training.descriptions.meaning.write.score import Row, Table, Words


class Known(NamedTuple):
    """Facts about the earlier texts, outside the issuing decisions."""

    history: Details
    prior: dict[str, int]
    unknown: set[str]

    def groups(self, row: Trace) -> Iterator[str]:
        """Keep intervals requiring distinct prior information separate."""
        role = self.history[(row["x"], row["y"])]
        yield "all"
        yield "width_" + str(len(row["gap"].split()))
        yield "common_first" if int(row["dx"]) > 0 else "changed_first"
        if row["seen"] == "0":
            yield "new_origin"
        if row["k"] in self.unknown:
            yield "unknown"
        if not self.prior[" ".join(Phrase.read(row).full)]:
            yield "new_phrase"
        if role.strict:
            yield "strict"
        if role.first > 1:
            yield "later"
        if not role.number("literal"):
            yield "no_literal"


def count_earlier(root: Path, *, pilot: bool, reuse: bool) -> Known:
    """Collect full-word exposure to each primary phrase after issue."""
    bank = source(pilot=pilot)
    phrases = set()
    names = set()
    for row in records(root / "varied.tsv"):
        if row["status"] == "issue":
            names.add(row["k"])
            phrases.add(" ".join(Phrase.read(row).full))
    if not reuse:
        (root / "phrases").write_text(
            "".join(s + "\n" for s in sorted(phrases)), encoding="utf-8"
        )
        (WORK / "intervals").mkdir(exist_ok=True)
        run(
            build("intervals/seen"),
            bank,
            root / "phrases",
            root / "seen.tsv",
            *(["pilot"] if pilot else []),
        )
    prior = {row["phrase"]: int(row["articles"]) for row in records(root / "seen.tsv")}
    if prior.keys() != phrases:
        raise ValueError("Bad phrase exposures")
    with (bank / "words").open(encoding="utf-8") as f:
        names.difference_update(line.rstrip("\n") for line in f)
    return Known(read_history(bank), prior, names)


def pool(root: Path) -> dict[int, Counter[Words]]:
    """Reconstruct the other role votes without seeing any prose."""
    votes: dict[int, Counter[Words]] = defaultdict(Counter)
    for row in records(root / "other.tsv"):
        votes[int(row["page"])][tuple(row["gap"].split())] += int(row["votes"])
    return votes


class Comparison(NamedTuple):
    """Possible matches from changing only the intervening words."""

    correct: bool
    n: int
    wins: int

    @classmethod
    def score(cls, phrase: Phrase, p: Words, options: Counter[Words]) -> Comparison:
        """Find all true intervals with the proposed ordered ends."""
        n = len(phrase.gap)
        right = set(starts(p, phrase.right))
        correct = {
            p[j : j + n]
            for i in starts(p, phrase.left)
            if (j := i + len(phrase.left)) + n in right
        }
        rivals = {k: v for k, v in options.items() if k != phrase.gap}
        if any(len(k) != n for k in rivals):
            raise ValueError("Unmatched rival length")
        return cls(
            phrase.gap in correct,
            sum(rivals.values()),
            sum(rivals.get(k, 0) for k in correct),
        )


class Release(NamedTuple):
    """Fresh prompts after all interval responses are fixed."""

    prose: dict[int, Words]
    active: set[int]

    @classmethod
    def load(cls, split: str, *, pilot: bool) -> Release:
        """Read prose and descriptions in strict ordinal order."""
        p = lines(DATA / (split + ".first.txt"))
        d = lines(DATA / (split + ".clean.txt"))
        prose = {}
        active = set()
        for i, (first, short) in enumerate(zip(p, d, strict=True)):
            if pilot and i % 10 != 9:
                continue
            prose[i] = first
            if first and short:
                active.add(i)
        return cls(prose, active)

    def read(self, root: Path, method: str) -> tuple[Counter[str], dict[int, Trace]]:
        """Every supplied row must have exactly one response."""
        coverage: Counter[str] = Counter()
        output = {}
        for i, row in zip_longest(self.prose, records(root / (method + ".tsv"))):
            if row is None or i is None or i != int(row["page"]):
                raise ValueError("Bad request order")
            coverage[row["status"]] += 1
            if row["status"] == "issue" and i in self.active:
                output[i] = row
        return coverage, output


def metrics(c: Counter[str]) -> Row:
    """Show integer outcomes, including zeros and conditional completion counts."""
    return {
        name: c[name]
        for name in (
            "issued",
            "left",
            "right",
            "both",
            "order",
            "distance",
            "complete",
            "first_next",
            "first_gap",
            "first_exact",
        )
    }


def compare_origins(
    issued: dict[int, Trace], ref: Release, known: Known, root: Path
) -> None:
    """Compare the selected partnership with local controls and exchanged gaps."""
    groups: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    neutral: dict[str, list[Comparison]] = defaultdict(list)
    alternatives = pool(root)
    coverage = Coverage.ranked((row["x"], row["y"]) for row in issued.values())
    roles: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for i, row in issued.items():
        scopes = list(known.groups(row))
        key = row["x"], row["y"]
        scopes.extend(coverage.groups(key, Phrase.read(row).full))
        for variant in ("issued", "same_k", "literal", "closed", "reverse"):
            scores = Phrase.read(row, variant).score(ref.prose[i])
            if variant == "issued":
                roles[key].update(scores)
            for scope in scopes:
                groups[(scope, variant)].update(scores)
        other = Comparison.score(Phrase.read(row), ref.prose[i], alternatives[i])
        if other.n:
            for scope in scopes:
                neutral[scope].append(other)
    totals: Table = [
        {"scope": label, "variant": name, **metrics(c)}
        for (label, name), c in sorted(groups.items())
    ]
    text_table(root / "controls.tsv", totals)
    by_role: Table = [
        {"x": x, "y": y, **metrics(roles[(x, y)])} for x, y in coverage.top
    ]
    text_table(root / "by_role.tsv", by_role)
    gaps: Table = [
        {
            "scope": label,
            "matched": len(tests),
            "correct": sum(t.correct for t in tests),
            "expected": f"{fsum(t.wins / t.n for t in tests):.6f}",
            "alternative_votes": sum(t.n for t in tests),
        }
        for label, tests in sorted(neutral.items())
    ]
    text_table(root / "gaps.tsv", gaps)


def summary(ref: Release, root: Path, known: Known) -> None:
    """Keep all-method results apart from comparisons on the exact same questions."""
    totals: Table = []
    comparisons: Table = []
    primary = ref.read(root, "varied")[1]
    answers = {i: Phrase.read(row).score(ref.prose[i]) for i, row in primary.items()}
    for name in POLICIES:
        statuses, issued = ref.read(root, name)
        total: Counter[str] = Counter()
        cases: Counter[str] = Counter()
        for page, row in issued.items():
            scores = Phrase.read(row).score(ref.prose[page])
            total.update(scores)
            if page in answers:
                cases["both"] += 1
                cases["gain"] += answers[page]["complete"] and not scores["complete"]
                cases["loss"] += scores["complete"] and not answers[page]["complete"]
                cases["tie_right"] += scores["complete"] and answers[page]["complete"]
            else:
                cases["other_only"] += scores["complete"]
        totals.append(
            {
                "method": name,
                "questions": len(ref.prose),
                "paired": len(ref.active),
                "missing": statuses["missing"],
                "no_site": statuses["no_site"],
                "unsupported": statuses["unsupported"],
                "all_issued": statuses["issue"],
                **metrics(total),
            }
        )
        comparisons.append(
            {
                "other": name,
                "shared": cases["both"],
                "primary_gain": cases["gain"],
                "primary_loss": cases["loss"],
                "both_right": cases["tie_right"],
                "primary_only_right": sum(
                    answers[p]["complete"] for p in answers.keys() - issued.keys()
                ),
                "other_only_right": cases["other_only"],
            }
        )
    text_table(root / "totals.tsv", totals)
    text_table(root / "paired.tsv", comparisons)
    compare_origins(primary, ref, known, root)


def main() -> None:
    """Score the independent interval study after the corresponding release."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        raise ValueError("No pilot on test")
    root = folder(pilot=args.pilot) / args.split
    known = count_earlier(root, pilot=args.pilot, reuse=args.reuse)
    summary(Release.load(args.split, pilot=args.pilot), root, known)


if __name__ == "__main__":
    main()
