"""Apply the existing whole-line and spelling tests to both Brown divisions."""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct import data, profile, stream
from ai.training.voynich.construct.capacity import Language
from ai.training.voynich.construct.score import save
from ai.training.voynich.grammar import pieces

from .samples import SAMPLES, divide, samples

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Rows
    from ai.training.voynich.construct.score import Values

RESULTS = Path(__file__).parent / "results"
HEADERS = {
    "inventory": "lines words types unseen_types admitted plus_triples unseen_tokens pairs unseen_pairs",
    "funnel": "condition lines eight_plus",
    "stream": "unit control rule cases copies recorded other only_recorded only_other both",
    "stream-tail": "unit cases answered end exact multiple_words",
}


def inventory(train: Rows, held: Rows) -> Values:
    """Check novel word types directly in the same matrix used to count capacity."""
    known = {w for r in train for w in r}
    words = [w for r in held for w in r]
    unseen = set(words) - known
    matrix = Language(sorted(map(pieces, known)))
    pairs = {p for r in train for p in pairwise(r)}
    contacts = [p for r in held for p in pairwise(r)]
    return (
        len(held),
        len(words),
        len(set(words)),
        len(unseen),
        *(
            sum(matrix.accepts(pieces(w), local=local) for w in unseen)
            for local in (False, True)
        ),
        sum(w in unseen for w in words),
        len(contacts),
        sum(p not in pairs for p in contacts),
    )


def evaluate(job: tuple[int, str, str]) -> dict[str, list[Values]]:
    """Keep copies and short lines subject to each original test's exclusions."""
    sample, layout, panel = job
    if layout == "eva":
        a, b = data.divide(data.SOURCE, panel)
        train, held = data.lines(a), data.lines(b)
    else:
        train, held = divide(sample, panel, natural=layout == "sentences")
    output = {name: [] for name in HEADERS}
    output["inventory"].append(inventory(train, held))
    output["funnel"].extend(profile.funnel(train, held))
    eligible = [row for row in held if len(row) >= 3]
    for name, space in (("words", "word"), ("signs", "."), ("unspaced", "")):
        output["stream"].extend(
            (name, *v) for v in stream.score(train, eligible, space)
        )
        output["stream-tail"].append(
            (name, *stream.continue_line(train, eligible, space))
        )
    return {k: [(*job, *row) for row in rows] for k, rows in output.items()}


def main() -> None:
    """Run one job per held fold, source sample and row division."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs = [(-1, "eva", panel) for panel in data.MAIN]
    jobs.extend(
        (s, layout, panel)
        for layout in ("matched", "sentences")
        for s in SAMPLES
        for panel in data.MAIN
    )
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, jobs))
    save(
        args.out / "sources.tsv",
        "sample panel folio doc first_sentence sentences truncated lines words",
        (
            (
                s,
                data.MAIN[item.fold],
                item.folio,
                item.doc,
                item.first,
                len(item.sentences),
                int(item.truncated),
                len(item.matched),
                sum(map(len, item.matched)),
            )
            for s, group in enumerate(samples())
            for item in group
        ),
    )
    for name, columns in HEADERS.items():
        save(
            args.out / f"{name}.tsv",
            f"sample layout panel {columns}",
            (row for group in groups for row in group[name]),
        )


if __name__ == "__main__":
    main()
