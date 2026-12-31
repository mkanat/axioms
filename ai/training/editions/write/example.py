"""Write one complete continuation and optionally show training votes."""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys

from ai.training.corpus.editions.lookup import EDITIONS
from ai.training.corpus.encyclopedia import tokenize
from ai.training.editions.write.run import Direction, compile_program, training


def complete(a: str, b: str, source: str, opening: str, *, trace: bool) -> None:
    """Use the same decisions as the fixed study and continue through End."""
    if a == b or not tokenize(source):
        raise ValueError("Specify two different editions and at least one position")
    folder = Direction(a, b).folder
    folder.mkdir(parents=True, exist_ok=True)
    observations = training(folder, a, b, words_only=False)
    x = tokenize(source).casefold()
    p = tokenize(opening).casefold()
    result = subprocess.run(
        [compile_program(), observations, "trace"],
        check=True,
        encoding="utf-8",
        input=x + "\t" + p + "\n",
        capture_output=True,
    )
    forecast = next(csv.DictReader(io.StringIO(result.stdout), delimiter="\t"))
    print("Source", x)
    print("Given", p or "[Start]")
    print("Copy", forecast["align"])
    print("One change", forecast["limited"])
    print("Repeated", forecast["strong"])
    if trace:
        print(result.stderr, end="", file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", choices=EDITIONS)
    parser.add_argument("b", choices=EDITIONS)
    parser.add_argument("source")
    parser.add_argument("opening", nargs="?", default="")
    parser.add_argument("--trace", action="store_true")
    opt = parser.parse_args()
    complete(opt.a, opt.b, opt.source, opt.opening, trace=opt.trace)
