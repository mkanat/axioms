"""Locate changes in open-cut credit on alphabetic targets after scoring."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import WORK, paragraphs
from ai.training.passages.scale.run import METHODS
from ai.training.passages.scale.sensitivity import report
from ai.training.passages.scale.strength import Scores, restrict

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.sensitivity import Documents


def location(cut: int, size: int) -> str:
    """Separate short paragraphs from the two edges of longer ones."""
    if size < 16:
        return "short"
    if cut < 8:
        return "start"
    if size - cut < 8:
        return "finish"
    return "middle"


def summarize(root: Path, split: str, work: Path) -> None:
    """Use the target and paragraph length only to group completed trials."""
    full = str((root / "index/positions").stat().st_size // 4)
    groups: dict[tuple[str, str], Documents] = defaultdict(lambda: defaultdict(Scores))
    with (work / "scores.tsv").open(encoding="utf-8") as source:
        if tuple(next(source).split()[16:]) != METHODS:
            raise ValueError("Unexpected score columns")
        starts = f"open\t{full}\t"
        rows = (line.split() for line in source if line.startswith(starts))
        cuts = (p for p in paragraphs(root, split) if p.cut is not None)
        for row, paragraph in zip(rows, cuts, strict=True):
            cut = paragraph.cut
            if cut is None or int(row[3]) != paragraph.i or row[2] != paragraph.doc:
                raise ValueError("Mismatched open cut")
            if row[4] != "alpha":
                continue
            words = paragraph.words
            place = location(cut, len(words))
            pair = cut >= 2 and all(w.isalpha() for w in words[cut - 2 : cut])
            training = int(row[11]), int(row[12])
            local = int(row[13]), int(row[14])
            train, document, agreement = int(row[16]), int(row[19]), int(row[20])
            choices = (
                train,
                document,
                agreement,
                restrict(training, local, train, agreement),
            )
            for value in (place, "all"):
                groups[(value, "any")][row[2]].add(choices)
                if pair:
                    groups[(value, "alpha")][row[2]].add(choices)
    with (work / "location.tsv").open("w", encoding="utf-8") as output:
        print(
            "where",
            "origins",
            "method",
            "n",
            "credit",
            "percent",
            "trial_pp",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for key, docs in sorted(groups.items()):
            for result in report(docs):
                print(*key, *result, sep="\t", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split, WORK / args.corpus / args.split)
