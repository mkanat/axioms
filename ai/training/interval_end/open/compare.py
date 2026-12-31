"""Compare the actual six-token writers on one prompt per line with B opened once."""

from __future__ import annotations

import argparse
import sys

from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.open.scan import extend
from ai.training.interval_end.open.write import LIMIT, RUNS, Writer, tokenize


def compare(writer: Writer, source: str) -> dict[str, str]:
    """Run the experiment's generation path, keeping End and abstention visible."""
    table = writer.c.table
    prefix = table.encode(tokenize(source)[-LIMIT:])
    if not prefix:
        return {}
    paths = extend(writer, prefix, writer.step(prefix))
    return {
        name: " ".join(
            (table.words[t] or "<End>") if t >= 0 else "<no witness>" for t in seq
        )
        for name, seq in zip(RUNS, paths, strict=True)
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--rules", nargs="+", choices=RUNS, default=["local", "joint", "combined"]
    )
    rules = cli.parse_args().rules
    writer = Writer(Memory(Columns()))
    for line in sys.stdin:
        answers = compare(writer, line)
        if answers:
            print(">", line.strip())
            for rule in rules:
                print(rule, answers[rule], sep="\t", flush=True)
