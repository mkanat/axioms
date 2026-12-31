"""Check how much of the choice advantage can be explained by the prompt mix."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import batched

from ai.training.names.run import SOURCES
from ai.training.phrasing.score import Trial, tally
from ai.training.phrasing.selection.score import trials


def expected(groups: list[list[Trial]]) -> Fraction:
    """Compute the exact mean for a fixed number of activations per group."""
    total = Fraction()
    for part in groups:
        total += sum(t.hit("described") for t in part)
        allowed = [t for t in part if t.first("ordered")]
        if allowed:
            active = sum(t.row["active"] == "1" for t in allowed)
            gain = sum(t.hit("ordered") - t.hit("described") for t in allowed)
            total += Fraction(active * gain, len(allowed))
    return total


def by_subject(sample: list[Trial]) -> tuple[int, dict[str, Fraction]]:
    """Permute all four choices at once within family and availability pattern."""
    strata: dict[tuple[str, tuple[bool, ...]], list[tuple[Trial, ...]]] = defaultdict(
        list
    )
    for block in batched(sample, 4):
        if len(block) != 4 or len({x.question.subject for x in block}) != 1:
            raise ValueError("Keep one intact subject in each block")
        available = tuple(bool(t.first("ordered")) for t in block)
        strata[(block[0].question.group, available)].append(block)
    variable = 0
    totals = {key: Fraction() for key in ("right", "pair", "switch", "all")}
    for blocks in strata.values():
        flags = Counter(tuple(t.row["active"] == "1" for t in b) for b in blocks)
        if len(flags) > 1:
            variable += len(blocks)
        for block in blocks:
            for mask, count in flags.items():
                options = []
                for t, use in zip(block, mask, strict=True):
                    choice = t.first("ordered" if use else "described")
                    options.append(Trial(t.question, {**t.row, "pick": choice}))
                stats = tally(options, "pick")
                for key in totals:
                    totals[key] += Fraction(stats[key] * count, len(blocks))
    return variable, totals


def audit(source: str) -> None:
    """Use neither group nor written digits for the rule applied to each prompt."""
    sample = trials(source)
    families: dict[str, list[Trial]] = defaultdict(list)
    wording: dict[tuple[str, int], list[Trial]] = defaultdict(list)
    checks: dict[str, Counter[str]] = defaultdict(Counter)
    for i, t in enumerate(sample):
        family = t.question.group
        families[family].append(t)
        wording[(family, i % 4)].append(t)
        if t.row["active"] != "1":
            continue
        d = t.hit("described")
        s = t.hit("ordered")
        categories = [
            "all",
            "number" if t.row["on"].isdecimal() else "other",
            "same_spelling"
            if t.row["subject"] == t.row["signed_subject"]
            else "different_spelling",
            "tied_names"
            if "|" in t.row["ordered"] + t.row["counterpart"]
            else "unique_names",
        ]
        for key in categories:
            checks[key].update({"n": 1, "gain": s and not d, "loss": d and not s})
    for title, groups in (
        ("uniform", [sample]),
        ("family", list(families.values())),
        ("wording", list(wording.values())),
    ):
        result = expected(groups)
        print(title, result, f"{float(result):.2f}")
    variable, totals = by_subject(sample)
    print("subjects with variable activation", variable)
    print("by subject", {key: f"{float(v):.2f}" for key, v in totals.items()})
    for key, counts in checks.items():
        print(key, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    audit(parser.parse_args().source)
