"""Trace real lexical choices sharing locally witnessed surrounding Masses."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.frames.report import Tests, trials

if TYPE_CHECKING:
    from ai.training.prose.overlap.frames.report import Trial


def show(data: Paragraphs, starts: memoryview[int], trial: Trial) -> None:
    """Show just the relevant positions, including the two outer origins."""
    f, d, a, b = trial
    print("shared", f.k, "span", d)
    for p, row in ((f.a, f.row_a), (f.b, f.row_b)):
        page = data.by_row(row)
        print("row", row, page.title, page.url, page.revision_url)
        words = data.text(row).casefold().split()
        center = p - starts[row]
        gap = "…" if d > f.k + 1 else ""
        print(
            words[center - d],
            gap,
            *words[center - f.k : center],
            "[",
            words[center],
            "]",
            *words[center + 1 : center + f.k + 1],
            gap,
            words[center + d],
        )
    print("assigned left", *a.original[2:], "right", *b.original[2:])
    print("exchanged left", *a.other[2:], "right", *b.other[2:])


def examples(split: str, data: Paragraphs) -> None:
    """Print the first extra distinction at each radius and span."""
    base = ROOT / "prose"
    criteria = Tests(ROOT, split, literal=True)
    starts = numbers(base / split / "starts")
    seen: set[tuple[int, int, int, bool]] = set()
    for trial in trials(base / "overlap" / "frames" / split):
        f, d, a, b = trial
        if not (criteria.lexical(f, d) and criteria.attested(f)):
            continue
        pooled = a.combined(b)
        for m in range(1, f.k + 1):
            own, other = pooled.original[m + 2], pooled.other[m + 2]
            if own != other:
                key = f.k, d, m, own > other
                if (
                    key not in seen
                    and pooled.original[m + 1] == pooled.other[m + 1] == 4
                ):
                    seen.add(key)
                    show(data, starts, trial)
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    with Paragraphs(args.split) as paragraphs:
        examples(args.split, paragraphs)
