"""Reconstruct both ordinary ballots from sources preceding either experiment."""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from typing import TYPE_CHECKING

from .source import MISSING, PROSE, padded, same

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from .source import Files, Opening, Training, Words


def top(replies: Iterable[Words]) -> list[Words]:
    """Return every mode, in order of the first contributing occurrence."""
    counts = Counter(replies)
    n = max(counts.values())
    return [answer for answer, count in counts.items() if count == n]


def column(replies: list[Words], selected: Words = ()) -> Words:
    """Elect one position at a time, retaining chronological order."""
    live = [r for r in replies if r[: len(selected)] == selected]
    for k in range(len(selected), 6):
        if len(live) == 1:
            break
        winner = Counter(r[k] for r in live).most_common(1)[0][0]
        live = [r for r in live if r[k] == winner]
        if not winner:
            break
    return live[0]


def widest(
    prefix: Words, source: Words | memoryview[int], positions: Iterable[int]
) -> tuple[int, list[Words]]:
    """Find the widest matching suffix and its full replies, respecting End."""
    width = 0
    retained: list[Words] = []
    for p in positions:
        if source[p] != prefix[-1]:
            continue
        w = 1
        while w < len(prefix) and p >= w and source[p - w] == prefix[-1 - w]:
            w += 1
        if w > width:
            width = w
            retained.clear()
        if w == width:
            retained.append(padded(tuple(source[p + 1 : p + 7]), 6))
    return width, retained


def pilot_literal(
    train: Training, prefix: Words
) -> tuple[int, Words, Words, Words, Words]:
    """Recount One and Short from all matching pilot positions, including ties."""
    for k in (3, 2, 1):
        posts = train.postings(prefix[-k:])
        if posts:
            break
    else:
        return 0, MISSING, MISSING, MISSING, MISSING
    origins = sorted(train.positions[i] for i in posts)
    width, replies = widest(prefix, train.text, origins)
    whole, first = top(replies), top(r[:1] for r in replies)
    one = whole[0]
    for w in reversed(range(1, width)):
        if len(whole) == len(first) == 1:
            break
        counts: Counter[Words] = Counter()
        for i in train.postings(prefix[-min(w, 3) :]):
            p = train.positions[i]
            if w > 3 and tuple(train.text[p - w + 1 : p + 1]) != prefix[-w:]:
                continue
            if len(first) > 1:
                counts[(train.text[p + 1],)] += 1
            if len(whole) > 1:
                counts[padded(tuple(train.text[p + 1 : p + 7]), 6)] += 1
        for tied in (first, whole):
            if len(tied) > 1:
                best = max(counts[r] for r in tied)
                tied[:] = [r for r in tied if counts[r] == best]
    return width, one, column(replies), whole[0], column(replies, first[0])


def history(
    q: Opening, prior: Words, width: int, one: tuple[Words, Words]
) -> tuple[Words, Words]:
    """All earlier paragraphs vote. Current witnesses need six known successors."""
    visible = prior + q.prefix
    local, replies = widest(q.prefix, visible, range(len(visible) - 6))
    if not local:
        return one
    take = local > width or (local >= 2 and local + 1 >= width)
    return (
        top(replies)[0] if take else one[0],
        column(replies) if local >= width else one[1],
    )


class Exchange:
    """Find a sealed change using only its request number."""

    def __init__(self, files: Files, path: Path) -> None:
        """Check the record size of the sparse ledger."""
        self.words = files.read(path)
        same(path, len(self.words) % 7, 0)

    def read(self, n: int, fallback: Words) -> Words:
        """Return the complete replacement, or the unaltered One response."""
        records = range(0, len(self.words), 7)
        at = bisect_left(records, n, key=self.words.__getitem__) * 7
        if at >= len(self.words) or self.words[at] != n:
            return fallback
        result = tuple(self.words[at + 1 : at + 7])
        if result != MISSING:
            same(("early End", n), result, padded(result, 6))
        return result


