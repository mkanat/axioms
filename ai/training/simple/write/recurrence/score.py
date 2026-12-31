"""Check ordinary recurrence decisions against genuine author repetitions."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.write.decisions import PASS, Ledger
from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.recurrence.run import OUT
from ai.training.simple.write.run import path
from ai.training.simple.write.score import validate

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.write.decisions import Article, Row

type Pair = tuple[int, int]
type Distances = dict[Pair, set[int]]
type Totals = dict[tuple[str, str], Counter[str]]
POSITION_FIELDS = (
    "n",
    "hits",
    "other",
    "changes",
    "gain",
    "loss",
    "pass",
    "premature",
    "new",
    "outside",
)


def locations(words: Row) -> dict[Pair, list[int]]:
    """Map each adjacent pair to all ending positions on that single paragraph."""
    places: defaultdict[Pair, list[int]] = defaultdict(list)
    for j in range(1, len(words)):
        places[(words[j - 1], words[j])].append(j)
    return places


def seen(positions: list[int]) -> set[int]:
    """Return every positive within-paragraph displacement of a Collection."""
    return {j - i for j in positions for i in positions if i < j}


def matrix(training: Path, ids: dict[str, int]) -> Distances:
    """Reconstruct the self-displacement sets independently of the writer."""
    table: defaultdict[Pair, set[int]] = defaultdict(set)
    with training.open(encoding="utf-8") as f:
        for line in f:
            simple = line.split("\t")[1]
            for shape, indices in locations(
                tuple(map(ids.__getitem__, simple.split()))
            ).items():
                if len(indices) > 1:
                    table[shape].update(seen(indices))
    return table


@dataclass(slots=True)
class Recurrence:
    """Keep visible repetitions separate from the source and general evidence."""

    text: Row
    training: Distances
    source: dict[Pair, list[int]]
    latest: dict[Pair, int] = field(default_factory=dict)

    def query(self, cut: int, x: int) -> tuple[int, int]:
        """Use the nearest prior use, even if an earlier use also matches."""
        if cut == 0:
            return 0, 0
        pair = self.text[cut - 1], x
        if pair not in self.latest:
            return 0, 0
        d = cut - self.latest[pair]
        others = self.training.get(pair, set())
        sites = self.source.get(pair, [])
        exact = d in others or d in seen(sites)
        repeated = bool(others) or len(sites) > 1
        return d, int(exact) + 2 * int(repeated) + 8 * int(bool(sites))

    def advance(self, cut: int) -> None:
        """Admit the newly visible position after checking the current opening."""
        if 0 < cut < len(self.text):
            self.latest[(self.text[cut - 1], self.text[cut])] = cut


def tags(
    state: Recurrence, info: Row, proposed: int, actual: int, observed: set[int]
) -> Iterator[str]:
    """Partition genuine and proposed repetitions without changing decisions."""
    cut = info[1]
    if not cut:
        yield "start"
        return
    yield "all"
    if state.query(cut, proposed) != (info[2], info[3] & 11):
        raise ValueError("Different recorded self-displacement")
    if info[2]:
        yield "proposed"
        yield "proposed_seen" if info[3] & 1 else "proposed_unseen"
    if info[4]:
        yield "introduced"
        yield "supported" if info[5] >= 3 else "unsupported"
    if info[7]:
        yield "prior"
    if actual and actual not in observed:
        yield "author_new"
    d, flags = state.query(cut, actual)
    if d:
        yield "author"
        yield "author_seen" if flags & 1 else "author_unseen"
        if flags & 8:
            yield "author_source"
        else:
            yield "author_outside_source"
        if not flags & 1 and flags & 2:
            yield "author_other_distance"


def add(
    t: Counter[str], v: int, prior: int, answer: int, sets: tuple[set[int], set[int]]
) -> None:
    """Test one position, separately recording misses, intrusions and stops."""
    visible, whole = sets
    t["n"] += 1
    t["hits"] += v == answer
    t["other"] += prior == answer
    t["changes"] += v != prior
    t["gain"] += v == answer and prior != answer
    t["loss"] += v != answer and prior == answer
    t["pass"] += v == PASS
    t["premature"] += not v and bool(answer)
    if v not in {0, PASS}:
        t["new"] += v not in visible
        t["outside"] += v not in whole


def score_page(
    a: Article,
    training: Distances,
    names: list[str],
    records: list[Row],
    totals: Totals,
) -> None:
    """Verify the original writer at every position and isolate genuine repeats."""
    paired = a.answers("paired")
    copy = a.answers("copy")
    visible = set(a.source)
    support = visible, visible.union(a.text)
    state = Recurrence(a.text, training, locations(a.source))
    for cut, r in enumerate(records):
        answer = a.text[cut] if cut < len(a.text) else 0
        if r[:2] != (a.page, cut) or r[10:12] != (copy[cut], paired[cut]):
            raise ValueError("Changed base decision or article")
        if bool(r[4]) != (paired[cut] not in {0, PASS} and paired[cut] not in visible):
            raise ValueError("Incorrect introduction flag")
        for group in tags(state, r, paired[cut], answer, visible):
            for m, w in zip(names, r[10:], strict=True):
                add(totals[(group, m)], w, paired[cut], answer, support)
        state.advance(cut)
        visible.add(answer)


def save(output: Path, metrics: tuple[str, ...], totals: Totals) -> None:
    """Preserve explicit zeroes for the less frequent actions."""
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("group", "method", *metrics))
        for label, c in sorted(totals.items()):
            writer.writerow((*label, *(c[k] for k in metrics)))
    print(output)


def score(part: str) -> None:
    """Check the sealed set against the full set of previously supplied openings."""
    prefix = OUT / part
    validate(prefix)
    original = Ledger(WORK / part, WORK / f"{part}.questions")
    if (
        path(prefix, "words").read_bytes()
        != path(original.prefix, "words").read_bytes()
    ):
        raise ValueError("Different vocabulary")
    names = path(prefix, "labels").read_text(encoding="utf-8").split()
    shape = struct.Struct(f"<{10 + len(names)}I")
    training = matrix(WORK / "ordinary.pairs", original.ids)
    totals: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    with path(prefix, "answers").open("rb") as stream:
        for a in original:
            size = (len(a.text) + 1) * shape.size
            responses = list(shape.iter_unpack(stream.read(size)))
            if len(responses) != len(a.text) + 1:
                raise ValueError("Truncated answers")
            score_page(a, training, names, responses, totals)
        if stream.read(1):
            raise ValueError("Excess answers")
    save(path(prefix, "point.tsv"), POSITION_FIELDS, totals)


def main() -> None:
    """Report one or more separate cohorts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    for part in parser.parse_args().parts:
        score(part)


if __name__ == "__main__":
    main()
