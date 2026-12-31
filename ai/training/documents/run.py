"""Compare a sentence and its entire source document as units of alignment."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import chain, combinations
from pathlib import Path
from random import Random
from sys import intern
from typing import TYPE_CHECKING

from ai.training.meaning.run import equal_overlap, probes

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.meaning.run import Probe

type Document = list[list[str]]
type Row = dict[str, int]
type Index = dict[str, list[tuple[int, int, int, Row]]]
type Scores = dict[str, Fraction]
type Trio = tuple[int, int, int]
type Question = tuple[str, list[str], bool, Trio, Scores, Scores]

ROOT = Path("tmp/symbols/brown")
OUTPUT = Path("tmp/symbols/documents")
GROUPS = ("total", "kind", "near", "linked", "opposite", "associated")
# (a, b) and (c, d) are the two intended pairs in every quartet.
QUESTIONS = [(i, i ^ 1, j) for i in range(4) for j in (i ^ 2, i ^ 3)]


def read_documents() -> list[Document]:
    """Keep the casefolded training stream, including punctuation, in document order."""
    documents: dict[str, Document] = defaultdict(list)
    with (
        (ROOT / "train.txt").open(encoding="utf-8") as rows,
        (ROOT / "train.ids").open(encoding="utf-8") as names,
    ):
        for name, row in zip(names, rows, strict=True):
            documents[name].append(list(map(intern, row.casefold().split())))
    return list(documents.values())


def shuffled(source: list[Document], mode: str, seed: int) -> list[Document]:
    """Permute evidence while preserving every document and sentence length."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable control permutations
    if mode == "line":
        return [[rng.sample(line, len(line)) for line in doc] for doc in source]
    if mode == "move":
        by_length: dict[int, list[list[str]]] = defaultdict(list)
        for doc in source:
            for line in doc:
                by_length[len(line)].append(line)
        for lines in by_length.values():
            rng.shuffle(lines)
        return [[by_length[len(line)].pop() for line in doc] for doc in source]

    words = [w for doc in source for line in doc for w in line]
    if mode == "global":
        rng.shuffle(words)
    elif mode == "inside":
        offset = 0
        for doc in source:
            end = offset + sum(map(len, doc))
            part = words[offset:end]
            rng.shuffle(part)
            words[offset:end] = part
            offset = end
    else:
        raise ValueError(mode)
    stream = iter(words)
    return [[[next(stream) for _ in line] for line in doc] for doc in source]


def index_units(
    documents: list[Document], wanted: set[str], scale: str
) -> tuple[Index, int]:
    """Store mass b at column L-j. Later shift by the index i of the probe."""
    units = [
        (n, unit)
        for n, doc in enumerate(documents)
        for unit in ([[line] for line in doc] if scale == "sentence" else [doc])
    ]
    length = max(
        len(unit) if scale == "steps" else sum(map(len, unit)) for _, unit in units
    )
    index: Index = defaultdict(list)
    for serial, (n, unit) in enumerate(units):
        columns = (
            [(s, w) for s, line in enumerate(unit) for w in line]
            if scale == "steps"
            else list(enumerate(chain.from_iterable(unit)))
        )
        positions: Row = {}
        for j, word in columns:
            positions[word] = positions.get(word, 0) | (1 << (length - j))
        for i, word in columns:
            if word in wanted:
                index[word].append((n % 2, serial, i, positions))
    return index, length


def align(index: Index, word: str, excluded: list[str]) -> tuple[Row, Row]:
    """Collect M(word, b) in even and odd documents separately."""
    halves: tuple[Row, Row] = ({}, {})
    for half, _, i, positions in index[word]:
        row = halves[half]
        for origin, bits in positions.items():
            row[origin] = row.get(origin, 0) | (bits << i)
    for row in halves:
        for origin in excluded:
            row.pop(origin, None)
    return halves


def bands(length: int) -> dict[str, int]:
    """Keep both signs within each absolute range. Bits for d and -d stay distinct."""
    masks: dict[str, int] = {}
    for low, upper in [(1, 4), (5, 16), (17, 64), (65, 256), (257, length)]:
        high = min(upper, length - 1)
        if high >= low or low == 1:
            side = (1 << (high - low + 1)) - 1
            name = f"{low}-{upper}" if low < 257 else "257+"
            masks[name] = (side << (length - high)) | (side << (length + low))
    return masks


def counts(values: list[int], masks: dict[str, int]) -> dict[str, int]:
    """Count origins, origins sharing any position, and matched cells in each band."""
    return {
        "origins": len(values),
        "witness": sum(map(bool, values)),
        "all": sum(map(int.bit_count, values)),
        **{
            label: sum((bits & mask).bit_count() for bits in values)
            for label, mask in masks.items()
        },
    }


def ratio(numerator: int, denominator: int) -> Fraction:
    """No observations give no evidence."""
    return Fraction(numerator, denominator) if denominator else Fraction(0)


def overlap(left: Row, right: Row) -> list[int]:
    """Keep a zero where an origin is shared without any matching positions."""
    return [bits & right[w] for w, bits in left.items() if w in right]


