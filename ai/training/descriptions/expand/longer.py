"""Check the source of each written extension and compare stopping and reuse."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.descriptions.expand import cards, draft, inputs, judge, ledger
from ai.training.descriptions.expand.effects import contains

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Ids, Words


def words(path: Path) -> memoryview[int]:
    """Read numeric training observations in place."""
    return memoryview(mapped(path)).cast("I")


class Rebuild:
    """Reconstruct each reply using only the visible description and a donor row."""

    def __init__(self, index: Path) -> None:
        """Open training only, without the authored answers."""
        self.short = words(index / "short" / "text")
        self.s_starts = words(index / "short" / "starts")
        self.long = words(index / "source" / "text")
        self.l_starts = words(index / "source" / "starts")

    def material(self, d: Ids, step: draft.Trace) -> Ids:
        """Read every training interval and apply non-overlapping changes in order."""
        row = step.donor
        text = tuple(self.long[self.l_starts[row] : self.l_starts[row + 1] - 1])
        if not step.mode or not step.inserted:
            return text
        a, b = step.left, step.inserted
        x = d[a : a + b]
        begin = self.s_starts[row] + a
        y = tuple(self.short[begin : begin + step.removed])
        if x == y or not x or not y or 0 in y:
            raise ValueError("Missing changed interval")
        i = 0 if step.mode == 2 else step.cut
        new = list(text[:i])
        while i < len(text):
            if text[i : i + len(y)] == y:
                new.extend(x)
                i += len(y)
            else:
                new.append(text[i])
                i += 1
        return tuple(new)

    def check(
        self, item: draft.Draft, q: cards.Prompt, prior: ledger.Decisions
    ) -> None:
        """Check the first decision against the original six, then all later sources."""
        first = prior.proposals[item.method]
        if (
            prior.n != item.number
            or q.number != item.number
            or len(q.prefix) != prior.k
        ):
            raise ValueError("Missing opening")
        if item.steps[0] != first[:13]:
            raise ValueError(
                (item.number, "Different first donor", item.steps[0], first)
            )
        written: list[int] = []
        halt = 0
        width = 6 if item.reopen else draft.LONG
        for j, step in enumerate(item.steps):
            if halt or len(written) >= draft.LONG:
                raise ValueError("Extra decision after stopping")
            if step.donor == ledger.MISSING:
                if not j and first.response != (ledger.MISSING,) * 6:
                    raise ValueError("Abstention")
                halt = 2
            else:
                material = self.material(q.description, step)
                if step.cut > len(material):
                    raise ValueError("Outside donor")
                rest = material[step.cut : step.cut + width]
                if not j and (rest + (0,) * 6)[:6] != first.response:
                    raise ValueError("Different first words")
                written.extend(rest)
                halt = int(len(rest) < width)
        if (
            tuple(written) != item.words
            or halt != item.halt
            or (not halt and len(written) != draft.LONG)
        ):
            raise ValueError((item.number, item.method, "Different material"))


def repeats(tokens: Words) -> bool:
    """Ask if two six-position windows inside the generated text are identical."""
    if len(tokens) < 7:
        return False
    return len({tokens[i : i + 6] for i in range(len(tokens) - 5)}) < len(tokens) - 5


@dataclass(slots=True)
class Summary:
    """Raw paired outcomes for one writer at one opening length."""

    n: int = 0
    n6: int = 0
    n12: int = 0
    n24: int = 0
    n36: int = 0
    up12: int = 0
    down12: int = 0
    exact6: int = 0
    exact12: int = 0
    exact24: int = 0
    exact36: int = 0
    through36: int = 0
    up36: int = 0
    down36: int = 0
    ended: int = 0
    abstain: int = 0
    complete: int = 0
    at_length: int = 0
    too_soon: int = 0
    too_late: int = 0
    different: int = 0
    multiple: int = 0
    repeat: int = 0
    novel_number: int = 0
    absent_number: int = 0
    restored: int = 0

    def add(
        self,
        article: judge.Article,
        cut: int,
        current: cards.Answer,
        prior: cards.Answer,
        *,
        several: bool,
    ) -> None:
        """Measure prefix agreement independently of the number of positions supplied."""
        x = current.tokens
        target = article.body[cut:]
        self.n += 1
        self.n6 += len(target) >= 6
        self.n12 += len(target) >= 12
        self.n24 += len(target) >= 24
        self.n36 += len(target) >= 36
        self.exact6 += len(target) >= 6 and x[:6] == target[:6]
        self.exact12 += len(target) >= 12 and x[:12] == target[:12]
        self.exact24 += len(target) >= 24 and x[:24] == target[:24]
        self.exact36 += len(target) >= 36 and x == target[:36]
        early = len(target) >= 12 and x[:12] == target[:12]
        previous = len(target) >= 12 and prior.tokens[:12] == target[:12]
        self.up12 += early and not previous
        self.down12 += previous and not early
        hit = through(current, target)
        before = through(prior, target)
        self.through36 += hit
        self.up36 += hit and not before
        self.down36 += before and not hit
        self.ended += current.status == "end"
        self.abstain += current.status == "pass"
        self.complete += current.status == "end" and x == target
        self.at_length += current.status == "end" and len(x) == len(target)
        self.too_soon += current.status == "end" and len(x) < len(target)
        self.too_late += len(x) > len(target)
        self.different += current != prior
        self.multiple += several
        self.repeat += repeats(x)
        opening = article.body[:cut]
        fresh = {
            w for w in x if w.isdigit() and w not in opening and w not in article.d
        }
        self.novel_number += bool(fresh)
        self.absent_number += any(w not in target for w in fresh)
        self.restored += not contains(opening, article.d) and contains(
            opening + x, article.d
        )


def through(a: cards.Answer, target: Words) -> bool:
    """Check the author's words through 36 real tokens or an earlier End."""
    return a.tokens == target[:36] and (len(target) >= 36 or a.status == "end")


