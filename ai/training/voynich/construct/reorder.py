"""Read the two directions of a proposed contact, holding its Masses fixed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise, starmap
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.example.run import observe
from ai.training.voynich.grammar import pieces

from .columns import Column, sign
from .context import tally
from .data import END, PANELS, SOURCE, START, WORK, Text, divide, lines
from .existing_order import Projection
from .score import HEADERS, RESULTS, Task, frozen, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .columns import Roles
    from .context import Comparisons
    from .data import Line, Records
    from .score import Values
    from .write import Predictions

LISTS = {
    "word": ("exchange", "strict"),
    "pair": ("exchange", "both"),
    "inherit": ("witnesses",),
    "triple": ("0-overlap", "1-overlap", "2-overlap"),
}


def preference(roles: Roles, row: Line) -> int:
    """Add the two boundary preferences over internal contacts only."""
    return sum(roles.one.vote(x, y) + roles.two.vote(x, y) for x, y in pairwise(row))


def rerank(
    forms: list[str], projection: Projection, signs: Column | None
) -> Iterator[tuple[str, list[str]]]:
    """Stable sorts keep every previous choice within ties."""
    yield "original", forms
    if signs is not None:

        def spell(s: str) -> int:
            return sum(starmap(signs.vote, pairwise((START, *pieces(s), END))))

        yield "vote", sorted(forms, key=spell, reverse=True)
        yield (
            "reverse",
            sorted(
                forms, key=lambda w: spell("".join(reversed(pieces(w)))), reverse=True
            ),
        )
        return
    split = {s: tuple(s.split()) for s in forms}
    for backward in (False, True):
        seq = {s: r[::-1] if backward else r for s, r in split.items()}
        label = "reverse" if backward else "vote"
        yield (
            label,
            sorted(
                forms, key=lambda s: preference(projection.roles, seq[s]), reverse=True
            ),
        )
        # Equivalent to ordering.strongest for a fixed number of contacts.
        exact = {
            s: sorted(
                projection.placement(projection.roles.two, x, y) for x, y in pairwise(r)
            )
            for s, r in seq.items()
        }
        yield (
            "parts2-back" if backward else "parts2",
            sorted(forms, key=exact.__getitem__, reverse=True),
        )


def compare(
    text: Text, held: Records, projection: Projection, forecasts: Predictions
) -> Iterator[Values]:
    """Use exactly the offers from each frozen list, with the same controls."""
    for level, keys in LISTS.items():
        tables = {k: [s for _, s in forecasts[level][k]] for k in keys}
        task = Task(text, held, level, {s for forms in tables.values() for s in forms})
        signs = Column(sorted(text.letters.values()), 0) if level == "word" else None
        for key, forms in tables.items():
            for method, new in rerank(forms, projection, signs):
                if sorted(new) != sorted(forms):
                    raise ValueError("Reordering changed the proposals")
                for r in task.result(key, new):
                    if r[2] != 10000:
                        yield (*r[:2], method, *r[2:])


def orientations(text: Text, held: Records, projection: Projection) -> list[Values]:
    """Consider both orders of an unseen pair, with no outside words or endpoints."""
    positions = observe(" ".join(r) for r in text.rows)
    counts: Comparisons = defaultdict(Counter)
    for rec in held:
        for x, y in pairwise(rec.line):
            if x == y or (x, y) in text.pairs or (y, x) in text.pairs:
                continue
            methods = {
                "signed": sign(sum(sign(d) for d in positions.get((y, x), ()))),
                "vote": sign(
                    preference(projection.roles, (x, y))
                    - preference(projection.roles, (y, x))
                ),
            }
            for col in (projection.roles.one, projection.roles.two):
                methods[f"present{col.width}"] = col.present(x, y) - col.present(y, x)
                methods[f"counts{col.width}"] = sign(
                    col.seen[col.key(x, y)] - col.seen[col.key(y, x)]
                )
                methods[f"parts{col.width}"] = int(
                    projection.placement(col, x, y) > projection.placement(col, y, x)
                ) - int(
                    projection.placement(col, x, y) < projection.placement(col, y, x)
                )
            group = "known" if x in text.words and y in text.words else "unseen"
            for method, d in methods.items():
                counts[("order", group, method)][(rec.folio, d)] += 1
    return tally(counts)


def evaluate(job: tuple[Path, Path, str]) -> tuple[list[Values], list[Values]]:
    """Repeat on the same twelve panels."""
    source, work, panel = job
    train, held = divide(source, panel)
    text = Text(lines(train))
    projection = Projection(text.rows)
    new = compare(text, held, projection, frozen(work, panel))
    pairs = orientations(text, held, projection)
    return [(panel, *r) for r in new], [(panel, *r) for r in pairs]


def main() -> None:
    """Report the exploratory reordering and isolated orientation tests."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    save(
        args.out / "reorder.tsv",
        HEADERS["open"].replace("budget", "method budget"),
        (r for a, _ in groups for r in a),
    )
    save(
        args.out / "orient.tsv",
        "panel test group method win loss tie folio_win folio_loss folio_tie",
        (r for _, b in groups for r in b),
    )


if __name__ == "__main__":
    main()
