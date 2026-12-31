"""Apply the observed direction as a restriction before ranking local spellings."""

from __future__ import annotations

from collections import Counter
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import read
from ai.training.parallel.revision.errata.open.letters import Inventory, align
from ai.training.parallel.revision.errata.open.order import order
from ai.training.parallel.revision.errata.open.run import results
from ai.training.parallel.revision.errata.open.streams import cuts
from ai.training.parallel.revision.errata.open.writer import Writer, advance

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.parallel.revision.errata.open.run import Result
    from ai.training.parallel.revision.errata.open.writer import Book, Rank


class Entry(NamedTuple):
    """Store book positions before making a lexical comparison."""

    word: str
    cost: int
    before: bool
    after: bool
    simple: Rank
    learned: Rank


def local(writer: Writer, book: Book, x: str, offset: int) -> list[Entry]:
    """Test every distinct alphabetic word in the visible book."""
    items = []
    for y, n in book.counts.items():
        if not y.isalpha() or (cell := align(x, y)) is None:
            continue
        key = b" " + y.encode() + b" "
        rank = writer.rankings(writer.facts(x, y, cell), n)
        items.append(
            Entry(
                y,
                cell.width(),
                book.text.find(key, 0, offset + 1) >= 0,
                book.text.find(key, offset + 1) >= 0,
                rank["simple"],
                rank["learned"],
            )
        )
    return sorted(items, key=lambda item: item.word)


def choose(items: list[Entry], step: int) -> dict[str, str]:
    """Return each comparison with no restriction and with either sign."""
    cost = min(e.cost for e in items)
    subset = [e for e in items if e.cost == cost]
    answers: dict[str, str] = {}
    for name, choices in (("all", items), ("cheap", subset)):
        for term, sign in (("free", 0), ("ordered", step), ("reversed", -step)):
            kept = (
                [e for e in choices if (e.after if sign > 0 else e.before)]
                if sign
                else []
            )
            pool = kept or choices
            answers[f"{name}-simple-{term}"] = max(pool, key=lambda e: e.simple).word
            answers[f"{name}-learned-{term}"] = max(pool, key=lambda e: e.learned).word
    return answers


class Decision(NamedTuple):
    """Keep all comparison answers for the same original opening."""

    q: Result
    answers: dict[str, str]


def run() -> Iterator[Decision]:
    """Rebuild the original choice set and verify it before scoring."""
    writer = Writer(Inventory.load(), read("learn"))
    step = order()
    cases = (
        q for q in results("check") if q.scope == 2 and q.minimum > 1 and q.origin >= 0
    )
    for name, group in groupby(cases, key=lambda q: q.name):
        pending = {(q.row, q.stop): q for q in group}
        lines = (DEST / "parts" / name).read_bytes().splitlines()
        for c, book in advance(lines, list(cuts(lines)), writer.lexicon):
            q = pending.pop((c.row, c.stop), None)
            if q is None:
                continue
            origin = book.anchors[(c.bridge, c.quote)]
            items = local(writer, book, c.word, origin.at)
            predictions = choose(items, step)
            if (
                q.origin != origin.at
                or q.local != len(items)
                or q.answers["simple"] != predictions["all-simple-free"]
                or q.answers["learned"] != predictions["all-learned-free"]
            ):
                raise ValueError(f"Changed entries at {name}, {q.row}, {q.stop}")
            yield Decision(q, predictions)
        if pending:
            raise ValueError(f"Missing observations in {name}")


def show(data: Sequence[Decision]) -> None:
    """Compare at the same points in the book, including when both rules fail."""
    print(len(data), "books", len({e.q.name for e in data}))
    for method in data[0].answers:
        baseline = method.rsplit("-", 1)[0] + "-free"
        margin: Counter[str] = Counter()
        right = win = loss = 0
        for q, answers in data:
            correct = int(answers[method] == q.target)
            delta = correct - int(answers[baseline] == q.target)
            right += correct
            win += delta > 0
            loss += delta < 0
            margin[q.name] += delta
        print(
            method,
            right,
            "wins",
            win,
            "losses",
            loss,
            "book wins",
            sum(n > 0 for n in margin.values()),
            "book losses",
            sum(n < 0 for n in margin.values()),
        )


if __name__ == "__main__":
    decisions = list(run())
    show(decisions)
    show([e for e in decisions if not e.q.known and not e.q.prior])
    for query, answers in decisions:
        if query.name == "pg52506" and query.row == 1673:
            print(query.x, answers)
