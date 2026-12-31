"""Audit possible reuse anywhere in the training articles, independently of voting."""

from __future__ import annotations

import argparse
import mmap
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.initials.expand.score import trials

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.expand.observe import Form
    from ai.training.initials.expand.score import Trial

FORM_RULES = ("common", "literal", "passage", "align", "rotate", "omit")
WORD_RULES = (
    "raw",
    "plain",
    "chosen",
    "full_all",
    "full_top",
    "full_read",
    "full_mixed",
    "full_matched",
    "closer_read",
    "ties_read",
)


class Audit(NamedTuple):
    """Remember only the observed strings and which answers matched."""

    kind: str
    prior: Form
    mass: str
    name: Form
    word: str
    hits: tuple[str, ...]

    @classmethod
    def from_trial(cls, t: Trial) -> Audit:
        """Prepare checks after the predictions have been fixed."""
        q = t.case.prompt
        matched: list[str] = []
        for f in FORM_RULES:
            if t.guess.choices[f] == t.form():
                matched.append(f)
        for w in WORD_RULES:
            if t.guess.followers[w] == t.case.answer:
                matched.append(w)
        name = tuple(t.form().split()) if t.marked() else ()
        return cls(
            t.case.kind,
            q.local(5),
            q.short.casefold(),
            name,
            t.case.answer,
            tuple(matched),
        )

    def checks(self) -> Iterator[Form]:
        """Include the expanded as well as the compressed version of a prefix."""
        if self.name and len(self.prior) == 5:
            yield (*self.prior, self.mass)
            yield self.prior + self.name
        if self.kind != "immediate" and self.word.isalpha():
            yield self.mass, self.word
            if self.name:
                yield (*self.name, self.word)

    def panels(self, seen: set[Form]) -> Iterator[str]:
        """Expose reuse with any capitalization, anywhere in one paragraph."""
        if self.name and len(self.prior) == 5:
            kind = "natural" if self.kind != "contract" else "constructed"
            if (
                *self.prior,
                self.mass,
            ) not in seen and self.prior + self.name not in seen:
                yield kind + "-fresh"
            else:
                yield kind + "-seen"
        if self.kind == "immediate" or not self.word.isalpha():
            return
        if (self.mass, self.word) not in seen:
            if self.kind in {"plain", "later"}:
                yield "bare-new-pair"
            if self.name:
                yield self.kind + "-new-pair"
                if (*self.name, self.word) in seen:
                    yield self.kind + "-name-pair"


def contains_all(wanted: set[Form]) -> set[Form]:
    """Use the existing four exact-position indices. Limit resident mapped pages."""
    found: set[Form] = set()
    for part in shards():
        table = Index(part.directory)
        for i, text in enumerate(sorted(wanted - found)):
            if table.contains(table.encode(text)):
                found.add(text)
            if i % 50 == 49:
                for data in (table.text, table.positions):
                    mapping = data.obj
                    if isinstance(mapping, mmap.mmap) and hasattr(mapping, "madvise"):
                        mapping.madvise(mmap.MADV_DONTNEED)
                    del mapping
                del data
        del table
        print(part.name, len(found), "of", len(wanted), flush=True)
    return found


def report(split: str) -> None:
    """Keep uncovered labels in the observed denominators."""
    cases = [
        Audit.from_trial(t)
        for t in trials(split, Counter(), supply=False)
        if t.marked() or t.case.kind in {"later", "plain"}
    ]
    seen = contains_all({x for c in cases for x in c.checks()})
    hits: dict[str, Counter[str]] = defaultdict(Counter)
    for c in cases:
        for panel in c.panels(seen):
            hits[panel]["n"] += 1
            hits[panel].update(c.hits)
    print("label panel n", *FORM_RULES)
    print("next panel n", *WORD_RULES)
    for panel, count in sorted(hits.items()):
        if panel.endswith("pair"):
            print("next", panel, count["n"], *(count[r] for r in WORD_RULES))
        else:
            print("label", panel, count["n"], *(count[r] for r in FORM_RULES))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "test"))
    report(cli.parse_args().split)
