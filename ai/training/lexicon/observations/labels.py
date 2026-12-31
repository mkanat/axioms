"""Check explicit dictionary witnesses against spellings already written to disk."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.propose import letters
from ai.training.lexicon.observations.derive import CORPORA, OUT
from ai.training.reciprocity.align import ordered

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from sqlite3 import Connection

    from ai.training.reciprocity.align import Pair


def rows(filename: str) -> Iterator[list[str]]:
    """Read case-sensitive fields, including punctuation in the mutual choices."""
    with (OUT / f"{filename}.tsv").open(encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n").split("\t")


def vocabulary() -> set[str]:
    """Use only the predeclared matrices to choose which dictionary heads to test."""
    words: set[str] = set()
    for corpus in CORPORA:
        for fields in rows(corpus):
            words.update(fields[1:3])
    for group in rows("quartets"):
        words.update(group[:4])
    for half in ("half0", "half1"):
        for x, y, _, _, *other in rows(half):
            words.update((x, y, *other))
    for _, x, y, _, *controls in rows("ranked"):
        words.update((x, y, *controls))
    return words


class Marks(NamedTuple):
    """Counts for a pair. Categories overlap, and lack of a mark is inconclusive."""

    heads: int
    synonym: int
    antonym: int
    both: int
    kinds: int
    related: int
    forms: int
    forward: int
    reverse: int
    mutual: int
    sense: int
    expanded: int
    inflected: int
    apart: int


def different(x: str, y: str) -> bool:
    """Apply the existing quartet spelling screen to a single exchange."""
    if x[:3] == y[:3] or x[-3:] == y[-3:]:
        return False
    n = letters(x, y)
    return n != min(len(x), len(y)) and n < max(len(x), len(y)) - 1


@dataclass
class Labels:
    """Keep directed evidence and weaker or broader checks separate."""

    parts: defaultdict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    direct: set[Pair] = field(default_factory=set)
    antonym: set[Pair] = field(default_factory=set)
    kinds: set[Pair] = field(default_factory=set)
    related: set[Pair] = field(default_factory=set)
    forms: set[Pair] = field(default_factory=set)
    senses: set[Pair] = field(default_factory=set)
    expanded: set[Pair] = field(default_factory=set)
    entries: defaultdict[str, set[str]] = field(
        default_factory=lambda: defaultdict(set)
    )
    bases: dict[str, str] = field(default_factory=dict)

    def synonyms(self, x: str, y: str) -> bool:
        """Use raw direct evidence in either direction."""
        return (x, y) in self.direct or (y, x) in self.direct

    def headed(self, words: Iterable[str]) -> bool:
        """Require at least one unmarked dictionary entry per word."""
        return all(self.parts.get(w) for w in words)

    def available(self, words: set[str]) -> bool:
        """Look outside the entire comparison, withholding its edges."""
        return all(self.entries[w] - words for w in words)

    def same_part(self, words: set[str]) -> bool:
        """Ask whether some raw part of speech can describe every word."""
        return self.headed(words) and bool(
            set.intersection(*(self.parts[w] for w in words))
        )

    def add(self, x: str, y: str, kind: str, sense: int, *, local: bool) -> None:
        """Deduplicate evidence without counting the two directions twice."""
        pair = ordered(x, y)
        if kind == "synonyms":
            self.expanded.add(pair)
            if local:
                self.direct.add((x, y))
                if sense >= 0:
                    self.senses.add(pair)
        elif local:
            if kind == "antonyms":
                self.antonym.add(pair)
            elif kind in {"related", "derived"}:
                self.related.add(pair)
            elif kind in {"form_of", "alt_of"}:
                self.forms.add(pair)
            else:
                self.kinds.add(pair)

    def marks(self, x: str, y: str) -> Marks:
        """Record both orientations and never count a shared base as a synonym."""
        if x == y:
            raise ValueError("Repeated Mass in a proposed pair")
        a, b = (x, y) in self.direct, (y, x) in self.direct
        key = ordered(x, y)
        opposed = key in self.antonym
        extended = (
            a
            or b
            or any(
                i != j and self.synonyms(i, j)
                for i, j in product(
                    (x, self.bases.get(x, x)), (y, self.bases.get(y, y))
                )
            )
        )
        return Marks(
            self.headed(key),
            a or b,
            opposed,
            (a or b) and opposed,
            key in self.kinds,
            key in self.related,
            key in self.forms,
            a,
            b,
            a and b,
            key in self.senses,
            key in self.expanded,
            extended,
            (a or b) and different(x, y),
        )


def extract(db: Connection, words: set[str]) -> Labels:
    """Scan unmarked headwords, one-step inflections, then the relations as supplied."""
    out = Labels()
    for head, pos in db.execute("SELECT head,pos FROM entries WHERE source=''"):
        if head in words:
            out.parts[head].add(pos)
    forms: defaultdict[str, set[str]] = defaultdict(set)
    sql = """
    SELECT e.head,r.target FROM relations r JOIN entries e ON e.id=r.entry
    WHERE e.source='' AND r.source='' AND r.kind='form_of'
    """
    for head, target in db.execute(sql):
        if head in words and target and target != head:
            forms[head].add(target)
    out.bases = {w: next(iter(v)) for w, v in forms.items() if len(v) == 1}
    keep = words | set(out.bases.values())
    sql = """
    SELECT e.head,r.target,r.kind,r.sense,e.source,r.source
    FROM relations r JOIN entries e ON e.id=r.entry
    WHERE r.kind IN ('synonyms','antonyms','related','derived','form_of','alt_of',
        'hypernyms','hyponyms','coordinate_terms','instances','troponyms','holonyms','meronyms')
    """
    for x, y, kind, sense, e_source, r_source in db.execute(sql):
        if x not in keep or not y or x == y:
            continue
        local = e_source == r_source == ""
        if local and kind == "synonyms" and x in words:
            out.entries[x].add(y)
        if y not in keep:
            continue
        out.add(x, y, kind, sense, local=local)
    return out
