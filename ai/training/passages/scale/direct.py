"""Replay all original two-sided passage rules, including separate M cells."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, override

from ai.training.completion.index import Index as TrainingIndex
from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import History, Index, Match, frame, groups, rows
from ai.training.passages.scale.prepare import WORK, paragraphs, requests_for, sizes
from ai.training.passages.scale.report import display
from ai.training.passages.scale.run import METHODS, Training

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.run import Frame

type Record = dict[str, str]
type Counts = dict[str, Counter[int]]


class Static(Index):
    """Give History.predict the unmodified strongest training counts."""

    def __init__(self, source: Training, step: int) -> None:
        """Use the same lookup interface as the direct passage experiment."""
        super().__init__()
        self.source = source
        self.step = step

    @override
    def align(self, query: Frame, start: int | None = None) -> tuple[Match, Match]:
        """Only the static match is needed from training."""
        if start is not None:
            raise ValueError("No passage window in training")
        return self.source.profile(self.step, (False, query)).match, Match()


def replay(root: Path, split: str) -> Iterator[Record]:
    """Run the original histories and decisions on every selected blank."""
    index = TrainingIndex(root / "index")
    steps = sizes(root, index)
    source = Training(WORK / root.name / split, index, steps, requests_for(root, split))
    sources = {steps[-1].tokens: Static(source, len(steps) - 1)}
    if root.name == "wiki":
        sources[steps[0].tokens] = Static(source, 0)
    decoy = rows(root, "train")
    current, history = "", History(width=2)
    for row in paragraphs(root, split):
        if row.doc != current:
            current, history = row.doc, History(width=2)
            print(current, flush=True)
        words = row.words.copy()
        if row.blank is not None:
            answer, words[row.blank] = words[row.blank], ""
            query = frame(words, row.blank)
            for tokens, train in sources.items():
                choices = history.predict(train, query, row.i)
                labels = groups(
                    history, query, answer, source.frequency(train.step, answer)
                )
                yield {
                    "doc": row.doc,
                    "row": str(row.i),
                    "tokens": str(tokens),
                    "slot": str(int("witnessed slot" in labels)),
                    "repeated": str(int("repeated triple" in labels)),
                    **{
                        name: str(len(p) if answer in p else -len(p))
                        for name, p in choices.items()
                    },
                }
        history.add(words, row.i, next(decoy))


def run(root: Path, split: str) -> None:
    """Store signed tie sizes for an independent comparison against run.py."""
    path = WORK / root.name / split / "direct.tsv"
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = None
        for record in replay(root, split):
            if writer is None:
                writer = csv.DictWriter(output, fieldnames=list(record), delimiter="\t")
                writer.writeheader()
            writer.writerow(record)


def expected(work: Path) -> dict[tuple[str, str], Record]:
    """Retain only the tested sizes and the seven common methods."""
    full = str((ROOT / work.parent.name / "index/positions").stat().st_size // 4)
    compared = {full}
    if work.parent.name == "wiki":
        compared.add("1000757")
    with (work / "scores.tsv").open(encoding="utf-8") as scores:
        return {
            (row["row"], row["tokens"]): row
            for row in csv.DictReader(scores, delimiter="\t")
            if row["task"] == "blank" and row["tokens"] in compared
        }


def verify(work: Path) -> None:
    """Check every shared choice's signed size and all triple classifications."""
    saved = expected(work)
    totals: dict[tuple[int, str], Counts] = defaultdict(
        lambda: defaultdict(Counter[int])
    )
    with (work / "direct.tsv").open(encoding="utf-8") as source:
        reader = csv.DictReader(source, delimiter="\t")
        names = (reader.fieldnames or [])[5:]
        for row in reader:
            reference = saved.pop((row["row"], row["tokens"]))
            for key in ("doc", "slot", "repeated", *METHODS):
                if reference[key] != row[key]:
                    raise ValueError(f"Different {key} at {row}")
            group = (
                "repeat"
                if row["repeated"] == "1"
                else "alternative"
                if row["slot"] == "1"
                else "new"
            )
            for tag in ("all", group):
                counts = totals[(int(row["tokens"]), tag)]
                for method in names:
                    counts[method][int(row[method])] += 1
    if saved:
        raise ValueError("Missing shared trials")
    with (work / "direct-groups.tsv").open("w", encoding="utf-8") as output:
        print("tokens", "group", "n", *names, sep="\t", file=output)
        for (size, group), counts in sorted(totals.items()):
            print(
                size,
                group,
                counts["train"].total(),
                *(
                    display(
                        sum(
                            (Fraction(n, k) for k, n in counts[name].items() if k > 0),
                            Fraction(),
                        )
                    )
                    for name in names
                ),
                sep="\t",
                file=output,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify(WORK / args.corpus / args.split)
    else:
        run(ROOT / args.corpus, args.split)
