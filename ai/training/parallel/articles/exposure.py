"""Check availability of each required Mass in training and visible prompts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Screening, authors
from ai.training.parallel.articles.evaluate import units
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.origins import END, HISTORY, LIMIT, OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.answers import Author
    from ai.training.parallel.articles.forecast import Answers

SHORT = (
    "copy",
    "reuse",
    "single",
    "agreement",
    "two",
    "greedy12",
    "whole12",
    "together",
)
WHOLE = ("origin_copy", "origin_moved", "vote_copy", "vote_both")
VISIBLE = ("copy", "reuse", "single", "agreement", *WHOLE)


def unseen(split: str) -> set[str]:
    """Test each alphabetic Mass against all four case-folded vocabularies."""
    missing = {w for rec in authors(split) for w in lexical(rec.whole())}
    for part in shards():
        with (part.directory / "words").open(encoding="utf-8") as f:
            missing.difference_update(line.removesuffix("\n") for line in f)
    return missing


def visible(record: Author) -> set[str]:
    """Use only the text actually available to the within-article procedures."""
    q = record.prompt
    tokens = set(folded(q.start))
    for i in range(max(record.first, q.row - HISTORY), q.row):
        tokens.update(folded(record.paragraph(i)))
    return tokens


class Access(NamedTuple):
    """Evaluate a target on the observed set of spellings."""

    required: set[str]
    prompt: set[str]
    missing: set[str]
    fresh: bool

    def groups(self) -> Iterator[str]:
        """Distinguish unseen words from unseen combinations of known words."""
        yield "all"
        if self.required <= self.prompt:
            yield "visible_all"
        words = {w for w in self.required if w.isalpha()}
        if not words:
            return
        yield "with_word"
        unknown = words & self.missing
        unshown = words - self.prompt
        if unknown:
            yield "unknown_training"
            if not unshown:
                yield "unknown_training_visible_words"
        if unshown:
            yield "unknown_prompt"
        if unknown & unshown:
            yield "unknown_both"
        if self.fresh:
            yield "new_sequence"
            if not unknown:
                yield "new_sequence_known_words"

    def verify(self, successful: set[str]) -> None:
        """Fail if a reported recovery needs a Mass missing from its source."""
        if self.required - self.prompt and not successful.isdisjoint(VISIBLE):
            raise ValueError("Missing visible spelling")
        absent = self.required & self.missing
        if absent and not successful.isdisjoint(("whole12", "greedy12")):
            raise ValueError("Missing trained spelling")
        if absent - self.prompt and successful:
            raise ValueError("Unseen in both sources")


@dataclass
class Totals:
    """Count each occurrence and independent article coverage separately."""

    requests: int = 0
    pages: set[str] = field(default_factory=set)
    hits: Counter[str] = field(default_factory=Counter)
    articles: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))

    def add(self, page: str, successful: set[str]) -> None:
        """Allow overlapping cuts within an article but count the article once."""
        self.requests += 1
        self.pages.add(page)
        for name in successful:
            self.hits[name] += 1
            self.articles[name].add(page)


type Panels = dict[tuple[str, str], Totals]


def compare(
    totals: Panels, page: str, access: Access, case: tuple[str, Row, Answers]
) -> None:
    """Score only the methods chosen for the availability diagnostic."""
    length, ref, answers = case
    methods = SHORT if length == "six" else WHOLE
    correct = {k for k in methods if answers[k] == ref}
    access.verify(correct)
    for group in access.groups():
        totals[(length, group)].add(page, correct)


def collect(split: str) -> Panels:
    """Read the recorded outputs once and score both horizons."""
    outside = unseen(split)
    screen = Screening.read(split)
    totals: Panels = defaultdict(Totals)
    for unit in units(split):
        if not unit.retained(screen):
            continue
        record = unit.record
        known = visible(record)
        full = folded(record.whole())
        six = full[:LIMIT]
        a = Access(set(six) - {END}, known, outside, screen.novelty(record)[0])
        b = Access(set(full) - {END}, known, outside, screen.fresh(record))
        page = record.prompt.page
        compare(totals, page, a, ("six", six, unit.short))
        compare(totals, page, b, ("whole", full, unit.whole))
    return totals


def report(split: str) -> None:
    """Retain denominators explicitly, including zero-success rows."""
    totals = collect(split)
    path = OUT / "results"
    path.mkdir(parents=True, exist_ok=True)
    with (path / f"{split}.exposure.tsv").open("w", encoding="utf-8") as f:
        print(
            "horizon",
            "group",
            "requests",
            "articles",
            "name",
            "hits",
            "hit_articles",
            sep="\t",
            file=f,
        )
        for (kind, group), s in sorted(totals.items()):
            for name in SHORT if kind == "six" else WHOLE:
                print(
                    kind,
                    group,
                    s.requests,
                    len(s.pages),
                    name,
                    s.hits[name],
                    len(s.articles[name]),
                    sep="\t",
                    file=f,
                )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    report(cli.parse_args().split)
