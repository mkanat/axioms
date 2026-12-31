"""Extract paired placements from the two sets of training introductions."""

from __future__ import annotations

import json
from collections import Counter
from itertools import pairwise, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import Alignment, Observation, align_page
from ai.training.simple.shapes.rows import (
    SIMPLE,
    WORK,
    bodies,
    boundaries,
    double,
    pairs,
    singleton,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.shapes.rows import Rows, Words


def as_line(obs: Observation) -> str:
    """Record each alignment and its exact witness at the time of observation."""
    return "\t".join(
        [
            str(obs.page),
            str(int(obs.simple)),
            str(obs.a),
            str(obs.b),
            str(obs.ties),
            *map(str, obs.alignment),
            " ".join(obs.one),
            " ".join(obs.two),
        ]
    )


def read(path: Path) -> Iterator[Observation]:
    """Reopen the training observations."""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            values = line.split("\t")
            if len(values) != 13:
                raise ValueError("Incomplete witness")
            page, simple, a, b, ties, *align = map(int, values[:11])
            yield Observation(
                page,
                bool(simple),
                a,
                b,
                tuple(values[-2].split()),
                tuple(values[-1].split()),
                Alignment(*align),
                ties,
            )


def nonambiguous(rows: Iterable[Observation]) -> Iterator[Observation]:
    """Keep only a unique placement per compared pair of passages."""
    for obs in rows:
        if obs.ties == 1:
            yield obs


def characterize(units: Rows) -> Counter[str]:
    """Count opportunities separately on the two sides."""
    return Counter(
        complete=len(units),
        single=sum(map(singleton, units)),
        double=sum(starmap(double, pairwise(units))),
    )


def record(count: Counter[str], obs: Observation) -> None:
    """Count each occurrence, including ambiguous cases and recurrent pages."""
    count["aligned"] += 1
    count["ambiguous"] += obs.ties > 1
    if obs.ties > 1:
        return
    a = obs.alignment
    count["unique"] += 1
    count["initial"] += obs.a == obs.b == 0
    count["complete_match"] += a.complete(obs.one, obs.two)
    count["insert_only"] += a.i == a.j
    count["mark_only"] += a.u + 1 == a.v


def scan(folder: Path, work: Path) -> None:
    """Write reusable observations from training only."""
    endings = boundaries(folder)
    end = endings.most_common(1)[0][0]
    counts: Counter[str] = Counter()
    tokens: Counter[str] = Counter()
    by_side = {label: Counter[str]() for label in ("en", "simple")}
    seen: set[int] = set()
    work.mkdir(parents=True, exist_ok=True)
    with (work / "observed.tsv").open("w", encoding="utf-8") as f:
        for page, left, right in pairs(folder, "train"):
            en, simple = bodies(left, end), bodies(right, end)
            counts["pages"] += 1
            counts["paired"] += bool(en and simple)
            counts["english"] += len(left)
            counts["simplified"] += len(right)
            tokens.update(left)
            tokens.update(right)
            for side, a, b in (("en", en, simple), ("simple", simple, en)):
                stats = by_side[side]
                stats.update(characterize(a))
                for obs in align_page(page, a, b, end, simple=side == "simple"):
                    record(stats, obs)
                    if obs.ties == 1:
                        seen.add(page)
                    print(as_line(obs), file=f)
    counts["pages_with_exchange"] = len(seen)
    counts["vocab"] = len(tokens)
    summary = {
        "counts": dict(counts),
        "single_side": by_side,
        "last": endings.most_common(12),
    }
    with (work / "train.json").open("w", encoding="utf-8") as report:
        print(json.dumps(summary, indent=2, ensure_ascii=False), file=report)
    with (work / "counts.tsv").open("w", encoding="utf-8") as out:
        for text, n in tokens.items():
            print(text, n, sep="\t", file=out)


class Material(NamedTuple):
    """Only the observations used for an application."""

    end: str
    rows: tuple[Observation, ...]
    frequent: frozenset[str]

    def distinctive(self, text: Words) -> bool:
        """Require a contrasting word in a possible source of a repeated phrase."""
        return any(z.isalpha() and z not in self.frequent for z in text)


def load(folder: Path = WORK) -> Material:
    """Use only non-ambiguous observations and the original distribution."""
    train = json.loads((folder / "train.json").read_text(encoding="utf-8"))
    n = train["counts"]["english"] + train["counts"]["simplified"]
    with (folder / "counts.tsv").open(encoding="utf-8") as f:
        frequent = frozenset(
            w for w, k in (line.split("\t") for line in f) if int(k) * 1000 >= n
        )
    return Material(
        train["last"][0][0],
        tuple(nonambiguous(read(folder / "observed.tsv"))),
        frequent,
    )


if __name__ == "__main__":
    scan(SIMPLE, WORK)
