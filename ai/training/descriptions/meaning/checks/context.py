"""Sample a new article for each marked span without consulting its description."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks import sample, variants
from ai.training.descriptions.meaning.checks.comparisons import (
    ROOT,
    draw,
    edges,
    order,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.descriptions.meaning.checks.comparisons import (
        Pair,
        Test,
    )

PARAGRAPHS = ROOT.parents[1] / "train.first.txt"


class Question(NamedTuple):
    """Disputed election, original rival question, or both."""

    test: Test
    disputed: bool
    isolated: bool


class Passage(NamedTuple):
    """A reserved article and the offset of the sole occurrence of X."""

    row: int
    at: int
    words: tuple[str, ...]

    def mark(self, x: str) -> str:
        """Mark only the observed source span, leaving the candidate separate."""
        i = self.at
        j = i + x.count(" ") + 1
        if " ".join(self.words[i:j]).casefold() != x:
            raise ValueError(f"Incorrect span for {x}")
        return " ".join((*self.words[:i], "⟦", *self.words[i:j], "⟧", *self.words[j:]))

    def contains(self, y: str) -> bool:
        """Measure direct exposure of a complete candidate in the paragraph."""
        return (" " + y + " ") in (" " + " ".join(self.words).casefold() + " ")


class Request(NamedTuple):
    """Bookkeeping for one application of the reading rubric."""

    code: str
    disputed: bool
    isolated: bool
    eligible: bool
    reciprocal: bool
    row: int
    position: int
    shown: int

    def fields(self) -> tuple[str, ...]:
        """Preserve unavailable cases with negative article ordinals."""
        return (self.code, *(str(int(z)) for z in self[1:]))


def panel(root: Path) -> list[Question]:
    """Reuse an identical question once. Hold every Mass out of other cases."""
    proposals = {e.key: e for e in edges(root / "proposals.tsv")}
    matches = list(sample.rows(root, proposals))
    selected = draw(
        [m.test for m in matches if m.separate and m.test.role == "disputed"], 96
    )
    replay = [m.test for m in matches if m.read and m.test.role == "rival"]
    earlier = {t[1:] for t in replay}
    reserved = {w for t in selected for w in t.tokens}
    first = [Question(t, disputed=True, isolated=t[1:] in earlier) for t in selected]
    second = [
        Question(t, disputed=False, isolated=True)
        for t in replay
        if reserved.isdisjoint(t.tokens)
    ]
    return first + second


def occurrences(
    entries: dict[str, set[int]], text: tuple[str, ...]
) -> Iterator[tuple[str, int]]:
    """Return a location only for a unique contiguous span, allowing overlap."""
    seen: dict[str, int] = {}
    for i, word in enumerate(text):
        if word not in entries:
            continue
        for n in entries[word]:
            if i + n <= len(text):
                match = " ".join(text[i : i + n])
                seen[match] = i if match not in seen else -1
    yield from ((x, i) for x, i in seen.items() if i >= 0)


def select(lines: Iterable[bytes], sources: set[str]) -> tuple[str, dict[str, Passage]]:
    """Take the least hash per source, resolving duplicate articles afterward."""
    latest: dict[str, tuple[bytes, Passage]] = {}
    widths: dict[str, set[int]] = defaultdict(set)
    for x in sources:
        widths[x.partition(" ")[0]].add(1 + x.count(" "))
    digest = sha256()
    for r, line in enumerate(lines):
        digest.update(line)
        if r % 5 != 4:
            continue
        raw = tuple(line.decode().split())
        if not 8 <= len(raw) <= 80:
            continue
        for x, at in occurrences(widths, tuple(w.casefold() for w in raw)):
            if x in sources:
                rank = order("row", x, str(r))
                if x not in latest or rank < latest[x][0]:
                    latest[x] = rank, Passage(r, at, raw)
    used = set()
    chosen = {}
    for x in sorted(latest, key=lambda term: order("same article", term)):
        _, p = latest[x]
        if p.row not in used:
            chosen[x] = p
            used.add(p.row)
    return digest.hexdigest(), chosen


def conditions(q: Question, p: Passage | None, reciprocal: set[Pair]) -> Request:
    """Check candidate exposure only after the complete article draw."""
    t = q.test
    c = t.second
    row = at = -1
    shown = 0
    if p is not None:
        row, at = p.row, p.at
        shown = int(p.contains(t.first.y)) + 2 * int(p.contains(t.second.y))
    return Request(
        t.code,
        q.disputed,
        q.isolated,
        c.pages >= 3 and min(c.same_pages, c.same_origins) >= 2,
        c.key in reciprocal,
        row,
        at,
        shown,
    )


def items(tests: Iterable[Test]) -> Iterator[sample.Item]:
    """Assign new IDs and repartition cases for the contextual readers."""
    for q in sample.items(tests):
        lottery = order("application", q.test)[0] % 2
        yield q._replace(
            tag=order("context", q.tag).hex()[:12], pile=lottery ^ int(q.side == "P")
        )


def generate(root: Path, source: Path = PARAGRAPHS) -> None:
    """Read first paragraphs once, retaining sample evidence only under the work path."""
    sample.verify(root)
    questions = panel(root)
    folder = root / "context"
    folder.mkdir(parents=True, exist_ok=True)
    reciprocal = set(variants.load(root / "variants.tsv")["p3.anywhere"])
    with source.open("rb") as f:
        stamp, selected = select(f, {q.test.first.x for q in questions})
    (folder / "paragraphs.sha256").write_text(f"{stamp}  {source}\n", encoding="utf-8")
    conditions_for = [
        conditions(q, selected.get(q.test.first.x), reciprocal) for q in questions
    ]
    sample.table(
        folder / "requests.tsv",
        " ".join(Request._fields),
        (c.fields() for c in conditions_for),
    )
    accepted = [q.test for q in questions if q.test.first.x in selected]
    cards = list(items(accepted))
    sample.table(
        folder / "key.tsv", "tag test arm slot x y pile", (q.fields() for q in cards)
    )
    dest = folder / "packets"
    dest.mkdir(exist_ok=True)
    files = [
        root / "sample.sha256",
        folder / "key.tsv",
        folder / "requests.tsv",
        folder / "paragraphs.sha256",
    ]
    for name, packet in sample.packets(cards):
        path = dest / f"{name}.txt"
        lines = (f"{q.tag}\t{selected[q.x].mark(q.x)}\t{q.y}\n" for q in packet)
        path.write_text("".join(lines), encoding="utf-8")
        files.append(path)
    with (folder / "sample.sha256").open("w", encoding="utf-8") as f:
        for path in files:
            print(sample.digest(path), path, sep="  ", file=f)
    print(len(questions), "requested,", len(accepted), "with distinct new articles")
    print(Counter((q.disputed, q.isolated, q.row >= 0) for q in conditions_for))


def available(root: Path) -> dict[str, Request]:
    """Keep nominated questions in the report even when they lack a passage."""
    sample.verify(root)
    sample.verify(root / "context")
    records = {}
    with (root / "context" / "requests.tsv").open(encoding="utf-8") as f:
        if tuple(next(f).split()) != Request._fields:
            raise ValueError("Wrong request header")
        for line in f:
            code, *fields = line.split()
            a, b, c, d, r, p, m = map(int, fields)
            if code in records or (r >= 0 and r % 5 != 4):
                raise ValueError("Duplicate item or wrong source fold")
            records[code] = Request(code, bool(a), bool(b), bool(c), bool(d), r, p, m)
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    generate(parser.parse_args().root)
