"""Extract complete quoted turns on two scales without using speaker labels."""

from __future__ import annotations

import argparse
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.discover import CORPUS, OUT, exchange
from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.answers.discover import Words


class Turns(NamedTuple):
    """The first two fields identify provenance, the other two contain English."""

    source: str
    row: int
    question: Words
    answer: Words


def quoted(line: str) -> Words:
    """Take a paragraph consisting entirely of one quoted utterance."""
    if not line.startswith(('" ', "“ ")) or not line.endswith((' "\n', " ”\n")):
        return ()
    words = tuple(line[2:-3].split())
    if not 2 <= len(words) <= 20 or words[-1] not in {".", "?", "!"}:
        return ()
    if any(w in {'"', "“", "”"} for w in words):
        return ()
    return words


def books(split: str) -> Iterator[Turns]:
    """Pair strictly consecutive quoted paragraphs in the same book."""
    skip: set[str] = set() if split == "train" else excluded(split)
    folder = ROOT / "pg19"
    previous = ()
    last = ""
    with (
        (folder / f"{split}.txt").open(encoding="utf-8") as lines,
        (folder / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for row, (line, identity) in enumerate(zip(lines, ids, strict=True)):
            turn = quoted(line)
            if (
                turn
                and previous
                and previous[-1] == "?"
                and last == identity
                and identity.strip() not in skip
            ):
                yield Turns(identity.strip(), row - 1, previous, turn)
            previous, last = turn, identity


def dialogues(split: str) -> Iterator[Turns]:
    """Read paired Tatoeba utterances with their IDs, retaining case."""
    with (
        (CORPUS / f"{split}.txt").open(encoding="utf-8") as lines,
        (CORPUS / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for row, (line, uid) in enumerate(zip(lines, ids, strict=True)):
            if " ? " in line and (item := exchange(line, row)):
                yield Turns(uid.strip(), row, item.question, item.answer)


def save(split: str) -> None:
    """Save the smaller PG-19 extract for repeated checks."""
    OUT.mkdir(exist_ok=True, parents=True)
    target = OUT / f"pg19-{split}.tsv"
    count = 0
    with target.open("w", encoding="utf-8") as stream:
        for book, r, q, a in books(split):
            print(book, r, " ".join(q), " ".join(a), sep="\t", file=stream)
            count += 1
    print(split, count, sha256(target.read_bytes()).hexdigest(), flush=True)


def extracts(split: str) -> Iterator[Turns]:
    """Recover the same positions without rereading the long files."""
    with (OUT / f"pg19-{split}.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            book, row, q, a = line.rstrip().split("\t")
            yield Turns(book, int(row), tuple(q.split()), tuple(a.split()))


def main() -> None:
    """Prepare any subset of the three book partitions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", choices=["train", "dev", "test"], nargs="+")
    for part in parser.parse_args().parts:
        save(part)


if __name__ == "__main__":
    main()
