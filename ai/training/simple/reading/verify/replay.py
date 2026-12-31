"""Rebuild the numeric role decisions directly from paired introductions."""

from __future__ import annotations

import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import TextIO

ROOT = Path("tmp/symbols/simple")
RESULTS = ROOT / "reading" / "positions"
OUTPUT = ROOT / "reading" / "verify"
RULES = ("actual", "crossed", "ordinal")
type Word = tuple[int, str]
type Window = tuple[Word, ...]
type Edge = tuple[Word, Word]
type Unordered = Counter[tuple[str, str]]
type Matrix = tuple[int, int, int, int]
type Records = dict[tuple[int, str], tuple[int, ...]]


class Windows(NamedTuple):
    """Only signed word positions are visible at scoring time."""

    first: Window
    second: Window | None
    earlier: Window
    later: Window


class Example(NamedTuple):
    """Store the correct column apart from the four visible contexts."""

    row: int
    windows: Windows
    answer: int
    positions: tuple[int, int | None, int, int]


def order(*parts: object) -> bytes:
    """Compare raw digest bytes in the study's shuffled order."""
    return sha256("\t".join(map(str, ("simple-read-v1", *parts))).encode()).digest()


def pages(split: str) -> Iterator[tuple[int, list[str], list[str]]]:
    """Read the clean introductions in the equal-title cohort."""
    clean = iter(map(int, (ROOT / f"{split}.clean").read_bytes().splitlines()))
    wanted = next(clean, None)
    with (
        (ROOT / f"{split}.simple.txt").open("rb") as simple,
        (ROOT / f"{split}.en.txt").open("rb") as ordinary,
    ):
        for index, lines in enumerate(zip(simple, ordinary, strict=True)):
            if index != wanted:
                continue
            wanted = next(clean, None)
            left, right = (
                line.decode().casefold().removesuffix("\n") for line in lines
            )
            if left and right and not set("□⟦⟧").intersection(left + right):
                yield index, left.split(" "), right.split(" ")
    if wanted is not None:
        raise ValueError(f"Unmatched clean row {wanted} in {split}")


def unique(line: list[str]) -> dict[str, int]:
    """Find the positions of the ASCII four-digit singletons."""
    counts = Counter(line)
    return {
        word: i
        for i, word in enumerate(line)
        if len(word) == 4 and word.isascii() and word.isdecimal() and counts[word] == 1
    }


def context(line: list[str], origin: int, stop: int) -> Window:
    """Keep the original displacements when withholding all digit-bearing tokens."""
    return tuple(
        (i - origin, line[i])
        for i in range(max(0, origin - 6), min(len(line), stop))
        if i != origin and not any(map(str.isdigit, line[i]))
    )


def example(
    row: int,
    simple: list[str],
    ordinary: list[str],
    targets: tuple[int, int | None],
    columns: tuple[int, int],
) -> Example:
    """Place ordinary columns in text order and hide both numbers."""
    p, q = targets
    first, last = sorted(columns)
    windows = Windows(
        context(simple, p, p),
        None if q is None else context(simple, q, q),
        context(ordinary, first, first + 7),
        context(ordinary, last, last + 7),
    )
    return Example(row, windows, int(columns[0] > columns[1]), (p, q, first, last))


def pairs(split: str) -> Iterator[Example]:
    """Choose two unique shared origins, then restore their Simple order."""
    for row, simple, ordinary in pages(split):
        left = unique(simple)
        right = unique(ordinary)
        shared = left.keys() & right.keys()
        if len(shared) < 2:
            continue
        key = f"{split}.same.{row}"
        ordered = sorted(shared, key=lambda word: order("training", key, right[word]))
        x, y = sorted(ordered[:2], key=left.__getitem__)
        yield example(row, simple, ordinary, (left[x], left[y]), (right[x], right[y]))


def training() -> tuple[list[Example], list[Example]]:
    """Select one pair per article and separate the two training halves."""
    halves: tuple[list[Example], list[Example]] = ([], [])
    with (OUTPUT / "origins.tsv").open("w", encoding="utf-8") as dest:
        print("row", "half", "p", "q", "i", "j", "answer", sep="\t", file=dest)
        for part in pairs("train"):
            half = order("half", f"train.same.{part.row}")[-1] & 1
            halves[half].append(part)
            print(
                part.row, "AB"[half], *part.positions, part.answer, sep="\t", file=dest
            )
    return halves


