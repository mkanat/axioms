"""Read the independent authors' texts, preserving each experiment's unit of comparison."""

from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
ARCHIVE = HERE / "material"
WORK = Path("tmp/symbols/prose/prompts")
SETS = {
    "natural": (
        "advice",
        "conversation",
        "explain",
        "home",
        "narrative",
        "news",
        "reference",
        "reflection",
    ),
    "choice": ("letter", "number", "opposite", "order", "request", "sense"),
    "roster": ("arts", "family", "fantasy", "labs", "sports", "teams"),
}
type Words = tuple[str, ...]
TRIO = ("A", "B", "C")
SLOTS = range(3)


class Item(NamedTuple):
    """A family of related requests. Each family originates from one line."""

    topic: str
    line: int
    fields: Words

    @property
    def key(self) -> str:
        """Unique across topics."""
        return f"{self.topic}-{self.line:02}"


def fold(s: str) -> Words:
    """Match the writing study's token boundaries and case folding."""
    return tuple(w.casefold() for w in tokenize(s).split())


def key(*parts: object) -> str:
    """Use order-independent keys for blind packet preparation and fixed cuts."""
    return hashlib.sha256("\x1f".join(map(str, parts)).encode()).hexdigest()


def rows(kind: str) -> Iterator[Item]:
    """Open each original source file only once."""
    for topic in SETS[kind]:
        file = ARCHIVE / kind / f"{topic}.tsv"
        lines = file.read_text(encoding="utf-8").splitlines()
        if len(lines) != 12:
            raise ValueError((file, len(lines)))
        for n, row in enumerate(lines, 1):
            cells = tuple(row.split("\t"))
            if len(cells) != {"natural": 2, "choice": 4, "roster": 9}[kind] or any(
                not c or c != c.strip() for c in cells
            ):
                raise ValueError((file, n))
            yield Item(topic, n, cells)


def validate_roster(item: Item) -> None:
    """All three roles have unique repeated cues and a different final pair on restatement."""
    words = fold(item.fields[0].format(A="personA", B="personB", C="personC"))
    exact = [fold(s) for s in item.fields[1:4]]
    other = [fold(s) for s in item.fields[4:7]]
    names = fold(item.fields[7])
    if len(names) != 3 or len(set(names)) != 3 or not all(w.isalpha() for w in names):
        raise ValueError((item.key, "names"))
    root = item.fields[8]
    if not root.isalpha() or not root.isascii() or not 9 <= len(root) <= 13:
        raise ValueError((item.key, "stem", root))
    if len({*exact, *other}) != 6:
        raise ValueError((item.key, "ambiguous requests"))
    p = 0
    for i, t in enumerate(TRIO):
        marker = "person" + t.lower()
        if words.count(marker) != 1 or words.index(marker) <= p:
            raise ValueError((item.key, "markers"))
        p = words.index(marker)
        q = exact[i]
        if len(q) < 4 or words[p - len(q) : p] != q or words[p + 1] != ".":
            raise ValueError((item.key, "cue", q))
        if sum(words[j : j + len(q)] == q for j in range(len(words))) != 1:
            raise ValueError((item.key, "cue repeats"))
        if len(other[i]) < 5 or any(other[i][-2:] == m[-2:] for m in exact):
            raise ValueError((item.key, "too close", other[i]))
    if set(names).intersection(w for s in item.fields[:7] for w in fold(s)):
        raise ValueError((item.key, "name appears outside role"))


def one_letter(a: str, b: str) -> bool:
    """Check an insertion, deletion or substitution without reference to a phrase list."""
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b, strict=True)) == 1
    if len(b) > len(a):
        return one_letter(b, a)
    return any(a[:j] + a[j + 1 :] == b for j in range(len(a)))


def validate_choice(item: Item) -> None:
    """Check that a response candidate is always a new word within both prompts."""
    x, y, u, v = map(fold, item.fields)
    if x == y or x[-3:] != y[-3:] or len(x) < 5 or len(y) < 5:
        raise ValueError((item.key, "visible difference", x, y))
    if (
        u[0] == v[0]
        or not (u[0].isalpha() and v[0].isalpha())
        or {u[0], v[0]}.intersection(x + y)
    ):
        raise ValueError((item.key, "targets", u, v))
    if item.topic == "letter" and not one_letter(" ".join(x), " ".join(y)):
        raise ValueError((item.key, "one letter"))
    if item.topic == "order" and Counter(x) != Counter(y):
        raise ValueError((item.key, "preserved counts"))


def validate_natural(item: Item) -> None:
    """Report unexpectedly short openings before preparing any continuations."""
    first, second = map(fold, item.fields)
    if len(first) < 25 or len(second) < (62 if item.line <= 9 else 13):
        raise ValueError((item.key, len(first), len(second)))


def validate() -> None:
    """Check the complete original material before exposing it to any writer."""
    for name, method in (
        ("natural", validate_natural),
        ("roster", validate_roster),
        ("choice", validate_choice),
    ):
        for item in rows(name):
            method(item)


if __name__ == "__main__":
    validate()
    for kind in SETS:
        print(kind, len(list(rows(kind))), "families")
