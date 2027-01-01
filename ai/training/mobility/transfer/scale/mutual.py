"""Prepare exact witnessed frame sets for the prefix mutual ranking."""

from __future__ import annotations

import argparse
from array import array

from ai.training.mobility.pg19 import TRAIN
from ai.training.mobility.transfer.scale.examples import SPAN, Evidence
from ai.training.mobility.transfer.scale.generate import LIMITS, OUT


def main() -> None:
    """Stream all lowercase tokens as in the examples, then write one set per word."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("millions", type=int, choices=LIMITS)
    limit = parser.parse_args().millions
    folder = OUT / str(limit)
    folder.mkdir(exist_ok=True, parents=True)
    data = Evidence()
    with TRAIN.open(encoding="utf-8") as source:
        while data.tokens < limit * 10**6:
            data.observe(next(source).split())
    print(data.tokens, len(data.uses), flush=True)
    with (
        (folder / "frames.bin").open("wb") as frames,
        (folder / "terms.tsv").open("w", encoding="utf-8") as terms,
    ):
        for word, uses in sorted(data.uses.items()):
            if len(uses) < 10:
                continue
            row = {code for code in uses if code >= SPAN and code % SPAN}
            if len(row) >= 10:
                print(word, len(uses), len(row), sep="\t", file=terms)
                array("Q", row).tofile(frames)


if __name__ == "__main__":
    main()