def queries(split: str) -> Iterator[Example]:
    """Find the first Simple mention and sample one eligible exchange per page."""
    for row, simple, ordinary in pages(split):
        if len(ordinary) > 192:
            continue
        candidates = unique(ordinary)
        choices = [
            (
                order("site", f"{split}.same.{row}", p, candidates[x], j),
                p,
                candidates[x],
                j,
            )
            for p, x in enumerate(simple[:36])
            if x in candidates and x not in simple[:p]
            for y, j in candidates.items()
            if x != y and y not in simple[:p]
        ]
        if choices:
            _, p, i, j = min(choices)
            yield example(
                row, simple, ordinary, (p, unique(simple).get(ordinary[j])), (i, j)
            )


def observe(
    articles: Iterable[Example], rule: str, anywhere: Unordered | None = None
) -> Counter[Edge]:
    """Count each edge once for each article regardless of repeated contexts."""
    counts: Counter[Edge] = Counter()
    for article in articles:
        first, second, earlier, later = article.windows
        if second is None:
            raise ValueError("Two origins required")
        flip = {"actual": article.answer, "crossed": 1 - article.answer, "ordinal": 0}[
            rule
        ]
        a, b = (later, earlier) if flip else (earlier, later)
        edges = set(product(first, a)) | set(product(second, b))
        counts.update(edges)
        if anywhere is not None:
            anywhere.update({(x, y) for (_, x), (_, y) in edges})
    return counts


def digest(counts: Counter[Edge]) -> str:
    """Summarize every counted observation in signed offset order."""
    fingerprint = sha256()
    for edge in sorted(counts):
        (i, x), (j, y) = edge
        fingerprint.update(f"{i}\t{x}\t{j}\t{y}\t{counts[edge]}\n".encode())
    return fingerprint.hexdigest()


def vertices(edges: Iterable[Edge]) -> int:
    """Count all incident vertices on the two sides of the graph."""
    return sum(len(set(column)) for column in zip(*edges, strict=True))


def cell(
    source: Window | None,
    target: Window,
    counts: Counter[Edge],
    rule: str,
    anywhere: Unordered | None,
) -> dict[str, int]:
    """Compute a single entry of each score matrix."""
    if source is None:
        return {}
    hits = [edge for edge in product(source, target) if counts[edge] >= 2]
    if anywhere is None:
        return {rule: vertices(hits)}
    signed = {i for i, x in source if (i, x) in target}
    run = 0
    while -run - 1 in signed:
        run += 1
    overlap = Counter(x for _, x in source) & Counter(y for j, y in target if j < 0)
    return {
        rule: vertices(hits),
        "forward": len({left for left, _ in hits}),
        "back": len({right for _, right in hits}),
        "pairs": len(hits),
        "one_article": vertices(e for e in product(source, target) if e in counts),
        "equal_mass": vertices(e for e in hits if e[0][1] == e[1][1]),
        "changed_mass": vertices(e for e in hits if e[0][1] != e[1][1]),
        "letters": vertices(e for e in hits if e[0][1].isalpha() and e[1][1].isalpha()),
        "anywhere": vertices(
            e for e in product(source, target) if anywhere[(e[0][1], e[1][1])] >= 2
        ),
        "signed": len(signed),
        "mirror": sum((-i, x) in target for i, x in source),
        "continuous": run,
        "unordered": overlap.total(),
    }


def scores(
    windows: Windows, counts: Counter[Edge], rule: str, anywhere: Unordered | None
) -> Iterator[tuple[str, Matrix]]:
    """Evaluate all four pairings, marking missing rows separately."""
    first, second, earlier, later = windows
    a, b, c, d = (
        cell(x, y, counts, rule, anywhere)
        for x, y in product((first, second), (earlier, later))
    )
    for key, value in a.items():
        yield key, (value, b[key], c.get(key, -1), d.get(key, -1))


def baselines(article: Example) -> Iterator[tuple[str, Matrix]]:
    """Use only positions relative to the start of each opening."""
    p, q, i, j = article.positions
    yield "first", (1, 0, -1, -1) if q is None else (1, 0, 0, 1)
    yield (
        "nearest",
        (
            512 - abs(p - i),
            512 - abs(p - j),
            -1 if q is None else 512 - abs(q - i),
            -1 if q is None else 512 - abs(q - j),
        ),
    )


