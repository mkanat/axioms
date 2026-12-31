"""Source grouping and typed observations shared by the Voynich tests."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.check import SHA, parse
from ai.training.voynich.grammar import pieces

if TYPE_CHECKING:
    from collections.abc import Iterator

type Line = tuple[str, ...]
type Edge = tuple[str, str]
type Records = list[Locus]
type Rows = list[Line]
type Ranking = list[tuple[int, str]]
type Lists = dict[str, Ranking]
SOURCE = Path("tmp/voynich/ZL3b-n.txt")
WORK = Path("tmp/voynich/construct")
LIMIT = 10_000
CUTS = (100, 1000, LIMIT)
MAIN = tuple(f"s{i}" for i in range(5))
JOIN = tuple(f"j{i}" for i in range(5))
STRESS = ("M", "T")
PANELS = MAIN + JOIN + STRESS
START = "<"
END = ">"


@dataclass(frozen=True, slots=True)
class Locus:
    """Only the last field is available to the constructor."""

    name: str
    folio: str
    quire: str
    clear: bool
    line: Line

    @property
    def fold(self) -> int:
        """Co-locate the foldout pages and keep both faces of every leaf."""
        group = "f85" if self.folio in {"f85", "f86", "fRos"} else self.folio
        return int(sha256(group.encode()).hexdigest(), 16) % len(MAIN)


def read(path: Path, *, split: bool) -> Records:
    """Read P loci, preserving the pilot's two space conventions."""
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected ZL3b file. See the download instructions.")
    text = raw.decode("ascii")
    quire = dict(re.findall(r"^<([^.>]+)>.*?\$Q=(.)", text, re.MULTILINE))
    items = re.findall(r"^<([^>]+\.[^>]+)> *(.*)", text, re.MULTILINE)
    rows: Records = []
    for (name, body), (_, words) in zip(items, parse(text, split=split), strict=True):
        loc, kind = name.split(",")
        if kind[1] != "P":
            continue
        page = loc.split(".")[0]
        folio = re.split(r"[rv]", page)[0]
        clear = not re.search(r"[\[?,]|<->", re.sub(r"<![^>]*>", "", body))
        rows.append(Locus(name, folio, quire[page], clear, tuple(words)))
    if len(rows) != 4130 or len({row.name for row in rows}) != len(rows):
        raise ValueError("Incorrect locus inventory")
    return rows


def divide(path: Path, panel: str) -> tuple[Records, Records]:
    """Split before extracting any text relationships."""
    if panel not in PANELS:
        raise ValueError(panel)
    train: Records = []
    test: Records = []
    for row in read(path, split=panel not in JOIN):
        hidden = row.quire == panel if panel in STRESS else row.fold == int(panel[1])
        (test if hidden else train).append(row)
    return train, test


def lines(records: Records) -> Rows:
    """Strip all identifiers and annotations."""
    return [r.line for r in records]


def windows(row: Line, n: int) -> Iterator[Line]:
    """All consecutive intervals, with repeats."""
    for i in range(len(row) + 1 - n):
        yield row[i : i + n]


def cuts(word: str) -> Iterator[Edge]:
    """Start-anchored and End-anchored parts, never splitting an extended sign."""
    letters = pieces(word)
    for i in range(1, len(letters)):
        yield "".join(letters[:i]), "".join(letters[i:])


class Text:
    """Training observations only. A proposed edge is never added here."""

    def __init__(self, rows: Rows) -> None:
        """Build the matrices from the rows supplied by the caller."""
        self.rows = rows
        self.words = Counter(w for row in rows for w in row)
        self.pairs = Counter(e for row in rows for e in pairwise(row))
        self.triples = {t for row in rows for t in windows(row, 3)}
        self.distance_two = {(t[0], t[2]) for t in self.triples}
        self.letters = {w: pieces(w) for w in self.words}
        self.boundaries = {
            (self.letters[x][-2:], self.letters[y][:2]) for x, y in self.pairs
        }
        self.lengths = Counter(map(len, rows))
        self.begins = Counter(row[0] for row in rows)
        self.ends = Counter(row[-1] for row in rows)
        self.before = {(i, w) for row in rows for i, w in enumerate(row)}
        self.after = {(i, w) for row in rows for i, w in enumerate(reversed(row))}
        self.forms: Counter[Edge] = Counter()
        self.local: set[Line] = set()
        self.positions: set[tuple[str, int, str]] = set()
        for word, n in self.words.items():
            for edge in cuts(word):
                self.forms[edge] += n
            marked = (START, *self.letters[word], END)
            self.local.update(windows(marked, 3))
            self.positions.update(
                (a, j - i, marked[j])
                for i, a in enumerate(marked)
                for j in range(i + 1, len(marked))
            )

    def fits_word(self, word: str) -> bool:
        """Require every directed distance, including those involving either end."""
        marked = (START, *pieces(word), END)
        return all(
            (a, j - i, marked[j]) in self.positions
            for i, a in enumerate(marked)
            for j in range(i + 1, len(marked))
        )

    def fits_triples(self, word: str) -> bool:
        """Check each marked contiguous triple, including the end slots."""
        return all(t in self.local for t in windows((START, *pieces(word), END), 3))

    def fits_pair(self, x: str, y: str) -> bool:
        """Check both sides of the space in one observation."""
        return (self.letters[x][-2:], self.letters[y][:2]) in self.boundaries
