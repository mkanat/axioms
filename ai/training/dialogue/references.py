"""Reference-only classifications and checks for completed prediction files."""

from __future__ import annotations

import tarfile
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - the archive digest is pinned

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.speech.prepare import DEST, archive
from ai.training.dialogue.pairs import (
    BASE,
    END,
    exchange_file,
    fold,
    read_pairs,
    withheld,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[str, ...]


def surnames() -> set[str]:
    """Mark even ordinary words that coincide with a component of a surname."""
    member = "ParlaMint-GB.TEI/ParlaMint-GB-listPerson.xml"
    with tarfile.open(archive(DEST), "r|gz") as bundle:
        for item in bundle:
            if item.name == member:
                data = bundle.extractfile(item)
                if data is None:
                    raise ValueError(member)
                root = ET.fromstring(data.read())  # ruff: ignore[suspicious-xml-element-tree-usage] - verified release
                return {
                    w
                    for e in root.iterfind(".//{*}surname")
                    for w in tokenize(" ".join(e.itertext())).casefold().split()
                    if any(c.isalpha() for c in w)
                }
    raise ValueError(member)


def close(x: str, y: str) -> bool:
    """Treat shared first four letters or up to two unit edits as close."""
    if x[:4] == y[:4]:
        return True
    if abs(len(x) - len(y)) > 2:
        return False
    old = list(range(len(y) + 1))
    for i, a in enumerate(x, 1):
        row = [i]
        for j, b in enumerate(y, 1):
            row.append(min(old[j] + 1, row[-1] + 1, old[j - 1] + (a != b)))
        old = row
    return old[-1] <= 2


@dataclass
class Training:
    """Compute lexical and speaker checks solely after the writer has finished."""

    pairs: set[tuple[str, str]]
    speakers: set[str]
    frequency: Counter[str]
    triples: Counter[Words]
    names: set[str]
    n: int

    @classmethod
    def load(cls) -> Training:
        """Count an individual Mass just once per training response."""
        frequency: Counter[str] = Counter()
        triples: Counter[Words] = Counter()
        pairs: set[tuple[str, str]] = set()
        with (BASE / "train.pairs").open(encoding="utf-8") as lines:
            for line in lines:
                words = tuple(line.rsplit("\t", 1)[1].split())
                frequency.update(set(words))
                triples[words[:3]] += 1
        with exchange_file("train").open(encoding="utf-8") as meta:
            for line in meta:
                a, b = line.split("\t", 5)[3:5]
                pairs.add((a, b))
        with (DEST / "train.meta").open(encoding="utf-8") as people:
            speakers = {row.split("\t")[3] for row in people}
        return cls(pairs, speakers, frequency, triples, surnames(), triples.total())


class Reference(NamedTuple):
    """One source response with evaluation-only flags."""

    i: int
    date: str
    chamber: str
    debate: str
    respondent: str
    turn: str
    q: Words
    r: Words
    tier: str
    prompt_clean: bool
    clean: bool
    overlap: bool
    chaired: bool
    familiar: bool
    heard: bool
    withheld: bool
    formula: bool
    rare: tuple[bool, ...]
    fresh: tuple[bool, ...]


def references(split: str, training: Training) -> Iterator[Reference]:
    """Keep a stable scoring population across original and displaced prompts."""
    with (DEST / f"{split}.overlap.tsv").open(encoding="utf-8") as lines:
        overlap_rows = {int(line.split("\t", 1)[0]) for line in lines}
    with (DEST / f"{split}.roles").open(encoding="utf-8") as roles:
        chairs = {i for i, line in enumerate(roles) if line.split("\t")[1] == "chair"}
    with (BASE / f"{split}.shifts").open(encoding="utf-8") as shifts:
        tiers = [line.split()[1] for line in shifts]
    seen: set[Words] = set()
    for i, pair in enumerate(read_pairs(split)):
        q = tuple(fold(pair.question).split())
        r = (*fold(pair.reply).split(), END)
        first = q not in seen
        seen.add(q)
        overlap = bool({pair.row, pair.row + 1} & overlap_rows)
        chaired = bool({pair.row, pair.row + 1} & chairs)
        clean = first and not overlap and not chaired
        visible = set(q)
        rare = []
        fresh = []
        for word in r[:56]:
            new = word.isalpha() and word not in visible
            fresh.append(new)
            rare.append(new and training.frequency[word] * 100 < training.n)
            visible.add(word)
        yield Reference(
            i,
            pair.date,
            pair.chamber,
            pair.debate,
            pair.respondent,
            pair.question_id,
            q,
            r,
            tiers[i],
            first and pair.row not in overlap_rows,
            clean,
            overlap,
            chaired,
            (pair.asker, pair.respondent) in training.pairs,
            pair.respondent in training.speakers,
            withheld(pair.respondent),
            training.triples[r[:3]] * 100 >= training.n,
            tuple(rare),
            tuple(fresh),
        )
