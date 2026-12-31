"""Repeat the frequency and edge comparisons on screened PG-19 paragraphs."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT
from ai.training.unspaced_rewrite.cuts import choices
from ai.training.unspaced_rewrite.edge_scores import evaluate
from ai.training.unspaced_rewrite.edges import Evidence, filter_cuts
from ai.training.unspaced_rewrite.learn import WORK, Source, digest
from ai.training.wordspaces import stream
from ai.training.wordspaces.run import letters

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions
    from ai.training.unspaced_rewrite.edges import Rules

PART = "edge_books"
DIRECTORY = WORK / PART
INPUTS = DIRECTORY / "source"
TABLE = DIRECTORY / "decisions.tsv"
SOURCE = Source("inferred", PART)


def prepare() -> None:
    """Use complete rows up to the letter divider's limit and screen whole books."""
    INPUTS.mkdir(parents=True, exist_ok=True)
    data = ROOT / "pg19"
    for part in stream.SPLITS:
        skip = excluded(part) if part != "train" else set()
        docs = set()
        size = n = 0
        with (
            (data / f"{part}.txt").open("rb") as raw,
            (data / f"{part}.ids").open(encoding="ascii") as ids,
            (INPUTS / f"{part}.txt").open("wb") as target,
            (INPUTS / f"{part}.ids").open("w", encoding="ascii") as labels,
        ):
            for row, line in zip(raw, ids, strict=True):
                doc = line.strip()
                if doc in skip:
                    continue
                length = len(letters(row))
                if part == "train" and size + length > 400_000_000:
                    break
                size += length
                n += 1
                docs.add(doc)
                target.write(row)
                labels.write(line)
        print(part, len(docs), n, size, flush=True)
    stream.segment(INPUTS, DIRECTORY / "projected", DIRECTORY / "cache")


def frequency(source: Source) -> tuple[Evidence, Divisions]:
    """Learn candidate divisions and edge checks anew without an exchange table."""
    observed: Counter[str] = Counter()
    alone: set[str] = set()
    for row in source.rows("train"):
        observed.update(row)
        if len(row) == 1:
            alone.add(row[0])
    proposals = choices({}, observed, alone, Counter())["mass"]
    return Evidence.observe(observed), proposals


def freeze() -> None:
    """Write the six decisions for book paragraphs."""
    evidence, proposals = frequency(SOURCE)
    rules = filter_cuts(evidence, proposals)
    with TABLE.open("w", encoding="ascii") as f:
        for name, policy in rules.items():
            for word, cut in sorted(policy.items()):
                print(name, word, cut, sep="\t", file=f)
    print(TABLE, digest(TABLE))


def read() -> Rules:
    """Read proposed cuts for the original grouping and each comparison."""
    rules: Rules = {"initial": {}}
    with TABLE.open(encoding="ascii") as f:
        for line in f:
            name, word, cut = line.split()
            rules.setdefault(f"mass.{name}", {})[word] = int(cut)
    return rules


def score(panel: str) -> None:
    """Report totals and count books favoring each decision under whole-word F1."""
    evaluate(PART, panel, read(), INPUTS / f"{panel}.ids")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "freeze", "dev", "test"])
    args = parser.parse_args()
    if args.step == "prepare":
        prepare()
    elif args.step == "freeze":
        freeze()
    else:
        score(args.step)
