"""Summarize all donor ballots and controls after every opening has been answered."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING, Protocol

from ai.training.completion.index import ROOT
from ai.training.prose.partners.outcomes import Counts, Paired, References
from ai.training.prose.partners.records import DIRECT, MISSING, panels, rules

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel


# Comparisons use only openings on which both rules answered. An explicit
# fallback after "/" keeps the trial's full support even if the control has no
# surviving donor. Controls without a fallback show the common support.
COMPARISONS = {
    "pool": "any one three/one",
    "across": "pool first_k amount_k mirror/pool split/pool hide/pool one",
    "even_across": "even_pool",
    "odd_across": "odd_pool",
    "even_repeated": "even_pool",
    "odd_repeated": "odd_pool",
    "even_product_repeated": "even_product one",
    "odd_product_repeated": "odd_product one",
    "even_reciprocal": "even_admitted_twice",
    "odd_reciprocal": "odd_admitted_twice",
    "repeated": (
        "pool first_twice amount_twice twice_mirror/pool twice_split/pool "
        "twice_hide/pool twice_mirror twice_split across one"
    ),
    "letters": "pool across",
    "shared": "pool",
    "moving": "pool",
    "top": "pool across",
    "second": "pool reverse_second/pool",
    "second_other": "second",
    "new_second": "new",
    "new_across": "new",
    "new_repeated": "new new_across",
    "follow": "admitted follow_mirror/admitted",
    "admitted_twice": "admitted",
    "reciprocal": (
        "new admitted admitted_twice follow pair_first pair_common "
        "reciprocal_mirror/admitted_twice reciprocal_mirror pool one"
    ),
    "role_known": "pool known one",
    "repeated_known": "pool known role_known one",
    "preferred": "one",
    "preferred_repeated": "preferred one",
    "product": "pool known popular one",
    "product_repeated": (
        "pool known repeated_known popular product one product_mirror/product "
        "product_split/product product_hide/product product_mirror product_split "
        "product_hide product_first product_amount"
    ),
}
DETAILS = {
    ("repeated", "pool"),
    ("product", "one"),
    ("product_repeated", "product"),
    ("product_repeated", "one"),
    ("reciprocal", "admitted_twice"),
    ("reciprocal", "pair_common"),
}
SYMMETRIC = (
    ("pool", "across", "split"),
    ("pool", "across", "mirror"),
    ("pool", "repeated", "twice_split"),
    ("pool", "repeated", "twice_mirror"),
    ("pool", "repeated", "twice_hide"),
    ("product", "product_repeated", "product_split"),
    ("product", "product_repeated", "product_mirror"),
    ("product", "product_repeated", "product_hide"),
    ("admitted", "follow", "follow_mirror"),
    ("admitted_twice", "reciprocal", "reciprocal_mirror"),
    ("pool", "second", "reverse_second"),
)
CATEGORIES = ("4-15", "16-63", "64-255", "256-1023", "1024-4095")


def details(p: Panel, t: Case, rule: str, bit: int) -> Iterator[str]:
    """Name sensitivity checks, including subsets only visible after writing."""
    if t.clear:
        yield "clear"
    if t.new:
        yield "new_after_x"
    if t.letters:
        yield "letters"
    if p.alternatives > 1:
        yield "pool_alternatives"
    if (
        len(
            {
                d.words[0]
                for d, mask in zip(p.donors, p.members, strict=True)
                if bit & mask
            }
        )
        > 1
    ):
        yield "trial_alternatives"
    if p.one.flags & 4:
        yield "direct_tie"
    if p.width >= 5:
        yield "width_5_up"
    yield CATEGORIES[(t.frequency.bit_length() - 3) // 2]
    sites = p.votes[rule]
    if sites.pages >= 2:
        yield "pages_2_up"
    if sites.forms >= 2:
        yield "forms_2_up"
    if not sites.flags & 4:
        yield "untied"
    if sites.pages >= 2 and not sites.flags & 4:
        yield "untied_2_pages"


class Report(Protocol):
    """A stable set of integer counts for one output row."""

    def columns(self) -> dict[str, int]:
        """Return column names and raw counts in publication order."""
        ...


def write_table[K: tuple[int | str, ...], T: Report](
    path: Path, fields: str, rows: dict[K, T]
) -> None:
    """Write stable names and counts without rounded percentages."""
    with path.open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        if rows:
            writer.writerow([*fields.split(), *next(iter(rows.values())).columns()])
        for key, value in sorted(rows.items()):
            writer.writerow([*key, *value.columns().values()])


class Results:
    """Aggregate matched comparisons and stand-alone measurements separately."""

    def __init__(self, work: Path, reference: References) -> None:
        """Record the on-disk order of membership bits once."""
        self.references = reference
        self.bits = {name: 1 << i for i, name in enumerate(rules(work))}
        self.counts: dict[tuple[int | str, ...], Counts] = defaultdict(Counts)
        self.pairs: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)
        self.symmetric: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)
        self.trials = {
            rule: [(label, *label.partition("/")[::2]) for label in controls.split()]
            for rule, controls in COMPARISONS.items()
        }

    def measures(self, p: Panel, t: Case, *, whole: bool) -> dict[str, Words]:
        """Count available targets, votes and replies on each rule's own support."""
        result: dict[str, Words] = {}
        mode = "whole" if whole else "column"
        mask = 1 if whole else 4
        for name in (*DIRECT, *self.bits):
            w = p.choice(name, whole=whole)
            result[name] = w
            if w == MISSING:
                continue
            if name in DIRECT:
                original = p.one if name == "one" else p.three
                flags = int(bool(original.flags & mask)) | 8
            else:
                vote = p.votes[name]
                flags = int(bool(vote.flags & mask))
                flags |= 8 if whole else 2 * int(vote.forms > 1)
                i = vote.whole if whole else vote.column
                new = (
                    not self.references.followers.has(p.x, w[0])
                    if name == "any"
                    else bool(p.members[i - 1] & self.bits["new"])
                )
                flags |= 4 * int(new)
            self.counts[(p.one.width, mode, name)].add(
                t, w, self.bits.get(name, 0), flags
            )
        return result

    def common(self, level: int, t: Case, choices: dict[str, Words]) -> None:
        """Give disruption and alignment the same fallback on every base opening."""
        for base, name, control in SYMMETRIC:
            fallback = choices[base]
            if fallback == MISSING:
                continue
            a, b = choices[name], choices[control]
            code = 2 * int(a != MISSING) + int(b != MISSING)
            trial = fallback if a == MISSING else a
            old = fallback if b == MISSING else b
            state = ("neither", "control_only", "trial_only", "both")[code]
            for scope in ("all", state):
                self.symmetric[(level, base, name, control, scope)].add(t, old, trial)

    def add(self, p: Panel) -> None:
        """Match trials to controls at the same cuts, then assess subgroups."""
        t = self.references.recover(p)
        self.measures(p, t, whole=True)
        choices = self.measures(p, t, whole=False)
        level = p.one.width
        self.common(level, t, choices)
        for rule, controls in self.trials.items():
            trial = choices[rule]
            if trial == MISSING:
                continue
            for label, control, fallback in controls:
                old = choices[control]
                if old == MISSING:
                    if not fallback:
                        continue
                    old = choices[fallback]
                self.pairs[(level, rule, label, "all")].add(t, old, trial)
                if (rule, label) in DETAILS:
                    for name in details(p, t, rule, self.bits[rule]):
                        self.pairs[(level, rule, label, name)].add(t, old, trial)

    def save(self, work: Path, split: str, cap: int) -> None:
        """Keep enough counts to repeat the reported contrasts."""
        suffix = "" if cap == 32 else f".{cap}"
        write_table(
            work / f"{split}.ballots{suffix}.tsv", "ending mode rule", self.counts
        )
        write_table(
            work / f"{split}.symmetric{suffix}.tsv",
            "ending base rule control scope",
            self.symmetric,
        )
        write_table(
            work / f"{split}.pairs{suffix}.tsv",
            "ending rule control scope",
            self.pairs,
        )


def run(base: Path, split: str, cap: int = 32) -> None:
    """Score the finished ballots of one sample size."""
    work = base / "prose" / "partners"
    results = Results(work, References(base, split))
    for i, p in enumerate(panels(work, split, cap), start=1):
        results.add(p)
        if i % 50_000 == 0:
            print(i, "openings scored", flush=True)
    results.save(work, split, cap)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cap", type=int, default=32)
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, args.cap)
