"""Try one rewrite and inspect its training evidence from a string of letters."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite.cuts import load, revised
from ai.training.unspaced_rewrite.learn import Source, read
from ai.training.unspaced_rewrite.write import Inventory
from ai.training.wordspaces.stream import BASE, predict

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words


def propose(cuts: str, rows: list[Words]) -> None:
    """Print the selected interval, the counts and the adjusted whole row."""
    corpus = Source(cuts, "full")
    table = Inventory(read(corpus))
    exposures = {
        (p.x, p.y): (p.first, p.second)
        for pair, _ in read(corpus)
        for p in (pair, pair.flip())
    }
    for row in rows:
        print(cuts, " ".join(row))
        chosen = table.choose(row)
        for rule in ("rate", "before"):
            if rule not in chosen:
                print(rule, "no exchange")
                continue
            change = chosen[rule]
            old = []
            offset = 0
            for unit in row:
                if change.start <= offset < change.stop:
                    old.append(unit)
                offset += len(unit)
            rate, n = table.whole[tuple(old)][rule].rank
            a, b = exposures[(tuple(old), change.new)]
            print(
                rule,
                " ".join(old),
                "->",
                " ".join(change.new),
                f"({n} shared frames, {a} and {b} uses, {rate:.2%})",
            )
            print(" ", " ".join(change.apply(row)))


def demo(prompts: list[str]) -> None:
    """Discard original spaces, recover units and show both learning passes."""
    split = predict(BASE / "tatoeba", prompts)
    rows = [tuple(line.lower().split()) for line in split]
    propose("inferred", rows)
    divisions = load("full", "again")
    propose("again", [tuple(revised(row, divisions)) for row in rows])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    demo(parser.parse_args().prompt)
