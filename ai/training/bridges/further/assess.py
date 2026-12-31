"""Compare marked words in new passages, with no pairing labels on display."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.further.discover import WORK, load
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.sets import EDGES, read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.sets import Link

BLIND = WORK / "blind"
GRADES = Path(__file__).with_name("ratings.tsv")
BATCHES = 24


class Passage(NamedTuple):
    """One marked use and its provenance."""

    book: str
    row: int
    position: int
    text: str


def limits() -> dict[str, set[str]]:
    """Require one use of the new word without identifying the alignment."""
    roots = read()
    return {
        w: set(g.words).union(roots[g.row.first].words, roots[g.row.second].words)
        for g in load("agree")
        for w in g.words
    }


def marked(
    words: list[str], skip: dict[str, set[str]]
) -> Iterator[tuple[str, int, str]]:
    """Read the original tokens and delimit passages at observed marks."""
    i = 0
    for j, w in enumerate(words):
        if w not in {".", "?", "!"}:
            continue
        start = i
        i = j + 1
        if not 6 <= i - start <= 26:
            continue
        original = words[start:i]
        sequence = [v.casefold() for v in original]
        wanted = skip.keys() & sequence
        if not wanted or not 5 <= sum(v[0].isalpha() for v in sequence) <= 22:
            continue
        for x in wanted:
            if sum(v in skip[x] for v in sequence) != 1:
                continue
            k = sequence.index(x)
            edited = original.copy()
            edited[k] = f"[{edited[k]}]"
            yield x, start + k, " ".join(edited)


def extract() -> None:
    """Find the first suitable passage in each book, then choose a book by digest."""
    t = Index(PG / "index")
    books = Books.find(t)
    end = stops(t, books)[100]
    vocabulary = limits()
    best: dict[str, tuple[str, Passage]] = {}
    start_row = t.row(books.starts[books.cut])
    with (PG / "train.txt").open(encoding="utf-8") as stream:
        current = islice(stream, start_row, None)
        row = start_row
        for j in range(books.cut, end):
            book = books.ids[j]
            seen: set[str] = set()
            for _ in range(t.row(books.starts[j + 1]) - row):
                for w, p, text in marked(next(current).split(), vocabulary):
                    if w in seen:
                        continue
                    seen.add(w)
                    rank = key(f"passage/{w}/{book}")
                    if w not in best or rank < best[w][0]:
                        best[w] = rank, Passage(book, row, p, text)
                row += 1
    with (WORK / "contexts.tsv").open("w", encoding="utf-8") as f:
        for w, (_, item) in sorted(best.items()):
            print(w, *item, sep="\t", file=f)
    print(
        "words shown",
        len(best),
        "of",
        len(vocabulary),
        "books",
        len({p.book for _, p in best.values()}),
    )


def passages() -> dict[str, Passage]:
    """Restore the exact tokenized displays."""
    result = {}
    with (WORK / "contexts.tsv").open(encoding="utf-8") as f:
        for line in f:
            w, book, row, p, text = line.strip().split("\t")
            result[w] = Passage(book, int(row), int(p), text)
    return result


class Item(NamedTuple):
    """Two uses prepared without the assignment of proposed partners."""

    group: int
    edge: Link
    a: str
    b: str

    def label(self) -> str:
        """Bind both passages to the stored grades."""
        return key(f"{self.a}\t{self.b}")

    def show(self, judge: str) -> str:
        """Swap which member appears first across two judgments."""
        label = self.label()
        a, b = self.a, self.b
        if (int(key("side" + label), 16) % 2 == 0) == (judge == "a"):
            a, b = b, a
        return f"{label}\t{a}\t{b}"


def items() -> list[Item]:
    """Prepare all combinations for which two passages exist."""
    texts = passages()
    result = []
    for n, g in enumerate(load("agree")):
        for i, j in EDGES:
            x, y = g.words[i], g.words[j]
            if x in texts and y in texts:
                result.append(Item(n, (i, j), texts[x].text, texts[y].text))
    if len({r.label() for r in result}) != len(result):
        raise ValueError("Duplicate comparison")
    return result


def batches(rows: list[Item], judge: str) -> dict[str, list[Item]]:
    """Ensure that repeated uses never reach the same session."""
    pool: dict[int, list[Item]] = defaultdict(list)
    for r in rows:
        pool[r.group].append(r)
    panels: dict[str, list[Item]] = {f"{judge}{i:02d}": [] for i in range(BATCHES)}
    for i in sorted(pool, key=lambda n: key(f"order/{judge}/{n}")):
        available = sorted(
            panels, key=lambda name: (len(panels[name]), key(f"{name}/{i}"))
        )
        for name, r in zip(available, pool[i], strict=False):
            panels[name].append(r)
    for name, values in panels.items():
        values.sort(key=lambda r: key(name + r.label()))
    return panels


def prepare(rows: list[Item]) -> None:
    """Write the anonymized packets for independent readers."""
    BLIND.mkdir(exist_ok=True)
    for judge in ("a", "b"):
        for name, part in batches(rows, judge).items():
            (BLIND / f"{name}.tsv").write_text(
                "".join(r.show(judge) + "\n" for r in part), encoding="utf-8"
            )
    print("comparisons", len(rows), "packets", BATCHES * 2)


def collect(rows: list[Item]) -> None:
    """Verify reader outputs and store the grades alone in the repository."""
    marks: dict[str, list[str]] = defaultdict(list)
    for judge in ("a", "b"):
        for name, part in batches(rows, judge).items():
            lines = (BLIND / f"{name}.txt").read_text(encoding="utf-8").splitlines()
            for item, line in zip(part, lines, strict=True):
                label, code = line.split()
                if label != item.label():
                    raise ValueError(f"Bad order in {name}")
                marks[label].append(code)
    with GRADES.open("w", encoding="utf-8") as f:
        for label, votes in sorted(marks.items()):
            print(label, *votes, sep="\t", file=f)


def ratings(rows: list[Item]) -> dict[str, tuple[str, str]]:
    """Check every identifier and label before scoring."""
    result = {}
    with GRADES.open(encoding="utf-8") as f:
        for line in f:
            label, a, b = line.split()
            for grade in (a, b):
                if len(grade) != 2 or grade[0] not in "SCOUX" or grade[1] not in "YNX":
                    raise ValueError("Unknown rating")
            if label in result:
                raise ValueError("Duplicate rating")
            result[label] = (a, b)
    if set(result) != {r.label() for r in rows}:
        raise ValueError("Wrong passages")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        extract()
        prepare(items())
    else:
        displays = items()
        if args.collect:
            collect(displays)
        checks = ratings(displays)
        print("read", len(checks))
        for i in range(2):
            print(
                "agree",
                sum(a[i] == b[i] for a, b in checks.values()),
                Counter((a[i], b[i]) for a, b in checks.values()),
            )
