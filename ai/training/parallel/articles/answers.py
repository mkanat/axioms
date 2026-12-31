"""After prediction, retrieve author continuations and audit text reuse."""

from __future__ import annotations

import argparse
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles import overlap
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles import positions
from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.origins import END, OUT, prompts
from ai.training.parallel.articles.propose import horizon
from ai.training.parallel.articles.words.run import WORK, keys

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt


class Author(NamedTuple):
    """Keep a complete page for after-the-fact analysis of prior text only."""

    prompt: Prompt
    first: int
    rows: tuple[Row, ...]
    words: tuple[str, ...]

    def paragraph(self, i: int) -> Row:
        """Read an absolute paragraph position on the same held-out page."""
        if not self.first <= i <= self.prompt.row:
            raise ValueError("Outside the available article")
        return self.rows[i - self.first]

    def response(self) -> Row:
        """Compare as many as six actual positions, including a possible End."""
        return horizon(self.whole()[:-1])

    def whole(self) -> Row:
        """Allow every remaining position before the paragraph boundary."""
        q = self.prompt
        row = self.paragraph(q.row)
        if (
            row[: len(q.start)] != q.start
            or self.paragraph(q.previous) != q.old + q.tail
        ):
            raise ValueError("Prompt and author text diverge")
        return (*row[len(q.start) :], END)

    def prior(self) -> Iterator[str]:
        """Never join two earlier paragraphs or append the hidden ending."""
        yield from self.words[: self.prompt.row - self.first]
        yield padded(self.prompt.start)

    def phrases(self) -> tuple[str, str] | None:
        """Ask about the exact lexical payload and the join with three earlier words."""
        answer = lexical(self.response())
        if len(answer) < 2:
            return None
        return " ".join(answer), " ".join(lexical(self.prompt.start)[-3:] + answer)


def padded(row: Row) -> str:
    """Use spaces at both ends to exclude substring-only matches."""
    return " " + " ".join(lexical(row)) + " "


def authors(split: str) -> Iterator[Author]:
    """Obtain held-out text for evaluation after output files are complete."""
    corpus = Articles(split)
    for name, group in groupby(prompts(split), key=lambda q: q.page):
        page = corpus.by_id(name)
        rows = tuple(tuple(line.split()) for line in corpus.paragraphs(page))
        words = tuple(map(padded, rows))
        for q in group:
            yield Author(q, page.first, rows, words)


def prepare(split: str) -> None:
    """Audit short rows embedded inside longer training paragraphs as well."""
    typed = set()
    short = set()
    for record, p in zip(authors(split), panels(split), strict=True):
        q = record.prompt
        if q.key() != (p.row, p.cut):
            raise ValueError("Inconsistent proposal identifiers")
        for i in (q.row, *p.sources):
            row = record.paragraph(i)
            if len(row) < overlap.LIMIT:
                short.add(positions.query((), row))
        phrases = record.phrases()
        if phrases:
            typed.update(phrases)
        full = lexical(record.whole())
        if len(full) >= 2:
            typed.add(" ".join(full))
    folder = OUT / f"{split}.short"
    positions.count(folder, short)
    positions.verify(folder, step=1)
    WORK.mkdir(exist_ok=True, parents=True)
    with (WORK / f"{split}.keys").open("w", encoding="utf-8") as f:
        for key in sorted(typed):
            f.write(key + "\n")
    print(split, len(typed), "word sequences", len(short), "short rows")


class Screening(NamedTuple):
    """Keep these filters separate from every stage of construction."""

    overlap: set[int]
    short: positions.Cells
    seen: dict[str, bool]

    @classmethod
    def read(cls, split: str) -> Screening:
        """Match original overlap reports and separate alphabetic scans."""
        blocked = {
            r
            for r, m in overlap.read(overlap.OUT / f"{split}.tsv")
            if m.whole or m.width >= overlap.LIMIT
        }
        raw = positions.read(OUT / f"{split}.short")
        words = keys(WORK / f"{split}.keys")
        with (WORK / f"{split}.hits").open(encoding="utf-8") as f:
            known = {x: int(y) >= 0 for x, y in zip(words, f, strict=True)}
        return cls(blocked, raw, known)

    def embedded(self, record: Author, ids: tuple[int, ...]) -> bool:
        """Check shorter agreements even when neither boundary is shared."""
        return any(
            self.short[positions.query((), record.paragraph(i))]
            for i in ids
            if len(record.paragraph(i)) < overlap.LIMIT
        )

    def fresh(self, record: Author) -> bool:
        """Compare the entire lexical remainder as one sequence."""
        words = lexical(record.whole())
        if len(words) < 2:
            return False
        payload = " ".join(words)
        phrase = " " + payload + " "
        return not self.seen[payload] and not any(
            phrase in line for line in record.prior()
        )

    def novelty(self, record: Author) -> tuple[bool, bool]:
        """Count only multiword targets missing as a unit from all visible text."""
        terms = record.phrases()
        if not terms:
            return False, False
        payload, joined = terms
        own = " " + payload + " "
        if any(own in line for line in record.prior()):
            return False, False
        return not self.seen[payload], not self.seen[joined]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    prepare(cli.parse_args().split)
