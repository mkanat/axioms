"""Compare independent draws from uniform and inverse-rank word distributions."""

from __future__ import annotations

import subprocess
import sys
from array import array
from collections import Counter
from itertools import accumulate, islice, product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from ai.training.allpairs.recover.residual import finish, read
from ai.training.allpairs.recover.run import build
from ai.training.allpairs.shuffle.run import witness

V = 300_000
HERE = Path(__file__).parent


def lexicon() -> list[str]:
    """Give each word ID a distinct spelling. Reserve ID zero for separators."""
    syllables = [a + b for a in "bcdfghjklmnprstv" for b in "aeiou"]
    return ["", *("".join(w) for w in islice(product(syllables, repeat=3), V))]


def trial(folder: Path, seed: int, size: int, names: list[str], *, skew: bool) -> None:
    """Use paired sentence lengths and separate random streams for tokens."""
    lengths = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    rng = Random(1000 + seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    weights = list(accumulate(1 / i for i in range(1, V + 1))) if skew else None
    buf = array("I", [0, 0])
    short = Counter()
    vocab = bytearray(V + 1)
    sample = None
    for _ in range(size):
        n = lengths.randint(1, 39)
        words = rng.choices(range(1, len(names)), cum_weights=weights, k=n)
        if sample is None and len(set(words)) > 1:
            sample = " ".join(names[x] for x in words)
        if n <= 3:
            short[tuple(words)] += 1
        for x in words:
            vocab[x] = 1
        buf.extend(words)
        buf.append(0)
    if sample is None:
        raise ValueError("Need two different words in one row to rule out order one")
    if size == 50_000:
        print(seed, "inverse" if skew else "uniform", sample, sep="\t", file=sys.stderr)
    (folder / "text").write_bytes(buf.tobytes())
    left = folder / "left"
    report = subprocess.check_output(
        [folder / "extend", folder / "text", "3", left], text=True
    )
    after = int(report.splitlines()[1].split()[1])
    rem = read(left)
    final = finish(rem, 3, absolute=False)[0].total() if rem else 0
    pair = (
        "ambiguous"
        if witness(short)
        else "forced"
        if not after
        else subprocess.check_output(
            [folder / "pairs", folder / "text"], text=True
        ).strip()
    )
    print(
        seed,
        size,
        len(buf) - size - 2,
        "inverse" if skew else "uniform",
        sum(vocab),
        after,
        pair,
        rem.total(),
        final,
        sep="\t",
        flush=True,
    )


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        names = lexicon()
        if len(set(names)) != V + 1:
            raise ValueError("Unexpected vocabulary")
        build(root / "extend", program="extend.cpp")
        build(root / "pairs", program=str(HERE.resolve() / "pairs.cpp"))
        print(
            "seed\trows\ttokens\tdraw\tobserved_words\tafter_singletons\tpairs\tafter_triple_keys\tafter_equations"
        )
        for size in (50_000, 300_000):
            for seed in range(3):
                for skew in (False, True):
                    trial(root, seed, size, names, skew=skew)
