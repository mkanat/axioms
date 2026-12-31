"""Look for verified references at placements already scored for the opening study."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.prose.opening.ledger import DATA, Matrix, Text, decisions

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.corpus.links.lookup import Link, Page, Target
    from ai.training.prose.opening.ledger import Tokens

WORK = DATA / "reference"


class Event(NamedTuple):
    """First complete proposal for a physical placement of the opening X."""

    row: int
    offset: int
    width: int


def successes(split: str, text: Text) -> Iterator[Event]:
    """Repeat the first-event selection without using the editorial record."""
    sites = Matrix(DATA)
    seen: set[Event] = set()
    n = 0
    for d in decisions(DATA / f"{split}.votes"):
        h = sites.site(d.move.index).step
        loc = Event(d.row, d.cut + h, d.width)
        if h + d.width > 6 or loc in seen:
            continue
        seen.add(loc)
        words = text.row(d.row)
        if (
            len(words) >= d.cut + 6
            and words[: d.width] == words[loc.offset : loc.offset + d.width]
        ):
            n += 1
            yield loc
    with (DATA / f"{split}.placement").open(encoding="ascii") as rows:
        expected = [
            int(items[4])
            for line in rows
            if (items := line.split())[0] == "first_event"
        ]
    if [n] != expected:
        raise ValueError(("First-event total mismatch", n, expected))


class Label(NamedTuple):
    """Endpoint coverage and an exact target only if independently verified."""

    coverage: str
    span: Link | None = None
    page: int | None = None


def cover(
    start: int, width: int, spans: list[Link], lookup: Callable[[int], Target]
) -> Label:
    """Classify partial overlaps separately from complete and absent labels."""
    stop = start + width
    overlap = False
    for s in spans:
        if s.start <= start and stop <= s.stop:
            how = "exact" if (start, stop) == (s.start, s.stop) else "inside"
            target = lookup(s.target)
            return Label(how, s, target.page if target.status == "exact" else None)
        if s.start < stop and start < s.stop:
            overlap = True
    return Label("overlap" if overlap else "absent")


def occurrences(
    text: Text, page: Page, words: Tokens, refs: References, event: Event
) -> Iterator[tuple[int, Label]]:
    """Re-align full X in all other paragraphs of one article, in reading order."""
    for row in range(page.first, page.stop):
        if row == event.row:
            continue
        row_words = text.row(row)
        matches = [
            i
            for i, u in enumerate(row_words)
            if u == words[0] and tuple(row_words[i : i + len(words)]) == words
        ]
        if matches:
            spans = refs.links(row)
            for i in matches:
                yield row, cover(i, len(words), spans, refs.target)


def contrast(a: Label, b: Label) -> str:
    """Require two separate links to compare destinations."""
    if a.span == b.span and a.span is not None:
        return "same_span"
    if a.page is None or b.page is None:
        return "unverified"
    how = f"{a.coverage}_{b.coverage}"
    return how + ("_same" if a.page == b.page else "_different")


class Record(NamedTuple):
    """One event and occurrences of the same folded Mass in other paragraphs."""

    here: Label
    there: Label
    earlier: list[Label]
    later: list[Label]

    def pairs(self) -> Iterator[tuple[str, Label, Label]]:
        """Find the nearest verified earlier and later instances independently."""
        unknown = Label("absent")
        left = next((t for t in reversed(self.earlier) if t.page is not None), unknown)
        right = next((t for t in self.later if t.page is not None), unknown)
        yield "within", self.here, self.there
        yield "source_earlier", self.here, left
        yield "source_later", self.here, right
        yield "copy_earlier", self.there, left
        yield "copy_later", self.there, right
        yield "earlier_later", left, right

    def statuses(self) -> Iterator[tuple[str, str]]:
        """Report every coverage category, including missing destinations."""
        for area, sample in (("source", self.here), ("copy", self.there)):
            yield area, sample.coverage
            if sample.span is not None:
                yield (
                    f"{area}_destination",
                    "verified" if sample.page is not None else "unknown",
                )

        for where, labels in (
            ("earlier", self.earlier),
            ("later", self.later),
            ("others", self.earlier + self.later),
        ):
            verified = {u.page for u in labels if u.page is not None}
            if not labels:
                yield where, "no_match"
            elif not verified:
                yield where, "no_verified"
            else:
                yield where, "agreed" if len(verified) == 1 else "mixed"
            if any(u.page is not None and u.coverage == "exact" for u in labels):
                yield f"{where}_exact", "verified"
            n = len({u.span for u in labels if u.page is not None})
            if n >= 2:
                yield f"{where}_multiple", "agreed" if len(verified) == 1 else "mixed"

        for relation, a, b in self.pairs():
            yield relation, contrast(a, b)

    def trace(self) -> Iterator[str | int]:
        """Store the disjoint span states only for auditing specific events."""
        for name, a, b in self.pairs():
            if name == "within":
                yield a.coverage
                yield b.coverage
            yield contrast(a, b)


def record(text: Text, page: Page, refs: References, e: Event) -> Record:
    """Join labels after identifying a successful placement."""
    words = tuple(text.row(e.row, e.width))
    spans = refs.links(e.row)
    earlier = []
    later = []
    for row, label in occurrences(text, page, words, refs, e):
        (earlier if row < e.row else later).append(label)
    return Record(
        cover(0, e.width, spans, refs.target),
        cover(e.offset, e.width, spans, refs.target),
        earlier,
        later,
    )


def examine(split: str) -> None:
    """Recheck the exact placement cohort and write machine-readable counts."""
    WORK.mkdir(exist_ok=True, parents=True)
    text = Text(ROOT / "prose" / split)
    counts: Counter[tuple[str, str, str]] = Counter()
    pages: set[int] = set()
    with (
        Paragraphs(split) as ps,
        References(split) as refs,
        (WORK / f"{split}.events").open("w", encoding="ascii") as out,
    ):
        for e in successes(split, text):
            page = ps.by_row(e.row)
            tags = [
                "all",
                "one" if e.width == 1 else "wider",
                "first" if e.row == page.first else "later",
            ]
            if page.page not in pages:
                tags.append("first_success")
                pages.add(page.page)
            r = record(text, page, refs, e)
            print(*e, *r.trace(), file=out)
            for tag in tags:
                counts[(tag, "events", "n")] += 1
                for aspect, status in r.statuses():
                    counts[(tag, aspect, status)] += 1
    with (WORK / f"{split}.labels").open("w", encoding="ascii") as out:
        print("group aspect status events", file=out)
        for key, n in sorted(counts.items()):
            print(*key, n, file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    examine(parser.parse_args().split)
