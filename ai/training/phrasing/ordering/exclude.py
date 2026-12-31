"""Audit discovery after excluding all test names and their introductions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.names.run import SOURCES
from ai.training.phrasing.ordering.audit import rows
from ai.training.phrasing.ordering.run import OUT, Reader
from ai.training.phrasing.ordering.score import read_trials, references
from ai.training.phrasing.ordering.search import focus
from ai.training.phrasing.ordering.transfer import predict
from ai.training.phrasing.score import tally

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.phrasing.ordering.search import Focus
    from ai.training.phrasing.score import Trial


def blocked(reader: Reader, path: Path, names: set[str]) -> set[int]:
    """Exclude full token sequences from each introduction and its heading."""
    unavailable = set()
    for label in sorted(names):
        unavailable.update(rows(reader.book.table, label))
    used = {r for pairs in reader.pairs.values() for pair in pairs for r in pair}
    labels = [f" {x} " for x in sorted(names)]
    with path.open(encoding="utf-8") as stream:
        for row, line in enumerate(stream):
            if row in used and row not in unavailable:
                title = f" {line.strip().casefold()} "
                if any(x in title for x in labels):
                    unavailable.add(row)
    return unavailable & used


def reproduce(reader: Reader, sample: list[Trial]) -> list[Focus | None]:
    """First check every learned change against the original evidence."""
    origins = []
    for trial in sample:
        row = trial.row
        f = focus(reader.book, reader.study.question(row["prompt"]))
        origins.append(f)
        if not f:
            if row["row"] or row["ordered"]:
                raise ValueError("Lost a subject")
            continue
        if str(f.row) != row["row"] or f.title != row["subject"]:
            raise ValueError("Subject changed")
        fields = reader.learn(f).fields(reader.book.table.words)
        expected = ["pairs", "removed", "first", "second", "direct", "reverse"]
        if fields[:6] != [row[k] for k in expected]:
            raise ValueError("Different positional evidence")
    return origins


def apply(
    reader: Reader, sample: list[Trial], origins: list[Focus | None], excluded: set[int]
) -> None:
    """Drop discovery pairs only. The actual search still reads the same corpus."""
    reader.learned.clear()
    counts = Counter()
    for origin, pairs in reader.pairs.items():
        retained = [(a, b) for a, b in pairs if a not in excluded and b not in excluded]
        reader.pairs[origin] = retained
        counts["all_pairs"] += len(pairs)
        counts["removed_pairs"] += len(pairs) - len(retained)
    profiles = Counter()
    words = reader.book.table.words
    for trial, f in zip(sample, origins, strict=True):
        row = trial.row
        if not f:
            row["masked"] = ""
            continue
        u, v, d, r = reader.learn(f).actual
        first, second = words[u], words[v]
        profiles[(row["cue"], first, second, d, r)] += 1
        counts["changed_direction"] += (first, second) != (row["first"], row["second"])
        donor = {**row, "first": first, "second": second}
        row["masked"] = predict(reader, row, donor)
        counts["changed_answer"] += trial.first("ordered") != trial.first("masked")
    print("observations", dict(counts))
    for profile, n in sorted(profiles.items()):
        print(n, *profile)
    print("results", dict(tally(sample, "masked")))


def audit(source: str) -> None:
    """Compare two nested exclusions while keeping the search rule untouched."""
    folder = ROOT / source
    sample = read_trials(OUT / f"{source}-test.tsv", "test")
    reader = Reader(folder)
    origins = reproduce(reader, sample)
    saved = reader.pairs.copy()
    names = set()
    for panel in ("test", "dev"):
        reader.pairs = saved.copy()
        for q in references(panel):
            names.update((q.subject, q.expected))
        unavailable = blocked(reader, folder / "train.titles", names)
        print(source, "names", len(names), "discovery rows removed", len(unavailable))
        apply(reader, sample, origins, unavailable)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    audit(parser.parse_args().source)
