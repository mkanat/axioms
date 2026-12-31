"""Verify signed completions against the independently saved writer and score them."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.decisions import PASS, ROLE, articles
from ai.training.simple.write.direction.run import OUT
from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.run import path
from ai.training.simple.write.score import validate
from ai.training.simple.write.turns import blocks, repeated

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.write.decisions import Row

ZERO = ROLE + 64
CHECK = struct.Struct("<6I")
CONTROLS = ("reflect", "stay", "raw")
COLUMNS = ("n", "base", "hits", "change", "gain", "loss")


class Case(NamedTuple):
    """Questions and answers refer to the same Mass inventory."""

    page: int
    cut: int
    anchor: int
    left: int
    right: int
    mirror: int
    replies: dict[str, Row]
    source: Row
    target: Row

    def tags(self, words: list[str]) -> Iterator[str]:
        """Distinguish movements and opportunities to change direction."""
        if not self.cut:
            yield "start"
            return
        yield "all"
        if self.cut < len(self.target):
            x = self.target[self.cut]
            if words[x].isdecimal():
                yield "digits"
            if x in self.source[: self.anchor] and x not in self.source[self.anchor :]:
                yield "earlier_only"
        if self.left == PASS:
            return
        if self.left < ROLE:
            yield "literal"
        elif self.left == ZERO:
            yield "zero"
        else:
            prefix = "negative" if self.left < ZERO else "positive"
            yield prefix
            if self.right == self.left:
                yield prefix + "_both"
            if self.mirror != PASS and self.mirror != self.replies["expand"][0]:
                yield prefix + "_flippable"
        if self.left != self.right:
            yield "mixed"


def records(prefix: Path, control: Path, ids: dict[str, int]) -> Iterator[Case]:
    """Check every original fallback and original joint reply, including padding."""
    methods = path(prefix, "labels").read_text(encoding="utf-8").split()
    prior = path(control, "labels").read_text(encoding="utf-8").splitlines()[1].split()
    offsets = [
        (m, 24 * prior.index(k)) for m, k in (("base", "base"), ("ordinary", "paired"))
    ]
    shape = struct.Struct(f"<{6 + len(methods) * 6}I")
    with (
        path(prefix, "directions").open("rb") as claims,
        path(control, "six").open("rb") as check,
    ):
        for page, a, b in articles(path(control, "questions")):
            source = tuple(map(ids.__getitem__, a.split()))
            text = tuple(map(ids.__getitem__, b))
            for cut in range(len(text) + 1):
                row = shape.unpack(claims.read(shape.size))
                if row[:2] != (page, cut):
                    raise ValueError("Question order changed")
                replies = {
                    m: row[6 + i * 6 : 12 + i * 6] for i, m in enumerate(methods)
                }
                old = check.read(24 * len(prior))
                for m, i in offsets:
                    if replies[m] != CHECK.unpack_from(old, i):
                        raise ValueError(f"Reply mismatch on {page}/{cut}/{m}")
                yield Case(
                    page, cut, row[2], row[3], row[4], row[5], replies, source, text
                )
        if claims.read(1) or check.read(1):
            raise ValueError("Unexpected extra replies")


@dataclass(slots=True)
class Results:
    """Count paired differences while keeping all decisions of an article together."""

    n: int = 0
    old: int = 0
    hits: int = 0
    changes: int = 0
    gain: int = 0
    loss: int = 0
    per_page: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, x: Row, y: Row, answer: Row) -> None:
        """Allow End as a correct first position."""
        success = x == answer
        prior = y == answer
        self.n += 1
        self.old += prior
        self.hits += success
        self.changes += x != y
        self.gain += success and not prior
        self.loss += prior and not success
        self.per_page[page] += int(success) - int(prior)

    def fields(self) -> Row:
        """Retain every page including those where the comparison tied."""
        return (
            self.n,
            self.old,
            self.hits,
            self.changes,
            self.gain,
            self.loss,
            len(self.per_page),
            sum(t > 0 for t in self.per_page.values()),
            sum(t < 0 for t in self.per_page.values()),
        )


def comparisons(tag: str, methods: dict[str, Row]) -> Iterator[tuple[str, str]]:
    """Keep loose controls globally and matched interventions on the signed cases."""
    if tag in {"all", "start", "earlier_only", "digits"}:
        for m in methods:
            if m != "ordinary":
                yield m, "ordinary"
    else:
        yield "expand", "ordinary"
    yield "diffuse", "transfer"
    for m in CONTROLS:
        yield "expand", m


def collect(
    data: Case, words: list[str], totals: dict[tuple[str, str, str, str], Results]
) -> None:
    """Use fixed sixes even when a different stop would seem more natural."""
    later = data.target[data.cut : data.cut + 6]
    truth = later if len(later) == 6 else (*later, 0, *([PASS] * (5 - len(later))))
    for tag in data.tags(words):
        for m, b in comparisons(tag, data.replies):
            x = data.replies[m]
            y = data.replies[b]
            totals[(tag, m, b, "next")].add(data.page, x[:1], y[:1], truth[:1])
            totals[(tag, m, b, "through")].add(data.page, x, y, truth)
            if len(later) == 6:
                totals[(tag, m, b, "six")].add(data.page, x, y, truth)


def score(part: str) -> None:
    """Inspect the sealed generation with an independent check of novel exact recoveries."""
    prefix = OUT / part
    prior = WORK / part
    validate(prefix)
    validate(prior)
    inventory = path(prefix, "words").read_bytes()
    if inventory != path(prior, "words").read_bytes():
        raise ValueError("Different word inventory")
    words = inventory.decode().split("\n")
    ids = {w: i for i, w in enumerate(words)}
    totals: defaultdict[tuple[str, str, str, str], Results] = defaultdict(Results)
    missing: defaultdict[Row, Counter[str]] = defaultdict(Counter)
    page = -1
    source: set[Row] = set()
    prompt: set[Row] = set()
    for data in records(prefix, prior, ids):
        collect(data, words, totals)
        if page != data.page:
            page = data.page
            source = set(blocks(data.source))
            prompt.clear()
        if data.cut >= 6:
            prompt.add(data.target[data.cut - 6 : data.cut])
        answer = data.target[data.cut : data.cut + 6]
        if not data.cut or len(answer) < 6 or answer in source or answer in prompt:
            continue
        for m, x in data.replies.items():
            if x == answer:
                missing[answer][m] += 1
    write_results(prefix, totals, missing, ids)


def write_results(
    prefix: Path,
    totals: dict[tuple[str, str, str, str], Results],
    missing: dict[Row, Counter[str]],
    ids: dict[str, int],
) -> None:
    """Check recovered sixes against all training positions."""
    seen = repeated(WORK / "ordinary.pairs", ids, set(missing))
    new: Counter[str] = Counter()
    for phrase, v in missing.items():
        if phrase not in seen:
            new.update(v)
    with path(prefix, "results.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "group",
                "method",
                "comparison",
                "question",
                *COLUMNS,
                "pages",
                "up",
                "down",
                "new",
                "old_new",
            )
        )
        for label, counts in sorted(totals.items()):
            tag, m, b, q = label
            novel = (new[m], new[b]) if tag == "all" and q == "six" else ("", "")
            writer.writerow((*label, *counts.fields(), *novel))
    print(path(prefix, "results.tsv"))


def main() -> None:
    """Evaluate the supplied partitions without pooling them."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    for part in parser.parse_args().parts:
        score(part)


if __name__ == "__main__":
    main()
