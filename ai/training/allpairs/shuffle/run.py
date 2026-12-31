"""Test relative reconstruction on permutations of two full training collections."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.allpairs.recover.invert import observe
from ai.training.allpairs.recover.residual import finish, generate, read
from ai.training.allpairs.recover.run import HERE, SCRATCH, build, confirm
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from ai.training.allpairs.recover.invert import Row


def witness(rows: Counter[Row]) -> bool:
    """Exchange four short rows without changing any signed pair count."""
    right: dict[int, set[int]] = defaultdict(set)
    left: dict[int, set[int]] = defaultdict(set)
    for r in rows:
        if len(r) == 2:
            a, b = r
            right[a].add(b)
            left[b].add(a)
    for r in rows:
        if len(r) != 3:
            continue
        a, b, c = r
        if not rows[(b,)]:
            continue
        for x in (right[a] & left[c]) - {b}:
            before = [r, (a, x), (x, c), (b,)]
            after = [(a, x, c), (a, b), (b, c), (x,)]
            if Counter(before) <= rows:
                if Counter(before) == Counter(after) or observe(before, 2) != observe(
                    after, 2
                ):
                    raise ValueError("Invalid exchange")
                return True
    return False


def run(corpus: str, out: Path) -> None:
    """Check each permutation against the relative reconstruction procedure."""
    if confirm(ROOT / corpus) != (HERE / f"{corpus}.sha256").read_text():
        raise ValueError("Unexpected input")
    data = array("I", (ROOT / corpus / "index/text").read_bytes())
    lengths = []
    start = 2
    for i in range(2, len(data)):
        if not data[i]:
            lengths.append(i - start)
            start = i + 1
    for mode in ["global", "within"]:
        for seed in range(5):
            rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible permutations
            words = [w for w in data if w]
            if mode == "global":
                rng.shuffle(words)
            bag: Counter[Row] = Counter()
            start = 0
            buf = array("I", [0, 0])
            for length in lengths:
                new = words[start : start + length]
                if mode == "within":
                    rng.shuffle(new)
                start += length
                buf.extend(new)
                buf.append(0)
                bag[tuple(new)] += 1
            if Counter(buf) != Counter(data):
                raise ValueError("Tokens changed")
            (out / "text").write_bytes(buf.tobytes())
            generate(out / "text", 3, out / "left")
            rem = read(out / "left")
            n = finish(rem, 3, absolute=False)[0].total() if rem else 0
            print(
                corpus,
                mode,
                seed,
                int(witness(bag)),
                rem.total(),
                n,
                sep="\t",
                flush=True,
            )


if __name__ == "__main__":
    build(SCRATCH / "extend", program="extend.cpp")
    print("corpus\tshuffle\tseed\tpair_ambiguity_found\tafter_keys\tafter_equations")
    with TemporaryDirectory() as folder:
        for name in ("brown", "books"):
            run(name, Path(folder))