def extensions(
    a_counts: Counter[Edge], b: list[Example], accepted: dict[int, int]
) -> Iterator[tuple[str, Counter[Edge]]]:
    """Reuse all accepted cases under the four assignments, then reveal all B."""
    selected = [e for e in b if e.row in accepted]
    inferred = [e._replace(answer=accepted[e.row]) for e in selected]
    for name, articles, assignment in (
        ("second", inferred, "actual"),
        ("opposite", inferred, "crossed"),
        ("by_order", selected, "ordinal"),
        ("revealed", selected, "actual"),
        ("all_correct", b, "actual"),
    ):
        combined = observe(articles, assignment)
        combined.update(a_counts)
        yield name, combined


def mutual(matrix: Matrix) -> int:
    """Require the weaker winning edge to beat the stronger alternative edge."""
    a, b, c, d = matrix
    if min(a, d) > max(b, c):
        return 0
    if min(b, c) > max(a, d):
        return 1
    return -1


def evaluate(
    dest: TextIO,
    queries: list[Example],
    counts: Counter[Edge],
    rule: str,
    anywhere: Unordered | None = None,
) -> None:
    """Record the score matrices for one pass over the development queries."""
    for query in queries:
        for key, matrix in scores(query.windows, counts, rule, anywhere):
            print(query.row, key, *matrix, sep="\t", file=dest)


def replay() -> None:
    """Recompute every B decision and the development comparisons."""
    OUTPUT.mkdir(exist_ok=True, parents=True)
    a, b = training()
    dev = list(queries("dev"))
    print(f"A {len(a)}, B {len(b)}, dev {len(dev)}")
    with (
        (OUTPUT / "training.tsv").open("w", encoding="utf-8") as training_out,
        (OUTPUT / "dev.tsv").open("w", encoding="utf-8") as dev_out,
    ):
        print("row\trule\ta\tb\tc\td\tdecision\tanswer", file=training_out)
        print("row\trule\ta\tb\tc\td", file=dev_out)
        accepted: dict[int, int] = {}
        for query in dev:
            for key, matrix in baselines(query):
                print(query.row, key, *matrix, sep="\t", file=dev_out)
        for rule in RULES:
            anywhere: Unordered | None = Counter() if rule == "actual" else None
            counts = observe(a, rule, anywhere)
            (OUTPUT / f"{rule}.digest").write_text(
                digest(counts) + "\n", encoding="ascii"
            )
            print(
                rule,
                "edges",
                len(counts),
                "supported",
                sum(v >= 2 for v in counts.values()),
            )
            for article in b:
                for key, matrix in scores(article.windows, counts, rule, anywhere):
                    decision = mutual(matrix)
                    if key == "actual" and decision >= 0:
                        accepted[article.row] = decision
                    print(
                        article.row,
                        key,
                        *matrix,
                        decision,
                        article.answer,
                        sep="\t",
                        file=training_out,
                    )
            evaluate(dev_out, dev, counts, rule, anywhere)
            if rule == "actual":
                for key, extra in extensions(counts, b, accepted):
                    evaluate(dev_out, dev, extra, key)
                    del extra
            del counts


def records(path: Path) -> tuple[list[str], Records]:
    """Read the scores to compare, checking the row and rule identifiers."""
    result: Records = {}
    with path.open(encoding="utf-8") as src:
        rows = csv.reader(src, delimiter="\t")
        header = next(rows)
        for index, rule, *entries in rows:
            key = int(index), rule
            if key in result:
                raise ValueError(f"Duplicate {key} at {path}")
            result[key] = tuple(map(int, entries))
    return header, result


def compare() -> None:
    """Reject conflicting scores or missing cases in the original outputs."""
    for name in ("origins.tsv", *(f"{rule}.digest" for rule in RULES)):
        if (OUTPUT / name).read_bytes().strip() != (
            RESULTS / name
        ).read_bytes().strip():
            raise ValueError(f"Origins or observations differ in {name}")
        print(name, "identical")
    for name in ("training.tsv", "dev.tsv"):
        check_table(OUTPUT / name, RESULTS / name)


def check_table(rebuilt: Path, original: Path) -> None:
    """Compare all fields, rejecting even a single extra line."""
    fields, expected = records(rebuilt)
    other, actual = records(original)
    if fields != other:
        raise ValueError(f"Fields differ for {original} {fields} vs {other}")
    for key in sorted(expected.keys() | actual.keys()):
        if expected.get(key) != actual.get(key):
            raise ValueError(
                f"{original} {key} {expected.get(key)} vs {actual.get(key)}"
            )
    print(original.name, len(expected), "identical")


if __name__ == "__main__":
    replay()
    compare()
