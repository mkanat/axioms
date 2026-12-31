"""Supply the rest of the notice from the earlier book and an earlier notice."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.errata.open.streams import Cut
    from ai.training.parallel.revision.errata.open.writer import Book


class Site(NamedTuple):
    """A particular observed occurrence of one word."""

    at: int
    left: Row
    right: Row

    def excerpt(self, word: str, before: int, after: int) -> Row:
        """Report the actual interval around this occurrence, without padding."""
        if before > len(self.left) or after > len(self.right):
            return ()
        return (*self.left[len(self.left) - before :], word, *self.right[:after])


class Span(NamedTuple):
    """Offsets of the passage shared by a prior notice and prior body text."""

    start: int
    end: int
    before: int
    after: int
    offset: int

    def rank(self) -> tuple[int, int, int, int]:
        """Favor longer excerpts, then the more balanced ones and earlier places."""
        return (
            self.end - self.start,
            min(self.before, self.after),
            -self.start,
            -self.offset,
        )


def sites(text: bytearray, word: str) -> Iterator[Site]:
    """Read up to 32 occurrences, keeping each within its original paragraph."""
    key = b" " + word.encode() + b" "
    start = 0
    for _ in range(32):
        i = text.find(key, start)
        if i < 0:
            return
        a = text.rfind(b"\n", 0, i) + 1
        b = text.index(b"\n", i)
        yield Site(
            i,
            tuple(text[a:i].decode().split()),
            tuple(text[i + len(key) : b].decode().split()),
        )
        start = i + len(key) - 1


def spans(text: bytearray, tail: Row) -> Iterator[Span]:
    """Align on a second use of the quoted Mass in the rest of a notice."""
    x = tail[0]
    slots = [i for i in range(2, len(tail)) if tail[i] == x]
    if not slots:
        return
    for source in sites(text, x):
        for place in slots:
            k = m = 0
            while (
                k < len(source.left)
                and place - k > 2
                and tail[place - k - 1] == source.left[-k - 1]
            ):
                k += 1
            while (
                m < len(source.right)
                and place + m + 1 < len(tail)
                and tail[place + m + 1] == source.right[m]
            ):
                m += 1
            if any(
                w.isalpha()
                for w in (*tail[place - k : place], *tail[place + 1 : place + m + 1])
            ):
                yield Span(place - k, place + m + 1, k, m, source.at)


class Completion(NamedTuple):
    """Complete endings and the interval actually transferred, if any."""

    answers: dict[str, Row]
    proposal: Span | None
    at: int | None


def finish(book: Book, cut: Cut, word: str) -> Completion:
    """Construct complete continuations before seeing any part of the new ending."""
    old = book.prior.get((cut.bridge, cut.quote), ())
    end = (word, cut.close) if word else ()
    revised = tuple(word if x == old[0] else x for x in old) if old and word else end
    answers = {
        "literal": old,
        "stop": end,
        "change": revised,
        "first": revised,
        "fixed": revised,
        "nearby": revised,
    }
    if not old or not word or word not in book.counts:
        return Completion(answers, None, None)
    passage = max(spans(book.text, old), key=Span.rank, default=None)
    if passage is None:
        return Completion(answers, None, None)
    options = list(sites(book.text, word))

    def distance(item: Site) -> int:
        start, stop = sorted((item.at, passage.offset))
        return book.text.count(b" ", start, stop)

    used = None
    for name in ("first", "nearby", "fixed"):
        k, m = (2, 2) if name == "fixed" else (passage.before, passage.after)
        if name == "nearby":
            options.sort(key=distance)
        for s in options:
            excerpt = s.excerpt(word, k, m)
            if excerpt:
                answers[name] = (
                    *revised[: passage.start],
                    *excerpt,
                    *revised[passage.end :],
                )
                if name == "nearby":
                    used = s.at
                break
    return Completion(answers, passage, used)
