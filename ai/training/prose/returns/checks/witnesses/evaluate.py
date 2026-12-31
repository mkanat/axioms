"""Compare sites, articles and distinct Y spellings on the identical final replies."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.returns.checks.measure import Corpus, Paired
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.witnesses.confirm import (
    EVIDENCE,
    GROUPS,
    ORDERS,
    Numbers,
    active,
    target,
)

if TYPE_CHECKING:
    from ai.training.prose.returns.checks.direct import Words
    from ai.training.prose.returns.checks.measure import Reference
    from ai.training.prose.returns.checks.witnesses.confirm import Choice

LEVELS = ("first", "sites", "pages", "different", "both")
RULES = (
    *(g + "_" + condition for g in GROUPS for condition in LEVELS),
    "written_marked_pages",
    "written_named_both",
    "written_any_both",
)
COMPARISONS = (
    *(("literal", mode) for mode in RULES),
    ("position_sites", "position_pages"),
    ("position_pages", "position_both"),
    ("position_different", "position_both"),
    ("position_both", "mass_both"),
    ("mass_both", "written_both"),
    ("position_both", "written_both"),
    ("written_pages", "written_marked_pages"),
    ("written_marked_pages", "written_both"),
    ("written_both", "written_named_both"),
    ("written_both", "written_any_both"),
)
HEADER = [
    "data",
    "split",
    "voice",
    "openings",
    "six",
    "before",
    "after",
    "allowed",
    "allowed6",
    "changed1",
    "gained1",
    "lost1",
    "changed6",
    "gained6",
    "lost6",
    "clear+",
    "clear-",
    "new+",
    "new-",
    "first6",
    "first+",
    "first-",
    "pages+",
    "pages-",
]


def permissions(group: str, v: Choice, n: Numbers) -> dict[str, bool]:
    """Decide all eligibility conditions from supporter counts alone."""
    first = bool(v.flags & 1)
    allow = {
        group + "_first": first,
        group + "_sites": first and n.sites > 1,
        group + "_pages": first and n.pages > 1,
        group + "_different": first and n.marked_y > 1,
        group + "_both": first and n.marked_y > 1 and n.marked_pages > 1,
    }
    if group == "written":
        allow["written_marked_pages"] = first and n.marked_pages > 1
        allow["written_named_both"] = (
            first and n.nominated_pages > 1 and n.nominated_y > 1
        )
        allow["written_any_both"] = n.marked_pages > 1 and n.marked_y > 1
    return allow


class Report:
    """Track all paired changes and how many proposals cleared each condition."""

    def __init__(self) -> None:
        """Initialize one comparison per prespecified pair."""
        self.allowed: Counter[str] = Counter()
        self.sixes: Counter[str] = Counter()
        self.pairs = {k: Paired() for k in COMPARISONS}

    def record(
        self, plain: Words, choices: tuple[Choice, ...], stats: Words, r: Reference
    ) -> None:
        """Apply each rule to an opening and count only actual changes."""
        answers = {"literal": plain}
        full = len(r.truth) == 6 and r.truth[-1] != 0
        for j, group in enumerate(GROUPS):
            n = Numbers._make(stats[8 * j : 8 * j + 8])
            vote = choices[j]
            if bool(vote.flags & 2) != bool(n.marked) or n.sites not in {0, vote.count}:
                raise ValueError(("Different support", vote, n))
            for key, active_rule in permissions(group, vote, n).items():
                answers[key] = vote.actual if active_rule else plain
                if active_rule:
                    self.allowed[key] += 1
                    self.sixes[key] += full
        for (a, b), score in self.pairs.items():
            score.add(r, answers[a], answers[b])

    def show(self, data: str, split: str, voice: str, corpus: Corpus) -> None:
        """Write one tab-separated row per contrast."""
        for (a, b), score in self.pairs.items():
            print(
                data,
                split,
                voice,
                len(corpus.seen),
                corpus.n6,
                a,
                b,
                self.allowed[b],
                self.sixes[b],
                *score.counts(),
                sep="\t",
            )


def measure(data: str, split: str) -> None:
    """Score the fixed eligibility checks after completing the support pass."""
    corpus = Corpus(BASES[data], split)
    reports = [Report(), Report()]
    records = EVIDENCE.iter_unpack(mapped(target(data, split, "counts")))
    for (row, choices), counts in zip(active(data, split), records, strict=True):
        if counts[0] != row[0]:
            raise ValueError(("Misaligned opening", counts[0], row[0]))
        r = corpus.ref(row[0])
        reports[0].record(row[4:10], choices[:3], counts[1:25], r)
        reports[1].record(row[64:70], choices[3:], counts[25:], r)
    print(*HEADER, sep="\t")
    for report, voice in zip(reports, ORDERS, strict=True):
        report.show(data, split, voice, corpus)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    if args.data != "full" and args.split == "test":
        parser.error("The pilot and introductions use development only")
    measure(args.data, args.split)
