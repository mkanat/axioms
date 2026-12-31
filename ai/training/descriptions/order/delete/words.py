"""Separate a novel omitted Mass from familiar spellings in a novel combination."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.score import HEADER, Group, cases
from ai.training.descriptions.order.delete.write import STUDIES
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.write import data, teaching

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.descriptions.order.delete.score import Case
    from ai.training.descriptions.order.prepare import Order


def unknown(labels: Path, sources: Iterable[Path]) -> set[str]:
    """Test exact token membership in projected training rows, at all lengths."""
    with labels.open(encoding="utf-8") as stream:
        novel = {line.split("\t")[1] for line in stream}
    for path in sources:
        with path.open(encoding="utf-8") as rows:
            for row in rows:
                novel.difference_update(row.split("\t", 1)[0].split())
    return novel


class Screens:
    """Select pages in original order, keeping first uses independently."""

    def __init__(self, novel: set[str]) -> None:
        """Track each new answer and each supplied multiset independently."""
        self.novel = novel
        self.words: set[str] = set()
        self.given: set[Order] = set()

    def count(self, x: Case) -> Iterator[str]:
        """Exclude repeated target spellings only for this added analysis."""
        if len(x.prior.bag) != len(set(x.prior.bag)):
            return
        yield "distinct"
        alpha = all(token.isalpha() for token in x.prior.bag)
        if alpha:
            yield "all_letters"
        if x.word.isalpha():
            yield "hidden_letters"
        if x.word not in self.novel:
            yield "familiar"
            if not x.prior.seen:
                yield "familiar_new_bag"
            return
        if x.prior.seen or (
            not x.local and any(x.success(key) for key in x.given.choices)
        ):
            raise ValueError("Unexpected source for an unknown spelling")
        yield "unseen"
        if x.word not in self.words:
            self.words.add(x.word)
            yield "unseen_first_spelling"
        if x.given.known not in self.given:
            self.given.add(x.given.known)
            yield "unseen_first_remainder"
        yield "unseen_in" if x.local else "unseen_missing"
        if x.word.isalpha():
            yield "unseen_letters"
            if x.local:
                yield "unseen_letters_in"
        if alpha:
            yield "unseen_all_letters"
            if x.local:
                yield "unseen_all_letters_in"


def measure(study: str, folder: Path = DIRECTORY, original: Path = WORK) -> None:
    """Recompute the reported numerators from existing decisions only."""
    novel = unknown(folder / f"{data(study)}.gold", teaching(study, original))
    screens = Screens(novel)
    totals: dict[str, Group] = defaultdict(Group)
    for x in cases(study, folder, original):
        for name in screens.count(x):
            totals[name].add(x)
    if totals["distinct"].n != totals["unseen"].n + totals["familiar"].n:
        raise ValueError("Incomplete occurrence test")
    with (folder / f"{study}.words.tsv").open("w", encoding="utf-8") as out:
        print(
            "group",
            "method",
            "n",
            "signed_possible",
            "all_given_joint_first",
            *HEADER,
            "joint_shared",
            "short_shared",
            sep="\t",
            file=out,
        )
        for name in sorted(totals):
            for row in totals[name].rows(name):
                print(*row, sep="\t", file=out)
                if name.startswith("unseen") and row[1] == "generic":
                    print(*row[:9])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    measure(parser.parse_args().study)
