"""Compare training rankings at equal numbers of new spaces in a given panel."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.unspaced_rewrite import edge_books, edges
from ai.training.unspaced_rewrite.cuts import edges as limits
from ai.training.unspaced_rewrite.edge_scores import Effect
from ai.training.unspaced_rewrite.learn import Source

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions


def ranks(counts: edges.Evidence, word: str, at: int) -> dict[str, Fraction]:
    """Rank lower values first. Every ordering uses only training observations."""
    total, same, opposite = counts.compare(word, at)
    left, right = word[:at], word[at:]
    n = counts.whole[word]
    return {
        "uniform": Fraction(0),
        "frequent": Fraction(-total),
        "relative": Fraction(n, total),
        "left": Fraction(counts.start[left] - n, counts.whole[left]),
        "right": Fraction(counts.end[right] - n, counts.whole[right]),
        "right.start": Fraction(
            counts.start[right] - n * int(word.startswith(right)), counts.whole[right]
        ),
        "right.frequent": Fraction(-counts.whole[right]),
        "right.relative": Fraction(n, counts.whole[right]),
        "opposite": Fraction(opposite, total),
        "pooled": Fraction(same + opposite, 2 * total),
        "same": Fraction(same, total),
    }


def select(values: dict[Fraction, Effect], limit: int) -> tuple[Fraction, Fraction]:
    """Return expected net word gains and correct cuts under uniform ties."""
    net = right = Fraction(0)
    if limit < 0:
        raise ValueError("Negative quota")
    for _, group in sorted(values.items()):
        if group.gaps <= 0:
            raise ValueError("No occurrences")
        if limit <= 0:
            break
        share = Fraction(min(limit, group.gaps), group.gaps)
        net += share * group.hits
        right += share * group.correct
        limit -= group.gaps
    if limit > 0:
        raise ValueError("Too few opportunities for this quota")
    return net, right


class Panel(NamedTuple):
    """Enough statistics to change only which divisions are kept."""

    hits: int
    size: int
    changes: dict[str, Effect]

    @classmethod
    def measure(cls, part: str, split: str, cuts: Divisions) -> Panel:
        """One possible additional space per initially inferred unit."""
        candidates = Source("inferred", part).rows(split)
        answers = Source("given", part).rows(split)
        hits = size = 0
        changes: dict[str, Effect] = defaultdict(Effect)
        for units, reference in zip(candidates, answers, strict=True):
            if "".join(units) != "".join(reference):
                raise ValueError("Row shifted")
            bounds = limits(reference)
            marks = set(bounds)
            spans = set(pairwise(bounds))
            size += len(reference) + len(units)
            for word, (i, j) in zip(units, pairwise(limits(units)), strict=True):
                before = int((i, j) in spans)
                hits += before
                if word in cuts:
                    k = i + cuts[word]
                    net = int((i, k) in spans) + int((k, j) in spans) - before
                    change = Effect(net, 1, int(k in marks))
                    changes[word] = changes[word].plus(change)
        return cls(hits, size, changes)

    def compare(
        self, evidence: edges.Evidence, cuts: Divisions, kept: Divisions
    ) -> None:
        """Let the frozen Same rule fix the quota for all other comparisons."""
        groups: dict[str, dict[Fraction, Effect]] = {}
        original = Effect()
        for word, effect in self.changes.items():
            if word in kept:
                original = original.plus(effect)
            for name, rank in ranks(evidence, word, cuts[word]).items():
                bins = groups.setdefault(name, defaultdict(Effect))
                bins[rank] = bins[rank].plus(effect)
        print("Budget", original.gaps)
        print("Rank correct-gaps net-correct-words word-F1")
        for name, values in groups.items():
            net, right = select(values, original.gaps)
            if name == "same" and (net, right) != (original.hits, original.correct):
                raise ValueError("Ranked comparison failed to recover frozen cuts")
            score = 200 * (self.hits + net) / (self.size + original.gaps)
            print(
                name, f"{float(right):.2f}", f"{float(net):.2f}", f"{float(score):.6f}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("--trace", nargs="*", default=[])
    args = parser.parse_args()
    dataset = edge_books.PART if args.books else edges.PART
    rules = edge_books.read() if args.books else edges.read()
    train = Source("inferred", dataset).rows("train")
    counted = edges.Evidence.observe(Counter(x for row in train for x in row))
    for group in ("dev", "test"):
        print(dataset, group)
        panel = Panel.measure(dataset, group, rules["mass.all"])
        panel.compare(counted, rules["mass.all"], rules["mass.same"])
        for word in args.trace:
            at = rules["mass.all"][word]
            whole_count, nested, _ = counted.compare(word, at)
            print(
                word[:at],
                word[at:],
                "whole",
                whole_count,
                "nested",
                nested,
                "right ratio",
                ranks(counted, word, at)["right"],
                panel.changes.get(word, Effect()),
            )
