"""Count how many divisions the observed vocabulary leaves open."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import MAIN, SOURCE, Text, divide, lines
from .divisions import Grammar, Inventory, evaluate_line
from .score import RESULTS, save
from .size import CORPORA, data

if TYPE_CHECKING:
    from .score import Values

FIELDS = "lines allowed one few many million same_only unique same_unique"


def evaluate(job: tuple[str, str]) -> list[Values]:
    """Use the same held lines for both inventories at each minimum length."""
    name, panel = job
    if name in {"clear", "joined"}:
        train, held = divide(SOURCE, panel if name == "clear" else "j" + panel[1:])
        text = Text(lines(train))
        test = lines([r for r in held if name != "clear" or r.clear])
    else:
        groups, test = data(name, panel)
        text = Text([r for rows in groups.values() for r in rows])
    grammar = Grammar(text)
    lexicons = {
        n: Inventory({w for w in text.words if len(text.letters[w]) >= n})
        for n in (1, 2, 3)
    }
    tally: dict[tuple[int, int], Counter[str]] = defaultdict(Counter)
    for row in test:
        # Select the length strata only for analysis, after evaluating all words.
        counts = {
            n: evaluate_line(grammar, lex, row, "any") for n, lex in lexicons.items()
        }
        shortest = min(len(pieces(w)) for w in row)
        for minimum in range(1, min(shortest, 3) + 1):
            for n in {1, minimum}:
                c = counts[n]
                total = tally[(minimum, n)]
                total["lines"] += 1
                if not c["admitted"]:
                    continue
                ways = int(c["ways"])
                total.update(
                    allowed=1,
                    one=int(ways == 1),
                    few=int(2 <= ways <= 100),
                    many=int(100 < ways < 1_000_000),
                    million=int(ways >= 1_000_000),
                    same_only=int(c["length_only"]),
                    unique=int(c.get("free_unique", 0)),
                    same_unique=int(c.get("unique", 0)),
                )
    return [
        (name, panel, *key, *(v[k] for k in FIELDS.split()))
        for key, v in sorted(tally.items())
    ]


def main() -> None:
    """Count alternatives and unique recoveries by length stratum."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs = [(name, panel) for name in (*CORPORA, "clear", "joined") for panel in MAIN]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    save(
        args.out / "ambiguity.tsv",
        "corpus panel minimum inventory_min " + FIELDS,
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
