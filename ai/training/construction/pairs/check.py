"""Measure adjacency novelty, near copies and repetition of successful frames."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import pairwise
from string import punctuation
from typing import TYPE_CHECKING

from ai.training.construction.pairs.blind import rows
from ai.training.construction.pairs.panel import WORK, corpus_rows
from ai.training.construction.pairs.score import LENGTH, UNIT, read_results

if TYPE_CHECKING:
    from ai.training.construction.engine import Row


def near(a: Row, b: Row) -> bool:
    """Check for at most one word insertion, deletion or substitution."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    for i, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return a[i + int(len(a) == len(b)) :] == b[i + 1 :]
    return True


def check() -> None:
    """Any row one word away must contain at least one of the two requested words."""
    cases = [
        (prefix, q, rule, tuple(s[:-1].split()))
        for prefix in ("", "follow_", "unit_", "length_")
        for q, rule, s, *_ in rows(WORK / f"{prefix}outputs.tsv")
    ]
    requested = {word for _, q, _, _ in cases for word in q.split()}
    absent = {link for *_, words in cases for link in pairwise(words)}
    candidates: dict[str, list[tuple[str, Row, Row]]] = defaultdict(list)
    for corpus, i, _, line in corpus_rows("train"):
        row = tuple(line.casefold().split())
        absent.difference_update(pairwise(row))
        narrow = row[:-1] if row[-1] in {".", "?", "!"} else row
        while row and not row[-1].strip(punctuation):
            row = row[:-1]
        if len(row) <= 16 and len(narrow) >= 4:
            for word in requested.intersection(row):
                candidates[word].append((f"{corpus}/{i}", narrow, row))
    matches: set[tuple[str, Row, str, bool]] = set()
    for prefix, q, rule, words in cases:
        a, b = q.split()
        target = (
            set()
            if rule in {"mass", "inside"}
            else {tuple(sorted((a, b), key=words.index))}
        )
        if absent.intersection(pairwise(words)) != target:
            raise ValueError(f"Unexpected novel links for {q} {rule}")
        for mass in (a, b):
            for source, narrow, broad in candidates[mass]:
                if near(words, broad) or near(words, narrow):
                    matches.add((prefix, words, source, near(words, narrow)))
    print(
        len(cases),
        "outputs",
        len({words for *_, words in cases}),
        "distinct word sequences",
    )
    for prefix, words, source, narrow in sorted(matches):
        print(
            "One edit",
            prefix,
            source,
            "both readings" if narrow else "broader only",
            *words,
        )


def templates() -> None:
    """Collapse the requested pair to one slot to count distinct exteriors."""
    for prefix, digest in (("unit_", UNIT), ("length_", LENGTH)):
        *_, results = read_results(prefix, digest)
        for rule in ("columns", "runs"):
            frames: Counter[str] = Counter()
            accepted: Counter[str] = Counter()
            for q, output in results[rule].items():
                words = output.text[:-1].split()
                i = min(words.index(w) for w in q.split())
                frame = " ".join((*words[:i], "[ ]", *words[i + 2 :])) + output.text[-1]
                frames[frame] += 1
                if output.coherent and output.relation:
                    accepted[frame] += 1
            print(
                prefix,
                rule,
                "distinct frames",
                len(frames),
                "both",
                sum(accepted.values()),
                "distinct accepted",
                len(accepted),
                "repeated",
                [(s, n) for s, n in accepted.items() if n > 1],
            )


if __name__ == "__main__":
    check()
    templates()
