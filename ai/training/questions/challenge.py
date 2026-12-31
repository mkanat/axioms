"""Examine disagreements between the first and second passes on fresh components."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, override

from ai.training.questions.panel import SIZES, WORK, evaluate, pool
from ai.training.questions.run import Transfer
from ai.training.questions.study import Compare, predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words
    from ai.training.questions.run import Edit

SAMPLE = {"ask": 320, "tell": 160}


class Challenge(Compare):
    """Fix a supplemental safeguard based on the observed spelling conflicts."""

    def __init__(self, variant: str = "full") -> None:
        """Require shared first letters and no conflict with a known letter change."""
        super().__init__(variant)
        self.checked = Transfer(self.book, extra="again")
        self.check(self.checked.match, self.first.match)
        self.check(self.checked.inverse, self.first.inverse)

    def check[K](self, changes: dict[K, Edit], original: dict[K, Edit]) -> None:
        """Discard new keys violating the extra criteria."""
        for key, edit in list(changes.items()):
            if key in original:
                continue
            deletion = self.first.shorten(edit.x)
            if edit.x[0] != edit.y[0] or deletion not in {None, edit}:
                del changes[key]

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Compare the original controls and the extra check."""
        result = super().outputs(words)
        result["checked"] = self.checked.rewrite(words)
        return result


def sample(compare: Compare) -> list[Item]:
    """Take the first disagreements by the original ID ranking, skipping the test panel."""
    result = []
    for direction, ranked in pool("test").items():
        unseen = ranked[SIZES["test"] :]
        disagree = [
            q
            for q in unseen
            if compare.first.rewrite(q.text) != compare.again.rewrite(q.text)
        ]
        print(direction, len(disagree), "of", len(unseen), "eligible rows remaining")
        result.extend(disagree[: SAMPLE[direction]])
    if len(result) != sum(SAMPLE.values()):
        raise ValueError("Insufficient rows for supplemental evaluation")
    return result


def review(*, collect: bool) -> None:
    """Write or collect the two independent references for each example."""
    compare = Challenge()
    items = sample(compare)
    if not collect:
        predict(items, compare, WORK / "full-challenge.tsv")
    evaluate("challenge", items, collect=collect)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    review(collect=parser.parse_args().collect)
