"""Exercise exact prefix search by enumerating all questions on tiny inputs."""

from __future__ import annotations

import subprocess
import unittest
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index
from ai.training.completion.index import build as build_index

from .run import METHODS, MISSING, Response, build, decode, encode

type Sequence = tuple[int, ...]
type Proposal = tuple[int, Sequence, frozenset[int]]
type Examples = tuple[tuple[int, Sequence], ...]


def contains(rows: Examples, words: Sequence) -> bool:
    """Check contiguity in each row with exactly one terminal position."""
    return any(
        (*row, 0)[i : i + len(words)] == words
        for _, row in rows
        for i in range(len(row) + 1)
    )


def observations(
    rows: Examples, prefix: Sequence, cols: Sequence
) -> list[tuple[int, int]]:
    """List all occurrences of the selected subset and their next tokens."""
    return [
        (doc, (*row, 0)[i])
        for doc, row in rows
        for i in range(max(cols), len(row) + 1)
        if all(row[i - d] == prefix[-d] for d in cols)
    ]


@lru_cache(maxsize=512)
def exhaustive(rows: Examples, prefix: Sequence, rule: str) -> Proposal:
    """Try complete membership vectors in descending order, no greedy steps."""
    if rule == "reverse":
        return exhaustive(rows, (*prefix[:-3][::-1], *prefix[-3:]), "all")
    if rule == "both":
        e = exhaustive(rows, prefix, "even")
        o = exhaustive(rows, prefix, "odd")
        return e if e[0] == o[0] else exhaustive(rows, prefix, "three")
    if rule == "keep":
        three = exhaustive(rows, prefix, "three")
        full = exhaustive(rows, prefix, "all")
        return three if not full[1] or three[0] in full[2] else full
    distances = [
        d
        for d in range(1, len(prefix) + 1)
        if d <= 3
        or rule in {"literal", "suffix", "all"}
        or (rule == "odd" and d % 2)
        or (rule == "even" and not d % 2)
    ]
    for flags in product((True, False), repeat=len(distances)):
        subset = tuple(d for d, keep in zip(distances, flags, strict=True) if keep)
        if not subset or (rule in {"suffix", "literal"} and len(subset) != max(subset)):
            continue
        hits = observations(rows, prefix, subset)
        docs: dict[int, set[int]] = defaultdict(set)
        for doc, w in hits:
            docs[w].add(doc)
        counts = Counter(w for _, w in hits if rule == "literal" or len(docs[w]) >= 2)
        if counts:
            return counts.most_common(1)[0][0], subset, frozenset(docs)
    return (
        Counter(w for _, row in rows for w in row).most_common(1)[0][0],
        (),
        frozenset(),
    )


def oracle(rows: Examples, prefix: Sequence, rule: str, n: int, limit: int) -> Response:
    """Generate on the writer's own predictions and audit carry directly."""
    result = Response(
        n, rule, contains(rows, prefix), copied=False, tokens=[], masks=[], carried=[]
    )
    for i in range(limit):
        word, cols, _ = exhaustive(rows, prefix, rule)
        carry = False
        if rule == "all" and i:
            next_cols = (1, *(d + 1 for d in result.masks[-1]))
            hits = observations(rows, prefix, next_cols)
            carry = any(a != b and u == v for a, u in hits for b, v in hits)
        result.tokens.append(word)
        result.carried.append(carry)
        result.masks.append(cols)
        if not word:
            break
        prefix = (*prefix, word)
    result.copied = contains(rows, tuple(result.tokens))
    return result


def fixture(
    root: Path,
    rows: list[str],
    docs: list[int],
    prompts: list[tuple[str, ...]],
    length: int,
) -> None:
    """Compare words, Collections, carry, boundary and copy flags exactly."""
    train = root / "sample.txt"
    docfile = root / "sample.ids"
    folder = root / "index"
    train.write_text("".join(f"{line}\n" for line in rows), encoding="utf-8")
    docfile.write_text("".join(f"{d}\n" for d in docs), encoding="utf-8")
    build_index(train, folder)
    index = Index(folder)
    data = tuple(
        (d, tuple(index.encode(r.split()))) for d, r in zip(docs, rows, strict=True)
    )
    wire = "".join(f"{i} {encode(index, p)}\n" for i, p in enumerate(prompts))
    result = subprocess.run(
        [str(root / "write"), str(folder), str(docfile), str(length)],
        input=wire,
        text=True,
        check=True,
        capture_output=True,
    )
    replies = [decode(line) for line in result.stdout.splitlines()]
    if len(replies) != len(METHODS) * len(prompts):
        raise AssertionError("Wrong number of replies")
    for i, reply in enumerate(replies):
        q, method = divmod(i, len(METHODS))
        prefix = tuple(w if w > 0 else MISSING for w in index.encode(prompts[q]))
        expected = oracle(data, prefix, METHODS[method], q, length)
        if reply != expected:
            raise AssertionError((prefix, expected, reply))


class TestWrite(unittest.TestCase):
    """Compare the sparse search to an independent literal reference."""

    @staticmethod
    def test_complete() -> None:
        """Check all rules on all four-place prompts including unseen words."""
        rows = [
            "a b c a a a a",
            "a b a b a",
            "b b c b a a",
            "b c a a b b",
            "b a a a c",
            "a b c b b c a",
            "a a a",
            "b b",
            "c",
            "a b c b b c a",
            "a a b c c",
            "a b b b a c",
            "c c c b a",
            "a a a a a a",
        ]
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root / "write")
            docs = [0, 0, 2, 3, 4, 4, 1, 2, 1, 5, 5, 0, 1, 0]
            fixture(root, rows, docs, list(product(("a", "b", "x"), repeat=4)), 3)
            fixture(
                root,
                rows,
                docs,
                [("b", "x", "c", "a", "b"), ("c", "a", "a", "b", "a"), ("x",)],
                6,
            )
            fixture(root, rows, [1] * len(rows), [("a", "b"), ("x",)], 3)

    @staticmethod
    def test_large_projection() -> None:
        """Cover the implicit-list and cache paths with more than 16,384 uses."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root / "write")
            rows = ["x a b c d"] * 8193 + ["y a b c e"] * 8193
            fixture(
                root,
                rows,
                [0, 1] * 8193,
                [("y", "a", "b", "c"), ("x", "a", "b", "c"), ("a", "b", "c")],
                1,
            )
