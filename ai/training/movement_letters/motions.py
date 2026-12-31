"""Find reversals of two opening Collections before proposing any word breaks."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST
from ai.training.wordspaces.stream import BASE

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
WORK = DEST.parent / "movement_letters"
LETTERS = BASE / "tatoeba"
MAX_HEAD = 12
MAX_OPENING = 24
MIN_TAIL = 2
MIN_ROW = 5


def signs(split: str) -> Iterator[str]:
    """Only the final mark survives from outside the projected letters."""
    with (DEST / f"{split}.txt").open("rb") as rows:
        for row in rows:
            yield chr(row[-2]) if row.endswith((b".\n", b"?\n")) else ""


def sources() -> tuple[dict[str, str], dict[str, str]]:
    """Keep the earliest ID per raw spelling and final mark."""
    statements: dict[str, str] = {}
    questions: dict[str, str] = {}
    with (
        (LETTERS / "train.letters").open(encoding="ascii") as rows,
        (DEST / "train.ids").open(encoding="ascii") as ids,
    ):
        for line, uid, end in zip(rows, ids, signs("train"), strict=True):
            word = line.rstrip("\n").lower()
            if end and len(word) >= MIN_ROW:
                if not word.isalpha():
                    raise ValueError("Require letters only")
                corpus = statements if end == "." else questions
                corpus.setdefault(word, uid.strip())
    return statements, questions


class Rotation(NamedTuple):
    """Two spellings exchanging places with the remaining letters fixed."""

    opening: str
    head: str
    tail: str

    def first(self, end: str) -> str:
        """Recover the order at the start for this final mark."""
        return self.opening + self.head if end == "." else self.head + self.opening


def possible(question: str) -> Iterator[tuple[str, Rotation]]:
    """Try each allowed pair of cuts, requiring an actual change of letters."""
    for i in range(1, min(MAX_HEAD + 1, len(question) - MIN_TAIL)):
        head = question[:i]
        limit = min(i + MAX_OPENING, len(question) - MIN_TAIL)
        for j in range(i + 1, limit + 1):
            opening = question[i:j]
            if opening + head != question[:j]:
                tail = question[j:]
                yield opening + head + tail, Rotation(opening, head, tail)


def matches(question: str, statements: dict[str, str]) -> dict[str, list[Rotation]]:
    """Keep alternative explanations of one observed change together."""
    seen: dict[str, list[Rotation]] = defaultdict(list)
    for text, movement in possible(question):
        if text in statements:
            seen[text].append(movement)
    return dict(seen)


def prepare() -> None:
    """Save the individual witnesses and any ambiguous placements separately."""
    statements, questions = sources()
    print("Distinct statements and questions", len(statements), len(questions))
    counts: Counter[int] = Counter()
    WORK.mkdir(exist_ok=True, parents=True)
    with (WORK / "motions.tsv").open("w", encoding="ascii") as out:
        for q, uid in sorted(questions.items()):
            for s, options in matches(q, statements).items():
                counts[len(options)] += 1
                for row in options:
                    print(*row, statements[s], uid, len(options), sep="\t", file=out)
    print("Cuts per row pair", sorted(counts.items()))


def unique() -> Iterator[Rotation]:
    """Take no position evidence from pairs admitting more than one division."""
    with (WORK / "motions.tsv").open(encoding="ascii") as rows:
        for line in rows:
            a, h, t, _, _, n = line.split()
            if n == "1":
                yield Rotation(a, h, t)


class Inventory(NamedTuple):
    """First and second Collections in the witnessed reversals."""

    openings: frozenset[str]
    heads: frozenset[str]

    @classmethod
    def shared(cls, pairs: Counter[tuple[str, str]]) -> Inventory:
        """Require two different heads for an opening, then admit their heads."""
        all_heads: dict[str, set[str]] = defaultdict(set)
        for a, h in pairs:
            all_heads[a].add(h)
        openings = frozenset(a for a, hs in all_heads.items() if len(hs) >= 2)
        return cls(openings, frozenset(h for a in openings for h in all_heads[a]))

    def accepts(self, first: str, second: str) -> bool:
        """Test the two changed positions, allowing combinations unseen together."""
        return (first in self.openings and second in self.heads) or (
            first in self.heads and second in self.openings
        )


if __name__ == "__main__":
    prepare()
    pairs = Counter((r.opening, r.head) for r in unique())
    roles = Inventory.shared(pairs)
    print("Distinct pairs", len(pairs))
    print("Openings", len(roles.openings), sorted(roles.openings))
    print("Movers", len(roles.heads), sorted(roles.heads))
