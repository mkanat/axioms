"""Exercise the C++ writer and Rust reader on small records and edits."""

from __future__ import annotations

import csv
import subprocess
import sys
from itertools import combinations, permutations
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from ai.inference.experiments.algorithms.chains import Search

NAMES = ["cat[1]", "cat[2]", "a, b", 'a"b', "雪", "two words", "dog", "café", "plant"]
CHOICES = {-1: "FIRST", 0: "EQUAL", 1: "SECOND"}


def _check(root: Path, temp: Path, facts: list[tuple[int, int, int, int]]) -> None:
    source = temp / "decisions.csv"
    questions = temp / "answers.tsv"
    snap = temp / "trial.space"
    with source.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "first", "second", "similarity"])
        for p, a, b, v in facts:
            writer.writerow([NAMES[p], NAMES[a], NAMES[b], CHOICES[v]])
    model = Search(facts)
    with questions.open("w", encoding="utf-8") as f:
        for p, a, b in permutations(range(len(NAMES)), 3):
            mask = sum(1 << (v + 1) for v in model.answer(p, a, b))
            print(
                NAMES[p].removesuffix("[1]"), NAMES[a], NAMES[b], mask, file=f, sep="\t"
            )
    for option in ("0", "1", "1024", "dfs"):
        subprocess.check_output([root / "compile", source, snap, option])
        subprocess.check_output([root / "native", snap, "--batch", questions])


def verify(root: Path) -> None:
    """All legal questions with duplicate decisions, ties and missing pairs."""
    rng = Random(42777)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Generate examples.
    ids = range(len(NAMES))
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        for i in range(40):
            levels = {
                frozenset(pair): rng.randrange(1 + i) for pair in combinations(ids, 2)
            }
            facts: list[tuple[int, int, int, int]] = []
            for p in ids:
                for _ in range(1 + i % 13):
                    a, b = rng.sample([v for v in ids if v != p], 2)
                    delta = levels[frozenset((p, a))] - levels[frozenset((p, b))]
                    facts.append((p, a, b, (delta > 0) - (delta < 0)))
            rng.shuffle(facts)
            _check(root, temp, [*facts, facts[0]])
        for cycle in ["a,b,c,FIRST\na,c,b,FIRST", "a,b,c,EQUAL\na,c,b,FIRST"]:
            bad = temp / "bad.csv"
            bad.write_text(
                "subject,first,second,similarity\n" + cycle + "\n", encoding="utf-8"
            )
            result = subprocess.run(
                [root / "compile", bad, temp / "bad.space", "dfs"],
                capture_output=True,
                check=False,
            )
            if result.returncode == 0 or b"strict cycle" not in result.stderr:
                raise ValueError(cycle)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
