"""Score new endings and unrestricted six-position continuations separately."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import prompts
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.renew import agree
from ai.training.name_endings.slots import METHODS
from ai.training.name_endings.successor import references

if TYPE_CHECKING:
    from ai.training.name_endings.gaps import Span


ALL = (*METHODS, "resume", "reverse")


def compare(name: Span, row: str) -> dict[str, Span]:
    """Use the pooled next position and switch to the spelling if it agrees."""
    options = dict(
        zip(
            METHODS,
            (tuple(map(int, s.split())) for s in row.rstrip("\n").split("\t")),
            strict=True,
        )
    )
    pool = options["pool"]
    whole = options["any"]
    shared = (
        agree(name, options["raw"])
        and min(len(pool), len(whole)) >= len(name)
        and pool[: len(name)] == whole[: len(name)]
    )
    options["resume"] = whole if shared else pool
    options["reverse"] = pool if shared else whole
    return options


class Reuse:
    """Check whole sequences against training independently of their source rows."""

    def __init__(self, index: Index) -> None:
        """Share membership results across all comparisons."""
        self.index = index
        self.seen: dict[Span, bool] = {}
        self.totals: dict[str, Counter[str]] = defaultdict(Counter)

    def fresh(self, span: Span) -> bool:
        """Count unobserved sequences before End only."""
        if span[-1] == 0:
            return False
        if span not in self.seen:
            self.seen[span] = not self.index.contains(span)
        return self.seen[span]

    def update(
        self, name: Span, truth: Span, output: dict[str, Span], *, six: bool, word: bool
    ) -> None:
        """Score at a fixed horizon or through the name and one next Mass."""
        label = "six" if six else "through"
        target = (name[0], *truth)
        fresh = self.fresh(target)
        suffix = self.fresh(truth)
        tables = [label]
        if fresh:
            tables.append(label + "_new")
            if suffix:
                tables.append(label + "_suffix_new")
            if word:
                tables.append(label + "_new_word")
        if not six and name == target[:-1]:
            tables.append("correct")
            if fresh:
                tables.append("correct_new")
        for tag in tables:
            self.totals[tag]["n"] += 1
        if "resume" in output:
            base = output["any"][: len(truth)]
            selected = output["resume"][: len(truth)]
            pairs = self.totals["compare_" + label]
            pairs["changed"] += selected != base
            pairs["added"] += selected == truth and base != truth
            pairs["lost"] += base == truth and selected != truth
            pairs["agree"] += (
                agree(name, output["raw"])
                and output["pool"][: len(name)] == output["any"][: len(name)]
            )
        for method, words in output.items():
            answer = words[: len(truth)]
            hit = answer == truth
            for tag in tables:
                self.totals[tag][method] += hit
            if six and len(answer) == MAX_SIZE and self.fresh((name[0], *answer)):
                self.totals["novel_head_outputs"][method] += 1
                self.totals["novel_suffix_outputs"][method] += self.fresh(answer)

    def report(self) -> None:
        """Include both missed opportunities and the count of unsupported proposals."""
        print("group n", *ALL)
        for label, counts in sorted(self.totals.items()):
            if label.startswith("compare_"):
                print(label, dict(counts))
                continue
            print(label, counts.get("n", "-"), *(counts[m] for m in ALL))


def assess(index: Index, split: str, cap: int) -> None:
    """Score all open prose prefixes using the same test article IDs as before."""
    path = OUT / f"{split}-{cap}.slots"
    print("Predictions", sha256(path.read_bytes()).hexdigest())
    report = Reuse(index)
    with path.open(encoding="utf-8") as stream:
        for row, (name, _), key in zip(
            stream, prompts(index, split, cap), references(index, split), strict=True
        ):
            if key.group != "mention":
                continue
            output = compare(name, row)
            if len(key.title) > 1:
                report.update(
                    name,
                    key.following[: len(key.title)],
                    output,
                    six=False,
                    word=key.kind == "word",
                )
            if len(key.following) >= MAX_SIZE:
                report.update(
                    name,
                    key.following[:MAX_SIZE],
                    output,
                    six=True,
                    word=key.sixth_word,
                )
    report.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    assess(Index(SOURCE / "index"), args.split, args.limit)
