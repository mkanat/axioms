"""Held placements, frozen choice maps and anonymous review packets."""

from __future__ import annotations

import csv
from collections import defaultdict
from functools import cache
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from .encode import BASE, HERE, WORK, digest

if TYPE_CHECKING:
    from pathlib import Path


class Pair(NamedTuple):
    """A word mapping scored without a target sentence."""

    a: str
    b: str
    left: int
    right: int
    shared: int


class Use(NamedTuple):
    """Sentence and token numbers in the prepared split."""

    doc: str
    row: int
    pos: int
    tokens: tuple[str, ...]

    def display(self, b: str) -> str:
        """Show the judge the whole sentence with the proposed word marked."""
        t = list(self.tokens)
        t[self.pos] = f"[[{b}]]"
        return " ".join(t)

    def code(self) -> str:
        """Calculate a stable priority for a position across all proposals."""
        return digest(f"first/{self.doc}/{self.row}/{self.pos}")


class Training(NamedTuple):
    """Only the novelty examiner uses these occurrence indexes."""

    sentences: set[tuple[str, ...]]
    adjacent: set[tuple[str, str]]
    triples: set[tuple[str, str, str]]


@cache
def train() -> Training:
    """Keep the original supplied row boundaries."""
    sentences = {
        tuple(s.casefold().split())
        for s in (BASE / "train.txt").read_text().splitlines()
    }
    return Training(
        sentences,
        {e for t in sentences for e in pairwise(t)},
        {e for t in sentences for e in zip(t, t[1:], t[2:], strict=False)},
    )


def novelty(u: Use, b: str) -> str:
    """2, 1 or 0 new edges, or exactly the observed frame."""
    training = train()
    left, right = u.tokens[u.pos - 1].casefold(), u.tokens[u.pos + 1].casefold()
    if (left, b, right) in training.triples:
        return "seen"
    return str(
        int((left, b) not in training.adjacent)
        + int((b, right) not in training.adjacent)
    )


@cache
def held(split: str) -> dict[str, list[Use]]:
    """Group every eligible occurrence by the supplied original Mass."""
    text = (BASE / f"{split}.txt").read_text().splitlines()
    docs = (BASE / f"{split}.ids").read_text().splitlines()
    if set(docs) & set((BASE / "train.ids").read_text().splitlines()):
        raise ValueError("Document leakage")
    out: dict[str, list[Use]] = defaultdict(list)
    for j, (line, doc) in enumerate(zip(text, docs, strict=True)):
        tokens = tuple(line.split())
        if (
            not 6 <= len(tokens) <= 45
            or tuple(s.casefold() for s in tokens) in train().sentences
        ):
            continue
        for i in range(1, len(tokens) - 1):
            if tokens[i].isalpha():
                out[tokens[i].casefold()].append(Use(doc, j, i, tokens))
    return {x: sorted(rows, key=Use.code) for x, rows in out.items()}


@cache
def vocab() -> dict[int, str]:
    """Return the training IDs used by the compiled matrix."""
    return {
        int(i): w
        for i, w, _ in (
            s.split() for s in (WORK / "masses.tsv").read_text().splitlines()
        )
    }


@cache
def frequency() -> dict[str, int]:
    """Count occurrences, including at edges."""
    return {
        w: int(n)
        for _, w, n in (
            s.split() for s in (WORK / "masses.tsv").read_text().splitlines()
        )
    }


def table(path: Path) -> list[dict[str, str]]:
    """Read a TSV with header."""
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


@cache
def choices(rep: str) -> dict[tuple[str, str], Pair]:
    """Each proposal was scored against the entire allowed vocabulary."""
    ids = vocab()
    data = {}
    for s in (WORK / f"{rep}.tsv").read_text().splitlines()[1:]:
        a, b, m, x, y, c = map(int, s.split())
        if b:
            data[(ids[a], ("dir", "union", "balanced")[m])] = Pair(
                ids[a], ids[b], x, y, c
            )
    return data


HEADER = "check split doc row index a b count_a count_b size_a size_b shared novelty id"


def record(name: str, split: str, u: Use, p: Pair, shown: dict[str, str]) -> str:
    """One method-by-use question, deduplicated for the reviewer only."""
    text = u.display(p.b)
    k = digest(text)[:20]
    if shown.setdefault(k, text) != text:
        raise ValueError("Digest collision")
    return (
        "\t".join(
            map(
                str,
                (
                    name,
                    split,
                    u.doc,
                    u.row,
                    u.pos,
                    p.a,
                    p.b,
                    frequency()[p.a],
                    frequency()[p.b],
                    p.left,
                    p.right,
                    p.shared,
                    novelty(u, p.b),
                    k,
                ),
            )
        )
        + "\n"
    )


def save(stage: str, rows: list[str], shown: dict[str, str], packets: int) -> None:
    """Separate grading from selection."""
    path = WORK / stage
    path.mkdir(exist_ok=True, parents=True)
    (HERE / f"{stage}.tsv").write_text("\t".join(HEADER.split()) + "\n" + "".join(rows))
    words = sorted(shown, key=lambda k: digest(stage + "/" + k))
    print(stage, len(rows), len(words))
    for j in range(packets):
        keys = words[j::packets]
        (path / f"p{j}").write_text(
            "".join(f"{i // 10:03}.{i % 10} {shown[k]}\n" for i, k in enumerate(keys))
        )
        print(j, len(keys))
