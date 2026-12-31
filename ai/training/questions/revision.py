"""Evaluate movement across longer Collections on additional, disjoint examples."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, override

from ai.training.questions.challenge import Challenge
from ai.training.questions.interior import Extension, Interior, locations
from ai.training.questions.panel import WORK, evaluate, pool
from ai.training.questions.study import authored, predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words

SIZES = {"unfamiliar": 80, "familiar": 80, "joined": 160, "reverse": 160}
EXTENSIONS = (
    "pooled",
    "letters",
    "earliest",
    "last",
    "right",
    "edges",
    "inside",
    "limited",
)


class Revision(Challenge):
    """Apply the new passes after the original checks."""

    def __init__(self) -> None:
        """Build position witnesses on the training statements only."""
        super().__init__()
        self.signs = Interior(self.checked)
        self.revisions = {
            name: Extension(self.checked, self.signs, name) for name in EXTENSIONS
        }

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Apply the same proposals to every request, regardless of origin."""
        return {
            "joint": self.first.rewrite(words),
            "again": self.again.rewrite(words),
            "checked": self.checked.rewrite(words),
            **{k: v.rewrite(words) for k, v in self.revisions.items()},
        }

    def label(self, row: Item) -> str:
        """Identify four interventions before seeing any references."""
        words = tuple(t.casefold() for t in row.text[:-1])
        if row.text[-1] == "?":
            if (
                words[0] in self.book.mobile
                and words[0] != self.book.add
                and words[1:2] not in self.book.openings
            ):
                return "reverse"
        elif self.signs.nested(words, locations(words, self.book.mobile)):
            return "familiar" if words[:1] in self.book.openings else "unfamiliar"
        elif self.checked.joined(words[0], words[1]):
            return "joined"
        return ""

    def sample(self) -> list[Item]:
        """Skip both previously used sets of components in the original ID ranking."""
        old = set()
        for name in ("test", "challenge"):
            with (WORK / f"full-{name}.tsv").open(encoding="utf-8") as file:
                next(file)
                old.update(line.split("\t")[3] for line in file)
        chosen: dict[str, list[Item]] = defaultdict(list)
        for ranked in pool("test").values():
            for q in ranked:
                if q.group not in old:
                    chosen[self.label(q)].append(q)
        result = []
        for label, n in SIZES.items():
            print(label, n, "of", len(chosen[label]))
            if len(chosen[label]) < n:
                raise ValueError(f"Insufficient {label} examples")
            result.extend(chosen[label][:n])
        return result


def review(*, collect: bool) -> None:
    """Write both prediction sets before collecting the blind comparisons."""
    methods = Revision()
    items = methods.sample()
    if not collect:
        predict(items, methods, WORK / "full-revision.tsv")
        predict(list(authored("series")), methods, WORK / "full-series.tsv")
    evaluate("revision", items, collect=collect)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    review(collect=parser.parse_args().collect)
