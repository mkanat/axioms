"""Test the complete Tatoeba procedure on independent Brown and Books forms."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, override

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.tatoeba import DEST, words
from ai.training.questions.construct import Construct
from ai.training.questions.panel import HERE, WORK, Item, eligible, evaluate, priority
from ai.training.questions.score import directions, methods, metrics, scores
from ai.training.questions.study import Writer, predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Words

SOURCES = ("brown", "books")
EACH = 160


def draw() -> list[Item]:
    """Remove equal word sequences before taking all questions and hashed statements."""
    unique: dict[str, Item] = {}
    for source in SOURCES:
        counts = {".": 0, "?": 0}
        with (
            (ROOT / source / "test.txt").open(encoding="utf-8") as rows,
            (ROOT / source / "test.ids").open(encoding="utf-8") as ids,
        ):
            for i, (line, doc) in enumerate(zip(rows, ids, strict=True)):
                tokens = tuple(line.split())
                while tokens[-2:] == ("?", "?"):
                    tokens = tokens[:-1]
                if eligible(tokens):
                    counts[tokens[-1]] += 1
                    uid = priority(f"transfer/{source}/{i}").hex()[:16]
                    unique.setdefault(
                        words(line), Item(uid, tokens, source, doc.strip())
                    )
        print(source, "eligible", counts)
    for split in ("train", "dev", "test"):
        with (DEST / f"{split}.txt").open(encoding="utf-8") as data:
            for row in data:
                unique.pop(words(row), None)
    sample = []
    for source in SOURCES:
        remaining = [q for q in unique.values() if q.owner == source]
        questions = sorted(q for q in remaining if q.text[-1] == "?")
        statements = sorted(q for q in remaining if q.text[-1] == ".")
        print(source, "unique unseen", len(statements), len(questions))
        if len(questions) > EACH or len(remaining) < EACH:
            raise ValueError("Unexpected independent sample size")
        sample.extend(sorted(questions + statements[: EACH - len(questions)]))
    return sample


class TransferStudy(Writer):
    """Pass only the active input to each procedure."""

    def __init__(self, items: list[Item]) -> None:
        """View the pending word requests solely for position lookup in Tatoeba."""
        self.writer = Construct([tuple(w.casefold() for w in q.text) for q in items])

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Compare the frozen combination with earlier transformations."""
        rules = self.writer.rules
        return {
            "swap": rules.first.rewrite(words, "swap"),
            "joint": rules.first.rewrite(words),
            "again": rules.again.rewrite(words),
            "combined": self.writer.change(tuple(w.casefold() for w in words)),
        }


def report() -> None:
    """Give exact and coverage counts separately for the two collections."""
    requests = scores("transfer")
    out = []
    for source in SOURCES:
        for direction, items in directions(
            [q for q in requests if q.row["owner"] == source]
        ):
            base = {q.row["uid"] for q in items if q.matches()}
            print(
                source, direction, "documents", len({q.row["component"] for q in items})
            )
            for method in methods(items):
                out.append(
                    {
                        "source": source,
                        "direction": direction,
                        "method": method,
                        **metrics(items, method, base),
                    }
                )
    with (HERE / "transfer-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, list(out[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score:
        report()
    else:
        cases = draw()
        if not args.collect:
            predict(cases, TransferStudy(cases), WORK / "full-transfer.tsv")
        evaluate("transfer", cases, collect=args.collect)
