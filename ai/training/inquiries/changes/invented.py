"""Ask about a directed fact at exchanged positions in new English examples."""

from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.changes.natural import fresh
from ai.training.inquiries.data import Prompt, tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Words

MATERIAL = Path(__file__).parent / "material"
TOPICS = ("shops", "routes", "culture", "companies", "games", "schools")
ORIGINAL = "square"
EXTRA = ("unrelated", "without_a", "without_b", "without_c", "also_a", "also_b")


class Frame(NamedTuple):
    """A directed, reversible fact and a question supplied by a writer."""

    topic: str
    index: int
    sentence: str
    question: str

    @property
    def code(self) -> str:
        """Keep every construction of one authored event together."""
        return f"{self.topic}{self.index}"

    @property
    def same(self) -> bool:
        """Check whether the texts name both participants in the same order."""
        return (self.sentence.index("{a}") < self.sentence.index("{b}")) == (
            self.question.index("{a}") < self.question.index("{b}")
        )

    def check(self) -> None:
        """Require the claimed order and exactly one opening for each name."""
        for words, names, mark, flip in (
            (self.sentence, "abx", ".", self.index > 4),
            (self.question, "ab", "?", (self.index - 1) % 4 >= 2),
        ):
            if (
                not words.endswith(mark)
                or words.count("{") != len(names)
                or any(words.count("{" + letter + "}") != 1 for letter in names)
            ):
                raise ValueError((self, words))
            if (words.index("{b}") < words.index("{a}")) != flip:
                raise ValueError(f"Unexpected order in {self}")
            line = tokenize(words.format(a="Xenee", b="Xebee", x="Xexee"))
            if any(t in {".", "!", "?"} for t in line[:-1]):
                raise ValueError(f"Unexpected boundary in {self}")


def frames() -> Iterator[Frame]:
    """Read all templates, preserving the order assigned to each author."""
    for topic in TOPICS:
        lines = (MATERIAL / f"{topic}.tsv").read_text(encoding="utf-8").splitlines()
        if len(lines) != 8:
            raise ValueError(topic)
        for i, line in enumerate(lines, 1):
            fact, ask = line.split("\t")
            frame = Frame(topic, i, fact, ask)
            frame.check()
            yield frame


class Cell(NamedTuple):
    """Experimental changes. Only the resulting text goes to the writer."""

    people: int = 1
    answer: int = 1
    shifted: int = 0
    exchanged: int = 0
    asking: int = 0
    action: str = ORIGINAL


def cells() -> Iterator[Cell]:
    """Cross all main changes and pair secondary edits with both questions."""
    for a, b, h, x, d in product((1, 2), (1, 2), (0, 1), (0, 1), (0, 1)):
        yield Cell(a, b, h, x, d)
    for action, d in product(EXTRA, (0, 1)):
        yield Cell(asking=d, action=action)


class Task(NamedTuple):
    """A question with its intended answers and the other possible names."""

    prompt: Prompt
    targets: tuple[Words, ...]
    people: tuple[Words, ...]
    values: tuple[Words, ...]


def _line(
    frame: Frame,
    people: tuple[Words, ...],
    values: tuple[Words, ...],
    source: int,
    value: int,
) -> Words:
    return tokenize(
        frame.sentence.format(
            a=" ".join(people[source]),
            b=" ".join(people[source ^ 1]),
            x=" ".join(values[value]),
        )
    )


def construct(frame: Frame, full: tuple[Words, ...], cell: Cell) -> Task:
    """Build both possible directions and two unrelated statements."""
    people = tuple(w[: cell.people] for w in full[:4])
    values = tuple(w[: cell.answer] for w in full[4:])
    d = cell.asking
    question = tokenize(
        frame.question.format(a=" ".join(people[d]), b=" ".join(people[d ^ 1]))
    )
    pairs: list[tuple[int, int]] = [
        (cell.shifted, cell.shifted ^ cell.exchanged),
        (2, 2),
        (cell.shifted ^ 1, cell.shifted ^ cell.exchanged ^ 1),
        (3, 3),
    ]
    if cell.action == "unrelated":
        pairs[1], pairs[3] = (2, 3), (3, 2)
    if cell.action in {"also_a", "also_b"}:
        pairs[1] = (int(cell.action == "also_b"), 2)
    turn = (frame.index - 1) % 4
    pairs = pairs[turn:] + pairs[:turn]
    if cell.action.startswith("without_"):
        drop = "abc".index(cell.action[-1])
        pairs = [(role, value) for role, value in pairs if role != drop]
    row = tuple(
        t for role, value in pairs for t in _line(frame, people, values, role, value)
    )
    targets = tuple(values[value] for role, value in pairs if role == d)
    return Task(Prompt(row, question), targets, people, values)


def questions(frame: Frame, known: set[str]) -> dict[Cell, Task]:
    """Use eight disjoint names at each width and check exchange invariants."""
    forms = fresh(frame.code, known, tokenize(frame.sentence + " " + frame.question))
    names = tuple((next(forms), next(forms)) for _ in range(8))
    tasks = {c: construct(frame, names, c) for c in cells()}
    for c, t in tasks.items():
        if c.action != ORIGINAL:
            continue
        base = tasks[Cell(c.people, c.answer)]
        if Counter(t.prompt.passage) != Counter(base.prompt.passage) or Counter(
            t.prompt.question
        ) != Counter(base.prompt.question):
            raise ValueError("A word changed when only order should")
        if t.targets != (t.values[c.exchanged ^ c.asking],):
            raise ValueError("Direction mismatch")
    return tasks


def prepare(known: set[str]) -> Iterator[tuple[Frame, dict[Cell, Task]]]:
    """Generate each template independently of all previous cases."""
    for f in frames():
        yield f, questions(f, known)
