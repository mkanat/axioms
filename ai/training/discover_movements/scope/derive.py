"""Move a final Collection out of the way before rewriting a shorter row."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.discovery import observe
from ai.training.discover_movements.mine import DATA, signatures
from ai.training.discover_movements.write import Writer

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.discover_movements.mine import Aligned, Words

type Decision = tuple[int, ...]
type Predictions = dict[str, Words]
RULES = (
    "rotation",
    "head",
    "last",
    "combined",
    "both",
    "start",
    "end",
    "optional",
    "width",
    "raw_head",
    "raw_start",
    "bare_start",
    "cross",
    "simple",
    "double",
)


class Possibility(NamedTuple):
    """One way to keep an interval in place after the rewrite."""

    tail: Words
    answer: Words


def tails(row: Words, mark: Words) -> Iterable[Words]:
    """Consider every length leaving room for three unsplit Collections."""
    if row[-len(mark) :] == mark:
        for d in range(1, len(row) - len(mark) - 2):
            yield row[-len(mark) - d : -len(mark)]


class Evidence:
    """Compare intersection at both origins with changing the position in one row."""

    def __init__(self, rotation: Sequence[Aligned], mark: Words) -> None:
        """Use the order discovered separately for erasing one particular Mass."""
        self.final = mark
        self.separator = rotation[0].order.remove
        full = Counter(t.pieces[0] for t in rotation if t.pieces[-1] == mark)
        self.full = full
        self.head = Counter((t[0], len(t)) for t in full.elements())
        self.last = Counter((t[-1], len(t)) for t in full.elements())
        self.width = Counter(len(t) for t in full.elements())
        self.start: Counter[Words] = Counter()
        self.bare: Counter[Words] = Counter()
        self.end: Counter[Words] = Counter()
        self.optional: Counter[Words] = Counter()
        self.raw_head: Counter[tuple[str, int]] = Counter()
        self.raw_last: Counter[tuple[str, int]] = Counter()
        self.raw_start: Counter[tuple[str, int]] = Counter()

    def scan(self, query: Iterable[Words]) -> None:
        """Count only queried stretches, regardless of where the writer puts them."""
        wanted = {t for row in query for t in tails(row, self.final)}
        heads = {(t[0], len(t)) for t in wanted}
        rows = {w for part in signatures(DATA / "train.txt").values() for _, w in part}
        for source in rows:
            if source[-len(self.final) :] != self.final:
                continue
            rest = source[: -len(self.final)]
            for d in range(1, len(rest) - 2):
                first = rest[:d]
                if first in wanted:
                    self.bare[first] += 1
                if rest[d] == self.separator:
                    self.start[first] += 1
                    self.raw_start[(first[0], d)] += 1
                    self.raw_last[(first[-1], d)] += 1
                t = rest[-d:]
                if (t[0], d) in heads:
                    self.raw_head[(t[0], d)] += 1
                if t in wanted:
                    self.end[t] += 1
                    self.optional[t] += (*rest[:-d], *self.final) in rows

    def scores(self, t: Words) -> dict[str, Decision]:
        """Compare distinct evidence that this interval can move as a whole."""
        d = len(t)
        a, b = self.start[t], self.end[t]
        key = t[0], d
        return {
            "cross": (self.full[t], min(self.head[key], self.raw_last[(t[-1], d)])),
            "simple": (a, min(self.raw_start[key], self.raw_last[(t[-1], d)])),
            "double": (self.full[t], min(self.head[key], self.last[(t[-1], d)])),
            "rotation": (self.full[t],),
            "head": (self.head[key],),
            "last": (self.last[(t[-1], d)],),
            "combined": (self.full[t], self.head[key]),
            "both": (min(a, b),),
            "start": (a,),
            "end": (b,),
            "optional": (self.optional[t],),
            "width": (self.width[d],),
            "raw_head": (self.raw_head[key],),
            "raw_start": (self.raw_start[key],),
            "bare_start": (self.bare[t],),
        }


class Nested:
    """Use one discovered movement while making another."""

    def __init__(self, writer: Writer, extra: Evidence) -> None:
        """Keep the original proposal in the absence of evidence for a change."""
        self.writer = writer
        self.extra = extra

    @classmethod
    def collect(cls, queries: Iterable[Words]) -> Nested:
        """Select the operations in training and count their uses."""
        moves, records = observe()
        rows = records["insert"]
        writer = Writer(moves["insert"].rule, rows)
        mark = Counter(x.pieces[-1] for x in rows).most_common(1)[0][0]
        extra = Evidence(records["extra"], mark)
        print(mark, extra.separator, len(extra.full), extra.full.total())
        extra.scan(queries)
        return cls(writer, extra)

    def options(self, source: Words, prefix: Words) -> Iterable[Possibility]:
        """Write on the shorter row, keeping the remainder after the change."""
        mark = self.extra.final
        for part in tails(source, mark):
            short = source[: -len(mark) - len(part)] + mark
            result = self.writer.write(short, prefix)
            if result and result.pieces[-1] == mark:
                text = result.rows()[1]
                complete = (*text[: -len(mark)], *part, *mark)
                if complete[: len(prefix)] == prefix:
                    yield Possibility(part, complete)

    def write(self, source: Words, prefix: Words) -> Predictions:
        """Apply the same choice of cuts across all comparisons."""
        results = list(self.writer.choices(source, prefix))
        base = max(results, key=lambda q: q.aligned, default=None)
        early = max(
            (q for q in results if q.choice.prefix() == prefix),
            key=lambda q: q.aligned,
            default=None,
        )
        old = base.text() if base else ()
        out: Predictions = {"base": old, "early": early.text() if early else ()}
        best: dict[str, Decision] = dict.fromkeys(RULES, ())
        out.update(dict.fromkeys(RULES, old))
        for alt in self.options(source, prefix):
            for name, rank in self.extra.scores(alt.tail).items():
                if any(rank) and rank > best[name]:
                    best[name] = rank
                    out[name] = alt.answer
        return out
