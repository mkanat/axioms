"""Freeze opposite-direction exchanges on new PG-19 test passages."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.readings import Display
from ai.training.bridges.select.predict import FOLDER, load
from ai.training.bridges.select.score import quota
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Cells
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator
    from fractions import Fraction

    from ai.training.bridges.select.predict import Prediction
    from ai.training.bridges.sets import Four, Words

SOURCES = FOLDER / "sources.tsv"
MARKS = frozenset(".!?")
STAGES = ("target", "found", "book", "sentence", "alone", "follower", "unseen", "kept")


def donor(r: Prediction) -> int:
    """Reverse the prior B display if available, otherwise use a fixed parity."""
    if r.displayed():
        return r.i + r.j - r.donor
    return (r.i, r.j)[int(key(f"outside/{r.group}/{r.i}/{r.j}"), 16) % 2]


def fifth(rows: list[Prediction]) -> dict[Prediction, Fraction]:
    """Fix a fifth of the panel by the original share, before losing any uses."""
    slots = quota([r.share for r in rows], len(rows) // 5)
    return dict(zip(rows, slots, strict=True))


def prior(groups: list[Words]) -> list[set[str]]:
    """Block every observed follower in A and B, including the donor's."""
    blocked = [set(g.words) for g in groups]
    for name, path in (("a", TATOEBA), ("b", PG)):
        cells = Cells(OUT, name, Index(path / "index"))
        for k, g in enumerate(groups):
            for x in g.words:
                blocked[k].update(cells.side(x, 1))
    return blocked


class Use(NamedTuple):
    """A whole donor passage with its paragraph, start and cut."""

    group: int
    origin: int
    book: str
    row: int
    start: int
    cut: int
    text: str

    def priority(self) -> str:
        """Choose an occurrence without access to the selected partner."""
        return key(f"fresh/{self.row}/{self.start}/{self.cut}")

    def edits(self, choices: Four) -> Iterator[Display]:
        """Change one Mass and hold the other positions fixed."""
        words = self.text.split()
        if choices[self.origin] != words[self.cut]:
            raise ValueError("Wrong donor")
        for j, x in enumerate(choices):
            if j != self.origin:
                words[self.cut] = x
                yield Display(self.group, (self.origin, j), self.text, " ".join(words))


def sentences(paragraph: list[str]) -> Iterator[tuple[int, list[str]]]:
    """Use the same boundaries and token limits as the original B displays."""
    start = 0
    for j, item in enumerate(paragraph):
        if item in MARKS:
            words = paragraph[start : j + 1]
            if (
                j - start <= 25
                and 5 <= sum(w[0].isalpha() for w in words) <= 22
                and all(w == "," or w[0].isalpha() for w in words[:-1])
            ):
                yield start, words
            start = j + 1


type Stages = dict[str, set[Prediction]]


def candidates(
    targets: dict[str, Prediction],
    groups: list[Words],
    blocked: list[set[str]],
    seen: Stages,
) -> Iterator[tuple[Prediction, Use]]:
    """Log every lost opportunity, including missing and flagged test books."""
    banned = excluded("test")
    with (
        (PG / "test.ids").open(encoding="utf-8") as ids,
        (PG / "test.txt").open(encoding="utf-8") as lines,
    ):
        for n, (doc, line) in enumerate(zip(ids, lines, strict=True)):
            book = doc.strip()
            paragraph = line.casefold().split()
            present = {targets[x] for x in paragraph if x in targets}
            seen["found"].update(present)
            if book in banned:
                continue
            seen["book"].update(present)
            for start, words in sentences(paragraph):
                for j, word in enumerate(words[:-1]):
                    if word not in targets:
                        continue
                    r = targets[word]
                    seen["sentence"].add(r)
                    g = groups[r.group]
                    if sum(words.count(x) for x in g.words) != 1:
                        continue
                    seen["alone"].add(r)
                    if not words[j + 1].isalpha() or words[j + 1] in g.words:
                        continue
                    seen["follower"].add(r)
                    if words[j + 1] in blocked[r.group]:
                        continue
                    seen["unseen"].add(r)
                    yield r, Use(r.group, donor(r), book, n, start, j, " ".join(words))


def distinct(options: list[tuple[Prediction, Use]]) -> dict[Prediction, Use]:
    """Keep at most one opportunity per pair and per donor passage."""
    taken: set[str] = set()
    chosen: dict[Prediction, Use] = {}
    for r, use in sorted(options, key=lambda p: p[1].priority()):
        if r not in chosen and use.text not in taken:
            taken.add(use.text)
            chosen[r] = use
    return chosen


def attrition(seen: Stages, rows: list[Prediction]) -> None:
    """Expose losses for every predeclared gate, before looking at outcomes."""
    fixed = fifth(rows)
    print("stage pairs reverse others fifth A A+B majority")
    for stage in STAGES:
        group = seen[stage]
        rev = sum(r.displayed() for r in group)
        print(
            stage,
            len(group),
            rev,
            len(group) - rev,
            sum(fixed[r] for r in group),
            *(sum(r.gates()[mode] for r in group) for mode in ("A", "A+B", "majority")),
        )


def sources() -> dict[Prediction, Use]:
    """Read the fixed opportunities, preserving each new donor direction."""
    lookup = {(r.group, donor(r)): r for r in load()}
    result = {}
    for line in SOURCES.read_text(encoding="utf-8").splitlines():
        g, i, doc, row, start, j, text = line.split("\t")
        use = Use(int(g), int(i), doc, int(row), int(start), int(j), text)
        r = lookup[(use.group, use.origin)]
        if r in result:
            raise ValueError("Two uses for one pair")
        result[r] = use
    return result


def panels() -> list[Display]:
    """Turn each opportunity into three masked substitutions."""
    groups = read()
    return [d for s in sources().values() for d in s.edits(groups[s.group].words)]


def main() -> None:
    """Generate a new preregistered sample without reading any judgments."""
    groups = read()
    rows = load()
    targets = {groups[r.group].words[donor(r)]: r for r in rows}
    if len(targets) != len(rows):
        raise ValueError("Repeated word")
    seen: Stages = defaultdict(set)
    seen["target"].update(rows)
    blocked = prior(groups)
    options = list(candidates(targets, groups, blocked, seen))
    chosen = distinct(options)
    seen["kept"].update(chosen)
    attrition(seen, rows)
    print(
        "options",
        len(options),
        "groups",
        len({r.group for r in chosen}),
        "books",
        len({s.book for s in chosen.values()}),
        "groups by uses",
        Counter(Counter(r.group for r in chosen).values()),
    )
    with SOURCES.open("w", encoding="utf-8") as f:
        for s in sorted(chosen.values()):
            print(*s, sep="\t", file=f)
    if sources() != chosen:
        raise ValueError("Changed opportunities")


if __name__ == "__main__":
    main()
