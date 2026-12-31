"""Exchange endpoints and their interior in complete rows of a new corpus."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.participants.extract import ROOT, intervals
from ai.training.participants.positions import flanks, learn, unordered

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.extract import Interval
    from ai.training.participants.positions import Positions

CLOSERS = {b".", b"?", b"!"}
KINDS = ("both", "only_words", "only_swap")


def uid(display: str) -> str:
    """Return a stable identifier that depends on the displayed text."""
    return sha256(display.encode()).hexdigest()[:16]


def sentence(text: bytes, part: Interval) -> tuple[bytes, bytes] | None:
    """Keep visible material on both sides up to the nearest terminal marks."""
    before = text[: part.start].split()
    after = text[part.stop :].split()
    first = max((i + 1 for i, w in enumerate(before) if w in CLOSERS), default=0)
    last = next((j + 1 for j, w in enumerate(after) if w in CLOSERS), 0)
    if not last:
        return None
    left, right = b" ".join(before[first:]), b" ".join(after[:last])
    if len(before) - first + last + part.show().count(b" ") + 1 > 36:
        return None
    return left, right


class Example(NamedTuple):
    """One visible source and a choice of operations on its interval."""

    row: int
    part: Interval
    word: bytes
    wide: bool
    left: bytes
    right: bytes
    group: str
    role: bool
    edges: bool
    ending: bool

    def original(self) -> str:
        """Show the whole input phrase inside its original sentence."""
        return b" ".join((self.left, self.part.show(), self.right)).strip().decode()

    def display(self, positions: Positions, mode: str) -> str:
        """Vary moving the same endpoints and changing the same interior."""
        if mode not in KINDS:
            raise ValueError("Unknown edit")
        part = self.part
        a, b = (
            (part.left, part.right) if mode == "only_words" else (part.right, part.left)
        )
        words = part.inside
        if mode != "only_swap":
            words = self.word if self.wide else positions.order.long(self.word)
        return b" ".join((self.left, a, words, b, self.right)).strip().decode()

    def stratum(self) -> str:
        """Keep the several levels of support separate."""
        if self.group == "other":
            return "arbitrary"
        if not self.role:
            return "role"
        if not self.edges:
            return "edges"
        return self.group

    def key(self) -> str:
        """Select sources independently of any proposed continuation."""
        return uid(f"{self.row}/{self.part.start}/{self.original()}")


def example(
    p: Positions, n: int, text: bytes, part: Interval, *, require_new: bool = True
) -> Example | None:
    """Check positions and build an edit candidate before reading any judgments."""
    parsed = p.origin(part.inside)
    if not parsed:
        return None
    if require_new and unordered(part.left, part.right) in p.pairs:
        return None
    surrounding = sentence(text, part)
    if surrounding is None:
        return None
    wide, word = parsed
    left, right = surrounding
    x, y = flanks(text, part)
    return Example(
        n,
        part,
        word,
        wide,
        left,
        right,
        p.group(word),
        not p.blocked(part.left),
        p.before.both(x) and p.after.both(y),
        word.endswith(p.ending),
    )


def candidates(p: Positions, corpus: str, split: str) -> Iterator[Example]:
    """Retain every candidate with a complete right edge."""
    total: Counter[str] = Counter()
    with (ROOT / corpus / f"{split}.txt").open("rb") as stream:
        for n, text in enumerate(stream):
            total["rows"] += 1
            for part in intervals(text):
                total["intervals"] += 1
                if p.origin(part.inside):
                    total["order"] += 1
                item = example(p, n, text, part)
                if item:
                    total["new_pair_and_end"] += 1
                    yield item
    print(corpus, split, dict(total))


def overview(p: Positions, items: list[Example], *, samples: bool) -> None:
    """Show empirical sizes and common words of the contrast sets."""
    groups: dict[tuple[str, bool], list[Example]] = defaultdict(list)
    for item in items:
        groups[(item.stratum(), item.wide)].append(item)
    for key, g in sorted(groups.items()):
        counts = Counter(i.word.decode() for i in g)
        print(key, len(g), len(counts), sum(i.ending for i in g), counts.most_common(4))
        if samples:
            for s in sorted(g, key=Example.key)[:3]:
                print("  ", s.original(), ">>", s.display(p, "both"))


def ask(p: Positions, line: str) -> None:
    """Demonstrate the discovered operation including why an edit was declined."""
    text = line.encode()
    for part in intervals(text):
        parsed = p.origin(part.inside)
        if parsed is None or sentence(text, part) is None:
            continue
        wide, word = parsed
        pair = unordered(part.left, part.right)
        new = pair not in p.pairs
        item = example(p, 0, text, part, require_new=False)
        if item:
            print(
                "Interval",
                part.show().decode(),
                "origin",
                word.decode(),
                "long",
                wide,
                "known pair",
                not new,
                "support",
                item.group,
                "role",
                item.role,
                "edges",
                item.edges,
            )
            for mode in KINDS:
                print(mode, item.display(p, mode))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--corpus",
        nargs="+",
        choices=["structured", "tatoeba", "wiki"],
        default=["structured", "tatoeba"],
    )
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--ask", nargs="+")
    args = parser.parse_args()
    positions = learn()
    if args.ask:
        for prompt in args.ask:
            ask(positions, prompt)
    else:
        for source in args.corpus:
            overview(
                positions,
                list(candidates(positions, source, args.split)),
                samples=args.split == "dev",
            )
