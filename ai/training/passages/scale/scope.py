"""Compare document priority with the passage and both document controls."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import rows, winners
from ai.training.passages.scale.history import Histories
from ai.training.passages.scale.prepare import WORK, paragraphs
from ai.training.passages.scale.report import display
from ai.training.passages.scale.run import METHODS, answer_for
from ai.training.passages.scale.ties import earned

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.run import Match
    from ai.training.passages.scale.ties import Scores, Trial

SCOPES = ("document", "passage", "nested", "shuffled", "unrelated")


def local_choices(
    root: Path, split: str
) -> Iterator[tuple[Trial, tuple[Match, ...], str]]:
    """Use the two earlier paragraphs, the whole history or both controls."""
    decoy = rows(root, "train")
    for doc, group in groupby(paragraphs(root, split), key=lambda row: row.doc):
        block = list(group)
        sources = [Histories(block, any_mass=flag) for flag in (False, True)]
        for row in block:
            for task, (flag, query) in row.requests():
                data = sources[int(flag)]
                document, passage = data.document.align(query, row.i)
                nested = max((passage, document), key=lambda m: m.strength)
                shuffled, _ = data.shuffled.align(query, row.i)
                unrelated, _ = data.unrelated.align(query, row.i)
                choices = (document, passage, nested, shuffled, unrelated)
                yield (doc, row.i, task), choices, answer_for(row, any_mass=flag)
            alternate = next(decoy)
            for data in sources:
                data.advance(row, alternate)


def replay(root: Path, split: str) -> Iterator[tuple[str, int, str, str, int]]:
    """Substitute the local winner only if it matches or beats training."""
    work = WORK / root.name / split
    with (work / "scores.tsv").open(encoding="utf-8") as source:
        if tuple(next(source).split()[16:]) != METHODS:
            raise ValueError("Unexpected score columns")
        rows_by_trial = groupby(
            (line.split() for line in source), key=lambda r: (r[2], int(r[3]), r[0])
        )
        for (trial, choices, answer), (saved, group) in zip(
            local_choices(root, split), rows_by_trial, strict=True
        ):
            if trial != saved:
                raise ValueError("Mismatched replay")
            doc, _, task = trial
            for row in group:
                tokens = int(row[1])
                training = int(row[11]), int(row[12])
                yield task, tokens, doc, "train", int(row[16])
                for scope, match in zip(SCOPES, choices, strict=True):
                    if match.strength >= training:
                        best = winners(match.counts)
                        code = len(best) if answer in best else -len(best)
                    else:
                        code = int(row[16])
                    if scope == "document" and code != int(row[19]):
                        raise ValueError("Changed document choice")
                    yield task, tokens, doc, scope, code


def summarize(root: Path, split: str) -> None:
    """Write total credit and the equal-document difference from training."""
    scores: dict[tuple[str, int, str], Scores] = defaultdict(
        lambda: defaultdict(Counter[int])
    )
    for task, size, doc, scope, code in replay(root, split):
        scores[(task, size, scope)][doc][code] += 1
    work = WORK / root.name / split
    with (work / "scope.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "tokens",
            "scope",
            "credit",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for key, table in sorted(scores.items()):
            task, size, _ = key
            baseline = earned(scores[(task, size, "train")])
            result = earned(table)
            delta = [(result[d] - baseline[d]) / table[d].total() for d in table]
            print(
                *key,
                display(sum(result.values(), Fraction())),
                display(100 * sum(delta, Fraction()) / len(delta)),
                sum(x > 0 for x in delta),
                sum(x == 0 for x in delta),
                sum(x < 0 for x in delta),
                sep="\t",
                file=output,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
