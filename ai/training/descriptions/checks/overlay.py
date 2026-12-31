"""Measure selective answers on their attempted cases and on all openings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.inventory import records, suffixes
from ai.training.descriptions.checks.ledger import Answer, read, read_pages
from ai.training.descriptions.checks.measure import Totals, compare
from ai.training.descriptions.checks.panels import roster
from ai.training.descriptions.checks.requests import DATA, file_digest, location, verify
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.checks.score import run as complete

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.checks.inventory import Found
    from ai.training.descriptions.checks.panels import Roster
    from ai.training.descriptions.checks.score import Row

BASES = ("shared", "selected")
SPARSE = ("meaning", "meaning_raw")


def choose(base: Answer, alternate: Answer) -> Answer:
    """Keep the supplied proposal whenever it attempted an answer, including a cap."""
    return base if alternate.state == "pass" else alternate


def overlay(base: Path, sparse: Path, dest: Path) -> None:
    """Resolve a pass without opening any paragraph or reference label."""
    with TemporaryDirectory(dir=dest.parent) as temporary:
        temp = Path(temporary) / "answer"
        with (
            temp.open("w", encoding="utf-8") as out,
            base.open(encoding="utf-8") as default,
            sparse.open(encoding="utf-8") as replies,
        ):
            for left, right in zip(default, replies, strict=True):
                i, k, _ = left.split("\t", 2)
                a = Answer.parse(left, int(i), int(k))
                b = Answer.parse(right, int(i), int(k))
                c = choose(a, b)
                print(i, k, c.state, " ".join(c.words), sep="\t", file=out)
        temp.replace(dest)
    dest.with_suffix(".sha256").write_text(
        "".join(f"{file_digest(p)}  {p}\n" for p in (base, sparse, dest)),
        encoding="utf-8",
    )


def paths(split: str, kind: str) -> dict[str, Path]:
    """Preserve each original ledger and write combinations to a separate folder."""
    folder = location(split) / "meaning"
    folder.mkdir(exist_ok=True)
    result = {
        name: DATA
        / ("write" if name in BASES else "meaning")
        / f"{split}.{name}.{kind}.tsv"
        for name in (*BASES, *SPARSE)
    }
    for name in SPARSE:
        for base in BASES:
            key = name + "-on-" + base
            result[key] = folder / f"{split}.{key}.{kind}.tsv"
    return result


def issue(split: str, kind: str) -> None:
    """Make all explicit fallback combinations before scoring any of them."""
    files = paths(split, kind)
    for name in SPARSE:
        for base in BASES:
            overlay(files[base], files[name], files[name + "-on-" + base])


def groups(r: Roster, k: int, truth: Found) -> Iterator[str]:
    """Keep new whole rows and new tails distinct even on sparse answer sets."""
    yield "paired"
    for group in ("clear", "new", "new_clear", "new_mass", "no_alphabetic_overlap"):
        if group in r.labels:
            yield group
    if k:
        yield "terminal" if k == len(r.page.label) else "nonterminal"
        if truth.fresh() and k + 2 <= len(r.page.label):
            yield "new_remainder_two_up"


def contrasts(replies: dict[str, Answer]) -> Iterator[tuple[str, str, str]]:
    """Use attempted cases only when comparing conditional accuracy."""
    for name in SPARSE:
        if replies[name].state != "pass":
            for base in BASES:
                yield base, name, "issued"
    a, b = (replies[name].state != "pass" for name in SPARSE)
    if a and b:
        yield "meaning_raw", "meaning", "both_issued"
    if a or b:
        for base in BASES:
            yield "meaning_raw-on-" + base, "meaning-on-" + base, "either_issued"


def report(split: str, kind: str, files: dict[str, Path]) -> None:
    """Verify each fallback and score conditional improvements on matched questions."""
    partial = kind == "prefix"
    folder = location(split)
    pages = list(read_pages(split))
    full = records(folder / f"{split}.truth.tsv", pages)
    cases = roster(pages, full)
    if partial:
        truth = suffixes(folder / f"{split}.truth.prefix.tsv", pages)
    else:
        truth = (r.whole for r in full)
    streams = {k: read(path, pages, partial=partial) for k, path in files.items()}
    results = defaultdict(Totals)
    for r in cases:
        for k in r.page.cuts(partial=partial):
            replies = {name: next(stream) for name, stream in streams.items()}
            w = next(truth)
            for name in SPARSE:
                for base in BASES:
                    y = replies[name + "-on-" + base]
                    if y != choose(replies[base], replies[name]):
                        raise ValueError("Incorrect fallback")
            if r.page.paired():
                for a, b, given in contrasts(replies):
                    change = compare(r.page, k, replies[a], replies[b])
                    for group in groups(r, k, w):
                        results[(a, b, given, group)].add(change)
    if next(truth, None) is not None or any(
        next(s, None) is not None for s in streams.values()
    ):
        raise ValueError("Unconsumed decisions")
    rows: list[Row] = [
        {"base": a, "writer": b, "condition": given, "group": group, **stat.close()}
        for (a, b, given, group), stat in sorted(results.items())
    ]
    publish(folder / f"{split}.{kind}.meaning.issued.tsv", rows)


def score(split: str, kind: str) -> None:
    """Publish both fixed-roster comparisons and attempts-only diagnostics."""
    files = paths(split, kind)
    for name in SPARSE:
        for base in BASES:
            chosen = files[name + "-on-" + base]
            verify(chosen.with_suffix(".sha256"), files[base], files[name], chosen)
    report(split, kind, files)
    complete(
        split,
        list(files.values()),
        pilot=False,
        partial=kind == "prefix",
        batch="meaning",
    )


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("kind", choices=("blank", "prefix"))
    cmd.add_argument("task", choices=("issue", "score"))
    args = cmd.parse_args()
    (issue if args.task == "issue" else score)(args.split, args.kind)
