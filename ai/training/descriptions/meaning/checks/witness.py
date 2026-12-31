"""Check frozen pairs against direct English dictionary entries and definitions."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.prepare import DEST
from ai.training.descriptions.meaning.checks import variants
from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges
from ai.training.descriptions.meaning.checks.sample import rows, table, verify

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.descriptions.meaning.checks.comparisons import Pair


class Marks(NamedTuple):
    """Separate kinds of evidence. An unmarked pair may also be related."""

    witness: int
    from_x: int
    from_y: int
    mutual: int
    exact_case: int
    mention: int
    mention_both: int
    synonym: int
    synonym_exact: int
    entry_synonym: int
    opposite: int
    kind: int
    relative: int
    form: int
    headed: int
    headed_exact: int


def proposals(folder: Path) -> set[Pair]:
    """Include crossed alternatives even if absent in the discovery evidence."""
    inventory = {e.key: e for e in edges(folder / "proposals.tsv")}
    asked = set(inventory)
    for m in rows(folder, inventory):
        asked.update(m.test.pairs(proposed=False))
    path = folder / "variants.tsv"
    if path.exists():
        for pairs in variants.load(path).values():
            asked.update(pairs)
    return asked


def lexical(head: str) -> str:
    """Coalesce whitespace but retain capitalization for a parallel check."""
    return " ".join(head.split())


def category(name: str, sense: int) -> str:
    """Keep reported scope for synonyms. Exclude anagrams as lexical evidence."""
    if name == "synonyms":
        return "synonym" if sense >= 0 else "entry_synonym"
    if name == "antonyms":
        return "opposite"
    if name in {"hypernyms", "hyponyms", "instances", "troponyms"}:
        return "kind"
    if name in {"form_of", "alt_of", "abbreviations"}:
        return "form"
    if name in {
        "related",
        "derived",
        "coordinate_terms",
        "holonyms",
        "meronyms",
        "compound_of",
    }:
        return "relative"
    return ""


class Index:
    """Only dictionary words and links relevant to the already frozen queries."""

    def __init__(self, queries: Iterable[Pair]) -> None:
        """Keep both directions even when proposals are one-way."""
        self.targets: dict[str, set[str]] = defaultdict(set)
        for a, b in queries:
            x, y = a.casefold(), b.casefold()
            if x == y:
                raise ValueError("An expression cannot be its own witness")
            self.targets[x].add(y)
            self.targets[y].add(x)
        self.sizes = {
            x: {1 + y.count(" ") for y in ys if len(y.replace(" ", "")) >= 4}
            for x, ys in self.targets.items()
        }
        self.identities: dict[int, str] = {}
        self.spellings: set[str] = set()
        self.exact: set[str] = set()
        self.references: dict[tuple[str, str, str], tuple[int, int]] = {}

    def head(self, entry: int, name: str) -> None:
        """Record unmarked headwords only, preserving spelling in the index."""
        literal = lexical(name)
        key = literal.casefold()
        if key in self.targets:
            self.identities[entry] = literal
            self.spellings.add(key)
            if literal == key:
                self.exact.add(key)

    def note(self, entry: int, sense: int, kind: str, raw: str) -> None:
        """Merge duplicates while retaining the address of one witness."""
        if not kind or entry not in self.identities:
            return
        a = self.identities[entry]
        x, y = a.casefold(), raw.casefold()
        if y not in self.targets[x]:
            return
        self.references.setdefault((x, y, kind), (entry, sense))
        if a == x and raw == y and kind in {"mention", "synonym"}:
            self.references.setdefault((x, y, kind + "_exact"), (entry, sense))

    def relation(self, entry: int, sense: int, kind: str, target: str) -> None:
        """Only explicitly reported direct relations contribute here."""
        if entry in self.identities:
            self.note(entry, sense, category(kind, sense), lexical(target))

    def gloss(self, entry: int, sense: int, definitions: str) -> None:
        """Require contiguous whole words within a single gloss."""
        if entry not in self.identities:
            return
        x = self.identities[entry].casefold()
        lengths = self.sizes[x]
        if not lengths:
            return
        glosses: list[str] = json.loads(definitions)
        for phrase in glosses:
            sequence = tokenize(phrase).split()
            for n in lengths:
                for i in range(len(sequence) - n + 1):
                    part = " ".join(sequence[i : i + n])
                    if (
                        len(part.replace(" ", "")) >= 4
                        and part.casefold() in self.targets[x]
                    ):
                        self.note(entry, sense, "mention", part)

    def measure(self, a: str, b: str) -> Marks:
        """Combine either direction, separating coverage and exact case."""
        x, y = a.casefold(), b.casefold()
        if x not in self.targets or y not in self.targets[x]:
            raise ValueError(f"Unregistered query {(x, y)}")

        def found(u: str, v: str, k: str) -> bool:
            return (u, v, k) in self.references

        def marked(k: str) -> int:
            return int(found(x, y, k) or found(y, x, k))

        p = found(x, y, "mention") or found(x, y, "synonym")
        q = found(y, x, "mention") or found(y, x, "synonym")
        return Marks(
            int(p or q),
            int(p),
            int(q),
            int(p and q),
            marked("mention_exact") or marked("synonym_exact"),
            marked("mention"),
            int(found(x, y, "mention") and found(y, x, "mention")),
            marked("synonym"),
            marked("synonym_exact"),
            marked("entry_synonym"),
            marked("opposite"),
            marked("kind"),
            marked("relative"),
            marked("form"),
            int(x in self.spellings and y in self.spellings),
            int(x in self.exact and y in self.exact),
        )

    def scanned(self) -> Iterator[tuple[str, ...]]:
        """Retain evidence addresses, avoiding exported text from definitions."""
        for key, address in sorted(self.references.items()):
            yield (*key, *map(str, address))


def external(folder: Path, inventory: Path = DEST) -> None:
    """Scan each of the three evaluation tables exactly once."""
    verify(folder)
    asked = proposals(folder)
    index = Index(asked)
    if any(x.casefold() != x or y.casefold() != y for x, y in asked):
        raise ValueError("Case-fold expressions before the case-sensitive comparison")
    with connect(inventory) as db:
        for row in db.execute(
            "SELECT id, head FROM entries NOT INDEXED WHERE source=''"
        ):
            index.head(*row)
        for row in db.execute(
            "SELECT entry, sense,kind,target FROM relations NOT INDEXED WHERE source=''"
        ):
            index.relation(*row)
        for row in db.execute("SELECT entry,sense,glosses FROM senses NOT INDEXED"):
            index.gloss(*row)
    table(folder / "evidence.tsv", "x y category entry sense", index.scanned())
    table(
        folder / "heads.tsv",
        "word found exact",
        (
            (k, str(int(k in index.spellings)), str(int(k in index.exact)))
            for k in sorted(index.targets)
        ),
    )
    table(
        folder / "dictionary.tsv",
        " ".join(("x", "y", *Marks._fields)),
        ((x, y, *map(str, index.measure(x, y))) for x, y in sorted(asked)),
    )
    print(
        len(asked),
        "pairs,",
        len(index.spellings),
        "distinct heads,",
        len(index.references),
        "directed records",
    )


def read_marks(folder: Path) -> dict[Pair, Marks]:
    """Recover the complete frozen query inventory."""
    labels = {}
    with (folder / "dictionary.tsv").open(encoding="utf-8") as f:
        if tuple(next(f).strip().split()) != ("x", "y", *Marks._fields):
            raise ValueError("Wrong evidence fields")
        for line in f:
            x, y, *data = line.rstrip("\n").split("\t")
            if (x, y) in labels or set(data) - {"0", "1"}:
                raise ValueError("Duplicate or invalid evidence")
            labels[(x, y)] = Marks(*map(int, data))
    if set(labels) != proposals(folder):
        raise ValueError("Unasked or missing dictionary entries")
    return labels


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    external(parser.parse_args().root)
