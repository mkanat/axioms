"""Apply a minimum length for proposed units to every line, including short words."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .benefit import Prefixes, spans
from .data import MAIN, PANELS, SOURCE, WORK, Text, divide, lines
from .divisions import Inventory, inventories
from .english import samples
from .existing_order import Projection
from .joins import Grid, propose
from .score import RESULTS, frozen, save

if TYPE_CHECKING:
    from .data import Rows
    from .score import Values
    from .write import Predictions

FIELDS = "lines available answered exact gain loss correct proposed original"


def evaluate(job: tuple[int, str, Path]) -> list[Values]:
    """Keep the original position evidence at every width and exclude no test cases."""
    i, panel, work = job
    if i < 0:
        a, b = divide(SOURCE, panel)
        text = Text(lines(a))
        test = lines(b)
        lists = frozen(work, panel)
        sample = "eva"
    else:
        training, test = samples.divide(i, panel)
        text = Text(training)
        lists = {"word": propose(text, Grid(text.forms), spelling=True)}
        sample = f"brown{i}"
    return [(sample, panel, *r) for r in compare(text, test, lists)]


def compare(text: Text, test: Rows, lists: Predictions) -> list[Values]:
    """Compare the same candidate lists before and after removing short forms."""
    reader = Prefixes(Projection(text.rows))
    totals: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
    for label, lex in inventories(text, lists):
        if label not in {"known", "frequency10000", "strict10000"}:
            continue
        keep = [
            lex,
            *(Inventory({w for w in lex.words if len(pieces(w)) >= k}) for k in (2, 3)),
        ]
        for row in test:
            stream = pieces("".join(row))
            gold = spans(row)
            unrestricted = False
            for k, words in enumerate(keep, 1):
                result = reader.construct(stream, words)
                answer = result.example if result and result.ties == 1 else ()
                exact = answer == row
                if k == 1:
                    unrestricted = exact
                totals[(label, k)].update(
                    lines=1,
                    available=int(words.words.issuperset(row)),
                    answered=int(bool(answer)),
                    exact=int(exact),
                    gain=int(exact and not unrestricted),
                    loss=int(unrestricted and not exact),
                    correct=len(gold & spans(answer)),
                    proposed=len(answer),
                    original=len(row),
                )
    return [
        (*key, *(c[field] for field in FIELDS.split()))
        for key, c in sorted(totals.items())
    ]


def main() -> None:
    """Measure both complete lines and entire word intervals."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    args = parser.parse_args()
    jobs = [(-1, p, args.work) for p in PANELS]
    jobs.extend((i, p, args.work) for i in samples.SAMPLES for p in MAIN)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    save(
        args.out / "minimum.tsv",
        "sample panel inventory minimum " + FIELDS,
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
