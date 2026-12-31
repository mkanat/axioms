"""Write each panel's proposed texts before consulting its held-out rows."""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .data import PANELS, SOURCE, WORK, Text, divide, lines
from .joins import Grid, inherit, propose, triples
from .matrix import Matrix
from .walks import Walks, edges

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Lists, Rows

type Predictions = dict[str, Lists]


def languages(text: Text, forecasts: Predictions) -> Iterator[tuple[str, Walks]]:
    """Add one kind of evidence at each step. Require it in the ranked examples."""
    new = edges(forecasts["pair"]["both"])
    extra = edges(forecasts["inherit"]["witnesses"])
    yield "direct", Walks(text, set(), set())
    if new:
        yield "new-pair", Walks(text, new, new)
    if extra:
        yield "new-word", Walks(text, new | extra, extra)


def construct(rows: Rows) -> Predictions:
    """All outputs, independent of the number and content of rows to predict."""
    text = Text(rows)
    forms = Grid(text.forms)
    pairs = Grid(text.pairs)
    predictions: Predictions = {
        "word": propose(text, forms, spelling=True),
        "pair": propose(text, pairs, spelling=False),
    }
    predictions["inherit"] = inherit(text, forms, pairs, predictions["word"]["strict"])
    predictions["triple"] = triples(text, predictions["pair"]["both"])
    predictions["line"] = {
        name: walks.ranked() for name, walks in languages(text, predictions)
    }
    predictions["line"].update(Matrix(rows).ranked())
    return predictions


def render(predictions: Predictions) -> bytes:
    """Canonical list in rank order. Exclude the manuscript and source coordinates."""
    return "".join(
        f"{level}\t{rule}\t{value}\t{form}\n"
        for level, tables in sorted(predictions.items())
        for rule, table in sorted(tables.items())
        for value, form in table
    ).encode("ascii")


def load(work: Path, panel: str) -> Predictions:
    """Verify the training-only artifact before looking up any confirmations."""
    raw = (work / f"{panel}.tsv").read_bytes()
    digest = (work / f"{panel}.sha256").read_text().strip()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Changed predictions for {panel}")
    result: Predictions = {}
    for line in raw.decode("ascii").splitlines():
        level, rule, value, form = line.split("\t")
        result.setdefault(level, {}).setdefault(rule, []).append((int(value), form))
    return result


def write_one(job: tuple[Path, Path, str]) -> str:
    """Save one list and checksum."""
    source, work, panel = job
    train, _ = divide(source, panel)
    raw = render(construct(lines(train)))
    digest = sha256(raw).hexdigest()
    (work / f"{panel}.tsv").write_bytes(raw)
    (work / f"{panel}.sha256").write_text(digest + "\n")
    return f"{digest}  {panel}.tsv"


def main() -> None:
    """Generate from the pinned local copy."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("panels", nargs="*")
    args = parser.parse_args()
    args.work.mkdir(exist_ok=True, parents=True)
    jobs = [(args.source, args.work, panel) for panel in args.panels or PANELS]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        for line in pool.map(write_one, jobs):
            print(line, flush=True)


if __name__ == "__main__":
    main()
