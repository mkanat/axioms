"""Open the pairing key only after issuing every choice in both directions."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align.ledger import (
    FIELDS,
    METHODS,
    MISSING,
    Book,
    labels,
    request,
)
from ai.training.simple.align.prepare import (
    DATA,
    LANGS,
    MAX,
    PARTS,
    WORK,
    compile_program,
    lines,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.align.prepare import (
        Name,
    )


def pairs(folder: Path) -> list[int]:
    """Recover the corresponding English index for each Simple row."""
    index = {key: i for i, key in enumerate(labels(folder / "key" / "en"))}
    expected = [index[key] for key in labels(folder / "key" / "simple")]
    if sorted(expected) != list(range(len(index))):
        raise ValueError("Answer labels are incomplete")
    return expected


def truth(folder: Path, expected: list[int]) -> None:
    """Materialize gold support so ties and candidate omissions count correctly."""
    for mask in ("visible", "hidden"):
        with (folder / "out" / f"{mask}.sha256").open(encoding="utf-8") as f:
            for line, language in zip(f, LANGS, strict=True):
                with (folder / "out" / f"{mask}.{language}").open("rb") as stream:
                    if (
                        hashlib.file_digest(stream, "sha256").hexdigest()
                        != line.split()[0]
                    ):
                        raise ValueError("Changed predictions")
    with (folder / "key" / "answers").open("w", encoding="ascii") as out:
        out.writelines(f"{i}\n" for i in expected)
    subprocess.run([compile_program("truth", folder), folder], check=True)


type Text = tuple[str, ...]


def sixes(words: Text) -> set[Text]:
    """Use complete contiguous passages, including punctuation and repeated words."""
    return {words[i : i + 6] for i in range(len(words) - 5)}


def shared(first: Text, second: Text) -> set[str]:
    """Keep lexical spellings only, excluding punctuation."""
    return {w.casefold() for w in first if any(c.isalnum() for c in w)}.intersection(
        w.casefold() for w in second
    )


def groups(a: Text, b: Text, *, known: bool) -> tuple[str, ...]:
    """Predefined diagnostic groups. No frequency test enters their definitions."""
    result = ["all"]
    if not a or not b:
        return ("all", "missing")
    left = tuple(w.casefold() for w in a)
    right = tuple(w.casefold() for w in b)
    exact = left == right
    no_beginnings = not shared(a[:4], b[:4])
    no_six = sixes(left).isdisjoint(sixes(right))
    common = shared(a, b)
    marked = {w.casefold() for w in (*a, *b) if not (w.islower() and w.isalpha())}
    if known:
        result.append("training")
    if exact:
        result.append("same_96")
    if left[0] != right[0]:
        result.append("first_differs")
    if no_beginnings:
        result.append("different_starts")
    if no_six:
        result.append("no_six")
    if not common.intersection(marked):
        result.append("unmarked")
    if not known and not exact and no_beginnings and no_six:
        result.append("separate")
        if not common.intersection(marked):
            result.append("separate_unmarked")
    if not common:
        result.append("no_mass")
    return tuple(result)


def inputs(part: str, data: Path) -> dict[Name, tuple[str, ...]]:
    """Measure whole-paragraph exposure and the visible 96 positions separately."""
    prior: set[bytes] = set()
    supplied: dict[Name, tuple[bytes, bytes]] = {}
    result = {}
    for language in LANGS:
        for name, raw in lines(data, part, language):
            text = raw.decode("utf-8")
            checksum = hashlib.sha256(text.casefold().encode()).digest()
            if name.part != part:
                if text:
                    prior.add(checksum)
                continue
            if language == "en":
                supplied[name] = (checksum, raw)
            else:
                first_digest, first = supplied.pop(name)
                ordinary = (
                    tuple(first.decode("utf-8").split(" ", MAX)[:MAX]) if first else ()
                )
                words = tuple(text.split(" ", MAX)[:MAX]) if text else ()
                result[name] = groups(
                    ordinary, words, known=checksum in prior or first_digest in prior
                )
    if supplied:
        raise ValueError("Missing row")
    return result


@dataclass(slots=True)
class Counts:
    """Counters for a single fixed set of questions."""

    n: int = 0
    links: int = 0
    admitted: int = 0
    proposed: int = 0
    shared_first: int = 0
    ties: int = 0
    tied_correct: int = 0
    correct: int = 0
    split_credit: float = 0
    unique: int = 0
    unique_correct: int = 0
    mutual: int = 0
    mutual_correct: int = 0
    strict: int = 0
    strict_correct: int = 0
    disagreements: int = 0
    favor_places: int = 0
    favor_this: int = 0

    def add(self, event: Event) -> None:
        """Compare every alternative on exactly the same questions as the main vote."""
        self.n += 1
        self.links += event.candidates
        self.admitted += event.truth > 0
        self.proposed += event.top > 0
        top = event.truth > 0 and event.truth == event.top
        self.shared_first += top
        self.ties += event.ties > 1
        self.tied_correct += event.ties > 1 and top
        self.correct += event.hit
        if top:
            self.split_credit += 1 / event.ties
        self.unique += event.ties == 1
        self.unique_correct += event.ties == 1 and event.hit
        self.mutual += event.mutual
        self.mutual_correct += event.mutual and event.hit
        self.strict += event.strict
        self.strict_correct += event.strict and event.hit
        self.disagreements += event.different
        self.favor_places += event.main and not event.hit
        self.favor_this += event.hit and not event.main


class Event(NamedTuple):
    """One corresponding pair scored in a specified direction."""

    candidates: int
    top: int
    truth: int
    hit: bool
    main: bool
    different: bool
    ties: int
    mutual: bool
    strict: bool


def event(book: Book, lang: str, index: tuple[int, int], k: int, true: int) -> Event:
    """Cross-check ties and self-consistency before counting a result."""
    q, r = index
    source = book.votes[lang]
    reverse = book.votes["en" if lang == "simple" else "simple"]
    main = source[q * FIELDS + 1]
    vote = request(source, q, k)
    equal = vote.row == r
    wrong = equal and (true != vote.rank or not true)
    missing = not equal and bool(true) and true == vote.rank and vote.ties == 1
    if true > vote.rank or wrong or missing:
        raise ValueError("True score disagrees with selection")
    mutual = False
    if vote.row != MISSING and vote.ties == 1:
        back = request(reverse, vote.row, k)
        mutual = back.ties == 1 and back.row == q
    return Event(
        source[(q + 1) * FIELDS - 1],
        vote.rank,
        true,
        equal,
        main == r,
        vote.row != main,
        vote.ties,
        mutual,
        k == 0 and mutual and (vote.rank >> 24) >= 2,
    )


def summarize(
    folder: Path,
    part: str,
    alternatives: list[int],
    panels: dict[Name, tuple[str, ...]],
) -> None:
    """Provide separate counts by cohort, projections, direction and evidence."""
    table: defaultdict[tuple[str, str, str, str, str], Counts] = defaultdict(Counts)
    for projection in ("visible", "hidden"):
        book = Book(folder, projection)
        scores = memoryview((folder / "key" / f"{projection}.truth").read_bytes()).cast(
            "I"
        )
        if len(scores) != len(alternatives) * len(METHODS):
            raise ValueError("Incomplete scoring data")
        for j, i in enumerate(alternatives):
            q = book.names["simple"][j]
            if q.part != part:
                continue
            for language, index in (("en", (i, j)), ("simple", (j, i))):
                for k, method in enumerate(METHODS):
                    result = event(
                        book, language, index, k, scores[j * len(METHODS) + k]
                    )
                    for group in panels[q]:
                        table[(projection, q.cohort, language, group, method)].add(
                            result
                        )
    with (folder / "report.tsv").open("w", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["projection", "cohort", "from", "group", "method", *asdict(Counts())]
        )
        for key, tally in sorted(table.items()):
            if (
                table[(*key[:4], "places")].correct
                != tally.correct + tally.favor_places - tally.favor_this
            ):
                raise ValueError("Inconsistent comparison")
            tally.split_credit = round(tally.split_credit, 6)
            writer.writerow([*key, *asdict(tally).values()])


def run(part: str, data: Path = DATA, work: Path = WORK) -> None:
    """Compare all methods after independent output publication."""
    folder = work / part
    answers = pairs(folder)
    truth(folder, answers)
    summarize(folder, part, answers, inputs(part, data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    run(parser.parse_args().part)
