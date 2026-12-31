"""Show actual source revisions, physical choices and possible partitions after writing."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.free.reading.material import Vocabulary
from ai.training.prose.free.sample import GROUPS
from ai.training.prose.free.sources.origins import events, following, move
from ai.training.prose.free.sources.passages import partition
from ai.training.prose.free.sources.records import Book
from ai.training.prose.free.sources.run import SCRATCH
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.free.sample import Opening
    from ai.training.prose.free.sources.records import Trace


class Source(NamedTuple):
    """Locate a real word in an article revision without using any links as clues."""

    corpus: Paragraphs
    starts: memoryview[int]

    def locate(self, p: int) -> str:
        """Include title, source URL and exact version at this position."""
        i = bisect_right(self.starts, p) - 1
        if i < 0 or i >= len(self.corpus) or p >= self.starts[i + 1] - 1:
            raise ValueError(("Outside paragraph", p))
        page = self.corpus.by_row(i)
        return (
            f"{page.title} {page.url} {page.revision_url}"
            f" (row {i}, token {p - self.starts[i]})"
        )


class Display(NamedTuple):
    """Display each record with both origin choices and retrospective witnesses."""

    book: Book
    names: Vocabulary
    train: Source
    held: Source

    def print_trace(self, q: Opening, method: str, drafts: dict[str, Trace]) -> None:
        """Show only actual commitments and distinguish them from possible sources."""
        t = drafts[method]
        text = t.answer.words
        end = self.book.cut(q)
        prompt = tuple(self.book.words[self.book.starts[q.row] : end])
        show = self.names.show
        print(q.n, self.held.locate(end - 1))
        print("Prompt", show(prompt))
        print(method, show(text), t.answer.stop)
        author = drafts["author"].answer
        print("Author", show(author.words), author.stop)
        print("Widths", *(r.train.width for r in t.rows))
        print("First losses", *events(t))
        if method == "combined6" and t.steps[0].via == "confirmed":
            change = move(self.book, q, t)
            print("Exchange", show(change.y), "to", show(change.x), "at", change.offset)
            print("Original", show(following(self.book.training, change.origin)))
        for d in t.steps:
            start = d.offset
            where = self.train.locate(d.origin) if d.origin else "no training origin"
            print(start, d.via, where, show(text[start : start + d.taken]))
        pieces = partition(t.rows, len(text))
        if pieces is None:
            print("No available partition")
            return
        for part in pieces:
            src = self.train if part.source == "T" else self.held
            where = src.locate(part.site - (part.stop - part.start) + 1)
            print("Possible", part.source, where, show(text[part.start : part.stop]))


def show(split: str, group: str, method: str, numbers: set[int]) -> None:
    """Find selected issued openings in the full corpus by request number."""
    book = Book(home(pilot=False), split, pilot=False)
    starts = memoryview(mapped(book.base / "links" / "index" / "starts")).cast("I")
    with Paragraphs("train") as train, Paragraphs(split) as held:
        d = Display(
            book,
            Vocabulary(book.base, split),
            Source(train, starts),
            Source(held, book.starts),
        )
        for panel, drafts in book.traces(SCRATCH / split):
            if panel.group == group and panel.opening.n in numbers:
                d.print_trace(panel.opening, method, drafts)
                numbers.remove(panel.opening.n)
                if not numbers:
                    return
    raise ValueError(("Missing cases", numbers))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("number", type=int, nargs="+")
    parser.add_argument("--method", default="combined6")
    args = parser.parse_args()
    show(args.split, args.group, args.method, set(args.number))
