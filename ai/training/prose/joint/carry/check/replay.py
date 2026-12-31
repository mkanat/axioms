"""Check every recorded witness and generated word, then file complementary positions."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from .contrast import Claim, comparisons
from .election import active, ballots, encode
from .sites import BALLOT, WITNESS, Corpus, inputs


def replay(c: Corpus) -> None:
    """Reconstruct the decisions using training and visible prefixes only."""
    name = c.name
    totals: Counter[str] = Counter()
    c.work.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=c.work) as temp:
        out = Path(temp) / "claims.tsv"
        with (
            (c.output / "rows").open("rb") as ledger,
            (c.output / "witnesses").open("rb") as sites,
            out.open("w", encoding="utf-8", newline="") as stream,
        ):
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(Claim._fields)
            for e in inputs(c):
                initial = active(e)
                votes = ballots(e, initial)
                if sites.read(len(initial.witnesses)) != initial.witnesses:
                    raise ValueError(f"Different witnesses at {e.opening.i}")
                if ledger.read(BALLOT.size) != encode(e, initial, votes):
                    raise ValueError(f"Different ballot at {e.opening.i}")
                totals["openings"] += 1
                totals["initial"] += len(e.src)
                totals["witnesses"] += len(initial.witnesses) // WITNESS.size
                totals["fixed_x"] += bool(initial.fixed_x)
                totals["fixed_y"] += bool(initial.fixed_y)
                for key, vote in votes.items():
                    totals[f"issued_{key}"] += bool(vote.initial)
                    totals[f"marks_{key}"] += vote.marks.bit_count()
                for claim in comparisons(e, initial.groups["designated"]):
                    writer.writerow(claim)
                    totals["claims"] += 1
            if sites.read(1) or ledger.read(1):
                raise ValueError("Other openings or witnesses still in ledger")
        out.replace(c.work / out.name)
    print(name, *sorted(totals.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    replay(Corpus(parser.parse_args().name))