class Ordinary:
    """Independently select Combined, History, Strong or Short, and One."""

    def __init__(self, files: Files, train: Training) -> None:
        """Keep the original sources for both tasks in the declared order."""
        self.train = train
        self.pilot = files.pilot
        self.pages = files.read(files.target / "pages")
        self.starts = files.read(files.target / "starts")
        self.text = files.read(files.target / "text")
        literal = files.prose / "literal"
        split = files.split
        self.one = files.read(literal / f"{split}.one")
        self.three = files.read(literal / f"{split}.three")
        self.ties = files.read(literal / f"{split}.ties")
        default = "short" if files.pilot else "strong"

        def ledger(folder: Path, tag: str) -> Exchange:
            return Exchange(files, folder / f"{split}.{tag}")

        def external(name: str, tag: str) -> Exchange:
            path = PROSE / name
            return ledger(path / "pilot" if files.pilot else path, tag)

        self.exchanges: list[dict[str, Exchange]] = []
        for k, task in enumerate(("six", "next")):
            self.exchanges.append(
                {
                    "combined": ledger(files.prose / "combined", task),
                    "strong": ledger(literal, f"{default}_{task}"),
                    "return": ledger(
                        files.prose / "returns/support",
                        ("whole.replies", "column.replies")[k],
                    ),
                    "history": external("history", ("sixchange", "change")[k]),
                    "opening": external("opening", ("primary", "column")[k]),
                    "interval": external("history", "J-rest"),
                    "agreement": ledger(files.prose / "partners", "agreement"),
                    "joint": external("joint", task),
                    "tie": external("history", "J-both"),
                }
            )

    def prior(self, q: Opening) -> Words:
        """Separate completed paragraphs at the current article boundary."""
        row = q.row
        while row and self.pages[row] == self.pages[row - 1]:
            row -= 1
        return tuple(self.text[self.starts[row] : self.starts[q.row]])

    def literal(self, q: Opening) -> tuple[int, Words, Words, Words, Words]:
        """Check the source origins and the chosen Short or Strong tie ballot."""
        n = q.n
        width, _, _, whole, _, first, support, _ = self.one[8 * n : 8 * n + 8]
        smaller = self.three[8 * n]
        defer = not self.pilot and smaller and width == smaller + 1 and support < 2
        a = self.ties[6 * n]
        b = self.ties[6 * n + (4 if defer else 1)]

        def reply(p: int, w: int) -> Words:
            same(("literal origin", n), bool(p), bool(w))
            if not p:
                return MISSING
            same(
                ("literal suffix", n),
                tuple(self.train.text[p - w + 1 : p + 1]),
                q.prefix[-w:],
            )
            return padded(tuple(self.train.text[p + 1 : p + 7]), 6)

        result = (
            width,
            reply(whole, width),
            reply(first, width),
            reply(a, width),
            reply(b, smaller if defer else width),
        )
        if self.pilot:
            same(("pilot literal", n), result, pilot_literal(self.train, q.prefix))
        return result

    def read(self, q: Opening) -> list[Words]:
        """Check the priority rule and agreement with each sparse ordinary ledger."""
        width, full, first, short, short_first = self.literal(q)
        prior = self.prior(q)
        local = history(q, prior, width, (full, first))
        result: list[Words] = []
        for k, (one, strong) in enumerate(((full, short), (first, short_first))):
            proposals = {
                name: source.read(q.n, one)
                for name, source in self.exchanges[k].items()
            }
            same(("history", q.n, k), proposals["history"], local[k])
            same(("strong", q.n, k), proposals["strong"], strong)
            methods = ["return"]
            if local[k] != q.prefix[-6:]:
                methods.append("history")
            if not prior:
                methods.append("opening")
            if k or full == first:
                methods.append("interval")
            if k:
                methods.append("agreement")
            methods.append("joint")
            if k or full == first:
                methods.append("tie")
            depth = 1 if k else 6
            active = (
                proposals[m] for m in methods if proposals[m][:depth] != one[:depth]
            )
            combined = next(active, strong) if strong[0] else strong
            same(("combined", q.n, k), proposals["combined"], combined)
            result.extend(
                padded(r[: 6 - q.h], 3) for r in (combined, local[k], strong, one)
            )
        return result
