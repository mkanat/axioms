"""Let every discovered movement propose a change to an utterance."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import words
from ai.training.discover_movements.mine import (
    DATA,
    LEAST,
    MOST,
    OUT,
    ROOT,
    Aligned,
    read,
    retained,
)
from ai.training.discover_movements.write import split

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.discover_movements.mine import Words

type Frame = tuple[Words, Words]


def lexical(m: Aligned) -> bool:
    """Require a change of relative order among retained words, ignoring punctuation."""
    rule = m.order
    a, b = m.rows()
    x = {words(" ".join(row)) for row in retained(a, rule.remove)}
    y = {words(" ".join(row)) for row in retained(b, rule.add)}
    return x.isdisjoint(y)


class Template(NamedTuple):
    """The same order and all the same fixed Collections, in either direction."""

    blank: int
    fixed: Aligned

    def fill(self, w: Words) -> Aligned:
        """Use this entire interval wherever the blank occurred."""
        parts = self.fixed.pieces
        i = self.blank
        return Aligned(self.fixed.order, (*parts[:i], w, *parts[i + 1 :]))

    def frame(self) -> Frame:
        """Find this hole on the source side, preserving the removed Mass."""
        w = self.fill(("",)).rows()[0]
        i = w.index("")
        return w[:i], w[i + 1 :]


def substitutions(entry: Aligned) -> Iterator[tuple[Template, Words]]:
    """In turn let each shared Collection vary, wherever it is in the output."""
    for m in (entry, entry.inverse()):
        parts = m.pieces
        for i, p in enumerate(parts):
            yield Template(i, Aligned(m.order, (*parts[:i], (), *parts[i + 1 :]))), p


class Pattern(NamedTuple):
    """A movement witnessed with more than one intervening Collection."""

    template: Template
    supplied: list[Words]

    def proposal(self, fill: Words) -> Proposal | None:
        """Check the same displacement and width restrictions as for training."""
        m = self.template.fill(fill)
        a, b = m.rows()
        r = m.order
        if not LEAST <= len(b) <= MOST or not retained(a, r.remove).isdisjoint(
            retained(b, r.add)
        ):
            return None
        support = len(self.supplied)
        exact = sum(len(q) == len(fill) for q in self.supplied)
        return Proposal(m, self.template.blank, support, exact)


class Proposal(NamedTuple):
    """One observation supporting a particular output and division of the row."""

    move: Aligned
    blank: int
    total: int
    same_width: int

    def text(self) -> str:
        """Render the source and the new utterance together."""
        return "\t".join(" ".join(s) for s in self.move.rows())

    def uid(self) -> str:
        """Hide all information about the choice of movement from readers."""
        return sha256(self.text().encode()).hexdigest()[:16]

    def other_cuts(self) -> Iterator[Aligned]:
        """Range over all divisions knowing both the movement and all edits."""
        x, y = self.move.rows()
        order = self.move.order
        before = retained(x, order.remove)
        for chunks, z in split(x, order.before):
            if z != order.remove:
                continue
            m = Aligned(order, chunks)
            b = m.rows()[1]
            if b != y and before.isdisjoint(retained(b, order.add)):
                yield m


class Tables:
    """Index only movements supported by distinct observations of the blank."""

    def __init__(self, training: Iterable[Aligned]) -> None:
        """Do not consult any target row, language, or selection of movements."""
        counts: dict[Template, list[Words]] = defaultdict(list)
        for m in training:
            for t, x in substitutions(m):
                counts[t].append(x)
        forms: dict[Frame, list[Pattern]] = defaultdict(list)
        for t, examples in counts.items():
            if len(examples) >= 2:
                if len(examples) != len(set(examples)):
                    raise ValueError("Duplicate movement with the same filler")
                forms[t.frame()].append(Pattern(t, examples))
        self.frames = dict(forms)

    @classmethod
    def prepare(cls) -> Tables:
        """Read English alignments only."""
        return cls(x for _, _, x in read(DATA / "train.txt", OUT / "train.tsv"))

    def alternatives(self, source: Words) -> Iterator[Proposal]:
        """Give each nonempty interval the chance to be the variable piece."""
        for i in range(len(source)):
            for j in range(i + 1, len(source) + 1):
                key = (source[:i], source[j:])
                if key in self.frames:
                    for pattern in self.frames[key]:
                        p = pattern.proposal(source[i:j])
                        if p:
                            yield p

    @staticmethod
    def best(items: Iterable[Proposal]) -> Proposal | None:
        """Choose a movement with the most distinct former occupants."""
        return min(
            items,
            key=lambda p: (-p.total, -p.same_width, p.uid(), p),
            default=None,
        )


class Request(NamedTuple):
    """A particular proposed revision and the source document."""

    origin: str
    doc: str
    row: int
    proposal: Proposal

    def key(self) -> bytes:
        """Sample by document source and line number, independent of the result."""
        return sha256(f"discover/{self.origin}/{self.row}".encode()).digest()


def proposals(
    table: Tables, name: str, part: str, known: set[str], *, include_marks: bool = False
) -> list[Request]:
    """Count coverage after case and punctuation normalization."""
    origin = ROOT / name
    items = []
    seen: set[str] = set()
    stats: Counter[str] = Counter()
    with (
        (origin / f"{part}.txt").open(encoding="utf-8") as rows,
        (origin / f"{part}.ids").open(encoding="utf-8") as ids,
    ):
        for line, (s, identifier) in enumerate(zip(rows, ids, strict=True), 1):
            stats["rows"] += 1
            text = tokenize(s).casefold()
            q = tuple(text.split())
            if not LEAST <= len(q) <= MOST:
                continue
            stats["length"] += 1
            key = words(text)
            if not key or key in seen or key in known:
                continue
            seen.add(key)
            stats["unique"] += 1
            choices = list(table.alternatives(q))
            stats["unrestricted"] += bool(choices)
            if not include_marks:
                choices = [p for p in choices if lexical(p.move)]
            v = table.best(choices)
            if v:
                stats["offered"] += 1
                stats["multiple"] += len({p.uid() for p in choices}) > 1
                stats["width"] += bool(v.same_width)
                stats["five"] += v.total >= 5
                stats["ten"] += v.total >= 10
                stats["twenty"] += v.total >= 20
                stats["other_cuts"] += bool(next(v.other_cuts(), None))
                items.append(Request(name, identifier.strip(), line, v))
    print(name, part, dict(stats), flush=True)
    return sorted(items, key=Request.key)


def known_rows() -> set[str]:
    """Remember normalized word sequences from every Tatoeba training row."""
    with (DATA / "train.txt").open(encoding="utf-8") as rows:
        return {words(row) for row in rows}


def summary(items: Sequence[Request]) -> None:
    """Show the leading movements and an unbiased view of the first proposals."""
    labels = Counter(q.proposal.move.order for q in items)
    print("orders", len(labels))
    for order, n in labels.most_common(16):
        spec = [p.proposal for p in items if p.proposal.move.order == order]
        print(
            n,
            order.show(),
            sum(v.total >= 10 for v in spec),
            sum(bool(v.same_width) for v in spec),
        )
    for q in items[:28]:
        p = q.proposal
        print(
            q.row,
            p.total,
            p.same_width,
            p.blank,
            p.move.order.show(),
            p.text(),
            sep="\t",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--all-marks", action="store_true")
    parser.add_argument("--utterances", action="store_true")
    arguments = parser.parse_args()
    table = Tables.prepare()
    print(
        "frames",
        len(table.frames),
        "patterns",
        sum(map(len, table.frames.values())),
        flush=True,
    )
    known = known_rows()
    for name in (
        ("brown", "books", "tatoeba") if arguments.utterances else ("brown", "books")
    ):
        items = proposals(table, name, "dev", known, include_marks=arguments.all_marks)
        if arguments.sample:
            summary(items)
