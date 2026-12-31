"""Score the physical reply ledgers with the one-column literal fallback."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.ledger import METHODS
from ai.training.prose.partners.outcomes import Counts, Paired, References
from ai.training.prose.partners.records import LEDGER, MISSING, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel


def proposals(path: Path) -> dict[int, Words]:
    """Reject duplicate or unordered decisions in a compact seven-integer file."""
    out: dict[int, Words] = {}
    last = -1
    for row in LEDGER.iter_unpack(path.read_bytes()):
        if row[0] <= last:
            raise ValueError(f"Wrong order or duplicate in {path}")
        last = row[0]
        out[last] = row[1:]
    return out


class Evaluation:
    """Read already issued changes and compare them on equal sets of openings."""

    def __init__(self, base: Path, split: str) -> None:
        """Collect only ledger changes and the references needed to score them."""
        work = base / "prose" / "partners"
        self.refs = References(base, split)
        self.issued = {
            name: proposals(work / f"{split}.{name}") for name in (*METHODS, "exchange")
        }
        self.counts: dict[tuple[int | str, ...], Counts] = defaultdict(Counts)
        self.pairs: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)

    def replies(self, p: Panel) -> dict[str, Words]:
        """Check the sparse files against the voting and fallback conventions."""
        baseline = p.choice("one")
        result = {"one": baseline}
        for name, data in self.issued.items():
            w = data.pop(p.number, None)
            if name == "exchange":
                if (w is None) != (p.votes["reciprocal"].size == 0):
                    raise ValueError("Missing or extra exchange")
            else:
                candidate = p.choice(METHODS[name])
                active = candidate != MISSING and candidate[0] != baseline[0]
                if w != (candidate if active else None):
                    raise ValueError(f"Inconsistent ledger for {name}")
            result[name] = w if w is not None else baseline
        return result

    def measure(self, t: Case, answers: dict[str, Words], scope: str) -> None:
        """Score ordinary replies and direct comparisons between the variants."""
        for name, w in answers.items():
            self.counts[(scope, name)].add(
                t, w, 0, 24 + 4 * (name == "novel" and w != answers["one"])
            )
            if name != "one":
                self.pairs[(name, "one", scope)].add(t, answers["one"], w)
        self.pairs[("replies", "slot", scope)].add(
            t, answers["slot"], answers["replies"]
        )
        self.pairs[("exchange", "novel", scope)].add(
            t, answers["novel"], answers["exchange"]
        )

    def add(self, p: Panel) -> None:
        """Track every eligible cut and the smaller population that changes."""
        t = self.refs.recover(p)
        answers = self.replies(p)
        self.measure(t, answers, "eligible")
        if t.clear:
            self.measure(t, answers, "clear")
        if p.votes["product_repeated"].size:
            self.measure(t, answers, "aligned_product")
        if p.votes["reciprocal"].size:
            self.measure(t, answers, "double_alignment")
        for name, w in answers.items():
            if w != answers["one"]:
                novel = not self.refs.followers.has(p.x, w[0])
                if novel != (name == "novel"):
                    raise ValueError("Unexpected +1 training exposure")
                self.pairs[(name, "one", "changed")].add(t, answers["one"], w)
                self.counts[("changed", name)].add(t, w, 0, 24 + 4 * novel)

    def save(self, work: Path, split: str) -> None:
        """Store raw counts on the defined rare-word subset."""
        if any(self.issued.values()):
            raise ValueError("Issued replies outside the study")
        write_table(work / f"{split}.issued.tsv", "scope variant", self.counts)
        write_table(
            work / f"{split}.issued-pairs.tsv", "variant control scope", self.pairs
        )


def run(base: Path, split: str) -> None:
    """Check and score compact proposals with unchanged openings retained."""
    results = Evaluation(base, split)
    work = base / "prose" / "partners"
    for p in panels(work, split):
        if p.one.width == 1:
            results.add(p)
    results.save(work, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
