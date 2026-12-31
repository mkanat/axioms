"""Check one-step gains away from copied passages and influential documents."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import WORK, paragraphs
from ai.training.passages.scale.report import display
from ai.training.passages.scale.strength import Scores, restrict

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Documents = dict[str, Scores]
type Targets = dict[tuple[int, str], bool]
NAMES = ("train", "document", "agreement", "restricted")


def interior(root: Path, split: str) -> Targets:
    """Identify alphabetic left origins and target at least eight tokens from ends."""
    index = Index(root / "index")
    cases: Targets = {}
    for row in paragraphs(root, split):
        for task, cut in (("blank", row.blank), ("open", row.cut)):
            if cut is None or cut < 8 or cut + 8 > len(row.words):
                continue
            if not all(w.isalpha() for w in row.words[cut - 2 : cut + 1]):
                continue
            allowed = not index.contains(index.encode(row.words[cut - 8 : cut + 8]))
            cases[(row.i, task)] = allowed
            if task == "blank":
                cases[(row.i, "left")] = allowed
    return cases


def rows(
    work: Path, full: int, cases: Targets
) -> tuple[dict[tuple[str, str], Documents], Counter[str]]:
    """Filter only after predictions. Keep all trials for the omission check."""
    groups: dict[tuple[str, str], Documents] = defaultdict(lambda: defaultdict(Scores))
    copies: Counter[str] = Counter()
    with (work / "scores.tsv").open(encoding="utf-8") as source:
        next(source)
        for line in source:
            row = line.split()
            if int(row[1]) != full:
                continue
            task, doc, i = row[0], row[2], int(row[3])
            training = int(row[11]), int(row[12])
            local = int(row[13]), int(row[14])
            train, document, agreement = int(row[16]), int(row[19]), int(row[20])
            choices = (
                train,
                document,
                agreement,
                restrict(training, local, train, agreement),
            )
            groups[(task, "full")][doc].add(choices)
            if (i, task) in cases:
                if cases[(i, task)]:
                    groups[(task, "interior")][doc].add(choices)
                else:
                    copies[task] += 1
    return groups, copies


def report(docs: Documents) -> Iterator[tuple[str | int, ...]]:
    """Count credits and paired changes relative to training."""
    totals = {doc: scores.totals() for doc, scores in docs.items()}
    n = sum(scores.n for scores in docs.values())
    for j, name in enumerate(NAMES):
        total = sum((values[j] for values in totals.values()), Fraction())
        delta = {doc: values[j] - values[0] for doc, values in totals.items()}
        macro = sum((delta[d] / docs[d].n for d in docs), Fraction()) / len(docs)
        yield (
            name,
            n,
            display(total),
            display(100 * total / n),
            display(100 * sum(delta.values(), Fraction()) / n),
            display(100 * macro),
            sum(x > 0 for x in delta.values()),
            sum(x == 0 for x in delta.values()),
            sum(x < 0 for x in delta.values()),
        )


def summarize(root: Path, split: str, work: Path) -> None:
    """Delete the document contributing most Agreement credit over training on blanks."""
    full = (root / "index/positions").stat().st_size // 4
    groups, copies = rows(work, full, interior(root, split))
    change: dict[str, Fraction] = {}
    for doc, scores in groups[("blank", "full")].items():
        train, _, agreement, _ = scores.totals()
        change[doc] = agreement - train
    leading = max(change, key=change.__getitem__)
    for task in ("blank", "left", "open"):
        groups[(task, "omit_" + leading)] = {
            d: values for d, values in groups[(task, "full")].items() if d != leading
        }
    with (work / "sensitivity.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "subset",
            "copied",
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
        for (task, subset), docs in sorted(groups.items()):
            for result in report(docs):
                print(
                    task,
                    subset,
                    copies[task] if subset == "interior" else "",
                    *result,
                    sep="\t",
                    file=output,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split, WORK / args.corpus / args.split)