type Scores = dict[tuple[str, str, str], Summary]


def assess(
    counts: Scores,
    article: judge.Article,
    slate: dict[str, cards.Answer],
    multiple: set[str],
    groups: list[str],
) -> None:
    """Compare changing the source, changing decision length, and doing both."""
    for name, a in slate.items():
        base = (
            name.removesuffix("_again") + "_once"
            if name.endswith("_again")
            else "plain_once"
        )
        other = "plain_again" if name.endswith("_again") else "aligned_once"
        for group in groups:
            for b in dict.fromkeys((base, other)):
                counts[(group, name, b)].add(
                    article, a.cut, a, slate[b], several=name in multiple
                )


def origins(folder: Path) -> Iterator[tuple[int, list[str]]]:
    """Identify overlapping panels without using answers."""
    with (folder / "groups").open(encoding="ascii") as f:
        for line in f:
            n, broad, moved = map(int, line.split())
            keys = []
            if broad:
                keys.append("broad")
            if moved:
                keys.append("moved")
            yield n, keys


def compare(part: str, cut: int, folder: Path, *, pilot: bool = False) -> None:
    """Match each selected introduction to the author only after writing."""
    reader = Rebuild(inputs.index(pilot=pilot))
    vocab = cards.vocabulary(inputs.index(pilot=pilot), folder)
    counts: Scores = defaultdict(Summary)
    records = draft.read(folder / "drafts")
    wanted = iter(
        zip(origins(folder), cards.requests(folder / "selected"), strict=True)
    )
    ask = next(wanted, None)
    for art, earlier in zip(
        judge.articles(part, cut, pilot=pilot),
        ledger.read(folder / "primary.ledger"),
        strict=True,
    ):
        if not ask or earlier.n != ask[0][0]:
            continue
        (_, groups), q = ask
        slate = {}
        multiple = set()
        for name in draft.METHODS:
            for feedback in (False, True):
                answer = next(records)
                if answer.method != name or feedback != answer.reopen:
                    raise ValueError("Unexpected order")
                reader.check(answer, q, earlier)
                how = ("limit", "end", "pass")[answer.halt]
                slate[answer.name] = cards.Answer(
                    str(art.number), cut, how, tuple(vocab[i] for i in answer.words)
                )
                if (
                    len({x.donor for x in answer.steps if x.donor != ledger.MISSING})
                    > 1
                ):
                    multiple.add(answer.name)
        assess(counts, art, slate, multiple, groups)
        ask = next(wanted, None)
    if ask or next(records, None):
        raise ValueError("Unused decisions")
    with (folder / "long.tsv").open("w", encoding="ascii", newline="") as out:
        result = csv.writer(out, delimiter="\t", lineterminator="\n")
        titles = [f.name for f in fields(Summary)]
        result.writerow(("group", "method", "versus", *titles))
        for key, value in sorted(counts.items()):
            result.writerow((*key, *(getattr(value, x) for x in titles)))


def main() -> None:
    """Check each method under the paragraph and fixed-cut conditions."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("dev", "test"))
    p.add_argument("--cut", type=int, choices=(2, 8), default=8)
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.pilot and a.part != "dev":
        p.error("The small corpus has development only")
    compare(
        a.part, a.cut, inputs.work(pilot=a.pilot) / a.part / str(a.cut), pilot=a.pilot
    )


if __name__ == "__main__":
    main()