def compare(
    index: Index, words: list[str], masks: dict[str, int]
) -> dict[tuple[int, int], Scores]:
    """Compute six pair comparisons without consulting the answer orientation."""
    presence = [{unit for _, unit, _, _ in index[w]} for w in words]
    halves = [align(index, word, words) for word in words]
    rows = [
        {w: left.get(w, 0) | right.get(w, 0) for w in left.keys() | right.keys()}
        for left, right in halves
    ]
    sizes = [counts(list(row.values()), masks) for row in rows]
    local = {"local": masks["1-4"]}
    split_sizes = [
        counts([bits for row in pair for bits in row.values()], local)
        for pair in halves
    ]
    result: dict[tuple[int, int], Scores] = {}
    for i, j in combinations(range(4), 2):
        freq = [len(index[words[x]]) for x in (i, j)]
        shared = counts(overlap(rows[i], rows[j]), masks)
        scores = {
            "frequency": ratio(min(freq), max(freq)),
            "presence": ratio(
                len(presence[i] & presence[j]), len(presence[i] | presence[j])
            ),
        }
        for name, total in shared.items():
            base = "origins" if name == "witness" else name
            scores[name] = ratio(total, sizes[i][base] + sizes[j][base] - shared[base])
        for label, flip in [("same", 0), ("cross", 1)]:
            both = counts(
                overlap(halves[i][0], halves[j][flip])
                + overlap(halves[i][1], halves[j][1 - flip]),
                local,
            )
            for key in ("all", "local"):
                matches = both[key]
                scores[f"{label}-{key}"] = ratio(
                    matches, split_sizes[i][key] + split_sizes[j][key] - matches
                )
        result[(i, j)] = result[(j, i)] = scores
    return result


def decisions(target: Scores, foil: Scores, *, missing: bool) -> dict[str, int]:
    """Score one question. An incomplete quartet yields eight ties."""
    verdicts = {
        name: 0 if missing else (value > foil[name]) - (value < foil[name])
        for name, value in target.items()
    }
    one = verdicts["presence"]
    verdicts["agree"] = one if one == verdicts["1-4"] else 0
    return verdicts


def percent(n: Counter[int]) -> str:
    """Give a tie or abstention half credit."""
    return f"{100 * (n[1] + n[0] / 2) / n.total():.2f}"


def raw(
    documents: list[Document], scale: str, quartets: list[Probe]
) -> Iterator[Question]:
    """Align all positions in the units under study."""
    index, length = index_units(
        documents, {w for _, words in quartets for w in words}, scale
    )
    masks = bands(length)
    if scale == "steps":
        masks["zero"] = 1 << length
    for kind, words in quartets:
        pairs = compare(index, words, masks)
        missing = any(not index[w] for w in words)
        for i, k, j in QUESTIONS:
            yield kind, words, missing, (i, k, j), pairs[(i, k)], pairs[(i, j)]


def matched(documents: list[Document], quartets: list[Probe]) -> Iterator[Question]:
    """Equalize occurrences per word when comparing documents and local positions."""
    wanted = {w for _, words in quartets for w in words}
    presence: dict[str, Counter[int]] = defaultdict(Counter)
    near: dict[str, Counter[tuple[str, int]]] = defaultdict(Counter)
    for d, doc in enumerate(documents):
        row = list(chain.from_iterable(doc))
        for i, word in enumerate(row):
            if word in wanted:
                presence[word][d] += 1
                for j in range(max(0, i - 4), min(len(row), i + 5)):
                    if i != j:
                        near[word][(row[j], i - j)] += 1
    for kind, words in quartets:
        size = [presence[w].total() for w in words]
        local = [
            Counter(
                {key: count for key, count in near[w].items() if key[0] not in words}
            )
            for w in words
        ]
        for i, k, j in QUESTIONS:
            n = min(size[i], size[k], size[j])
            answers = [
                {
                    "presence": equal_overlap(
                        presence[words[i]], size[i], presence[words[t]], size[t], n
                    ),
                    "1-4": equal_overlap(local[i], size[i], local[t], size[t], n),
                }
                for t in (k, j)
            ]
            yield kind, words, not all(size), (i, k, j), answers[0], answers[1]


def measure(
    documents: list[Document], condition: str, scale: str, quartets: list[Probe]
) -> None:
    """Report wins and ties, plus every decision for inspection."""
    queries = (
        matched(documents, quartets)
        if scale == "matched"
        else raw(documents, scale, quartets)
    )
    totals: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    with (OUTPUT / f"{condition}-{scale}.tsv").open("w", encoding="utf-8") as output:
        print(
            "group\tmeasure\tanchor\ttarget\tfoil\ttarget_score\tfoil_score\tverdict",
            file=output,
        )
        for kind, words, missing, (i, k, j), target, foil in queries:
            verdicts = decisions(target, foil, missing=missing)
            for name, verdict in verdicts.items():
                totals[(name, kind)][verdict] += 1
                totals[(name, "total")][verdict] += 1
                if kind == "linked" and j == i ^ 2:
                    totals[(name, "associated")][verdict] += 1
                print(
                    kind,
                    name,
                    words[i],
                    words[k],
                    words[j],
                    target.get(name, ""),
                    foil.get(name, ""),
                    verdict,
                    sep="\t",
                    file=output,
                )
    for (name, group), n in totals.items():
        if group == "total":
            scores = [percent(totals[(name, g)]) for g in GROUPS]
            print(condition, scale, name, n[1], n[0], n[-1], *scores, flush=True)


def main() -> None:
    """Evaluate original text and negative controls."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--matched", action="store_true", help="Run the faster equal-count study alone."
    )
    parser.add_argument(
        "--replication", action="store_true", help="Use the second set of quartets."
    )
    args = parser.parse_args()
    quartets = probes("replication.txt" if args.replication else "probes.txt")
    prefix = "replication-" if args.replication else ""
    scales = ("matched",) if args.matched else ("sentence", "document", "steps")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    source = read_documents()
    print("condition unit measure wins ties losses", *GROUPS)
    for scale in scales:
        measure(source, f"{prefix}observed", scale, quartets)
    modes = ["move", "inside", "global"]
    if args.matched:
        modes.append("line")
    for seed in range(args.repeats):
        for mode in modes:
            altered = shuffled(source, mode, seed)
            for scale in scales:
                measure(altered, f"{prefix}{mode}-{seed}", scale, quartets)


if __name__ == "__main__":
    main()
