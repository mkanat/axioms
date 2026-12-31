"""Recover the selected addresses after the two unpaired searches have finished."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.simple.align.prepare import COHORTS, LANGS, PARTS, WORK, Name

METHODS = (
    "places",
    "bag",
    "start",
    "numbers",
    "uppercase",
    "single",
    "pair",
    "seldom",
    "anywhere",
    "reflected",
    "same_order",
    "opposite",
    "origin_count",
    "positioned_singles",
)
FIELDS = 3 * len(METHODS) + 1
MISSING = 2**32 - 1
HEADER = "cohort\trow\tsplit_to\tcohort_to\trow_to\tties\tmutual\tstrict"


class Decision(NamedTuple):
    """Best positive score, retained row, all tied row count."""

    rank: int
    row: int
    ties: int


class Pair(NamedTuple):
    """Recovered original destination, counting success in the reverse direction."""

    target: Name
    ties: int
    mutual: int
    strict: int


def labels(path: Path) -> list[Name]:
    """Map a blinded row to its evaluation address."""
    result = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            part, cohort, n = line.split("\t")
            result.append(Name(part, cohort, int(n)))
    return result


def seal(folder: Path, projection: str) -> None:
    """Record winners prior to the first access to pairing labels."""
    with (folder / "out" / f"{projection}.sha256").open("w", encoding="utf-8") as out:
        for lang in LANGS:
            path = folder / "out" / f"{projection}.{lang}"
            with path.open("rb") as data:
                digest = hashlib.file_digest(data, "sha256").hexdigest()
            print(digest, path, sep="  ", file=out)


def request(book: memoryview[int], i: int, k: int) -> Decision:
    """Read a single vote from a multiway table."""
    a = FIELDS * i + 3 * k
    return Decision(book[a], book[a + 1], book[a + 2])


class Book:
    """One projection in both directions."""

    def __init__(self, folder: Path, projection: str) -> None:
        """Read compact query and answer arrays."""
        self.names = {s: labels(folder / "key" / s) for s in LANGS}
        self.votes = {
            s: memoryview((folder / "out" / f"{projection}.{s}").read_bytes()).cast("I")
            for s in LANGS
        }
        for s in LANGS:
            if len(self.names[s]) * FIELDS != len(self.votes[s]):
                raise ValueError("Row counts disagree")

    def nomination(self, i: int, lang: str, k: int) -> Pair:
        """Check reciprocal agreement for the reported highest vote."""
        other = "simple" if lang == "en" else "en"
        proposal = request(self.votes[lang], i, k)
        if proposal.row == MISSING:
            if proposal.ties or proposal.rank:
                raise ValueError("A missing result got a positive vote")
            return Pair(Name("-", "-", -1), 0, 0, 0)
        if not proposal.ties or not proposal.rank:
            raise ValueError("An unobserved proposal was used")
        target = self.names[other][proposal.row]
        back = request(self.votes[other], proposal.row, k)
        mutual = proposal.ties == 1 and back.ties == 1 and back.row == i
        strict = mutual and k == 0 and (proposal.rank >> 24) >= 2
        return Pair(target, proposal.ties, int(mutual), int(strict))


def ordered(names: list[Name], part: str) -> list[int]:
    """Gather rows for one split and restore the original order."""
    return sorted(
        (i for i, n in enumerate(names) if n.part == part),
        key=lambda i: (COHORTS.index(names[i].cohort), names[i].row),
    )


def publish(book: Book, part: str, mask: str, folder: Path) -> None:
    """Export one prediction per question to be reused independently."""
    chairs = {"visible": (0,), "hidden": (0, 1)}
    for k in chairs[mask]:
        projection = mask if k == 0 else "bag"
        with (folder / f"{part}.{projection}.tsv").open("w", encoding="utf-8") as out:
            print(HEADER, file=out)
            names = book.names["simple"]
            for i in ordered(names, part):
                question = names[i]
                pair = book.nomination(i, "simple", k)
                print(
                    question.cohort,
                    question.row,
                    *pair.target,
                    *pair[1:],
                    sep="\t",
                    file=out,
                )
    if part != "train":
        return
    prefix = "" if mask == "visible" else ".hidden"
    with (folder / f"train{prefix}.pairs.tsv").open("w", encoding="utf-8") as out:
        names = book.names["en"]
        for i in ordered(names, part):
            q = names[i]
            if q.cohort != "same":
                continue
            a = book.nomination(i, "en", 0)
            if a.target.cohort == "same":
                print(q.row, a.target.row, *a[1:], sep="\t", file=out)
            else:
                print(q.row, -1, 0, 0, 0, sep="\t", file=out)


def export(part: str, work: Path = WORK) -> None:
    """Publish after recording fixed decisions in both directions."""
    folder = work / part
    for name in ("visible", "hidden"):
        seal(folder, name)
    with TemporaryDirectory(dir=work) as task:
        stage = Path(task)
        for name in ("visible", "hidden"):
            publish(Book(folder, name), part, name, stage)
        for f in stage.iterdir():
            f.replace(work / f.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    export(parser.parse_args().part)
