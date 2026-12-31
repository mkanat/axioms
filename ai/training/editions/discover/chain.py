"""Trace a selected downstream result and re-discover its links after omissions."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.editions.discover.audit_training import qualifies
from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import OUT, PRIMARY, compile_study, source
from ai.training.editions.discover.measure import broad, cards
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule, importance

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.discover.bridges import Pairs
    from ai.training.editions.discover.common import Pair, Words

TRAIN = OUT / PRIMARY / "train"
TEST = TRAIN.parent / "test" / "full"
CHECK = OUT / "chain"
EARLY = (("true", "truth"), ("tongues", "tongue"), ("say", "speak"))
LATER = ("neighbour", "friend")
# Original test row. The others are positions in independently sorted training files.
JOB = 1616
JER4, JER5 = 14978, 11366
CORRECT, RIVAL = 2106, 12085


def contrasts() -> None:
    """List both directions of the post-study screen, retaining all ties."""
    refs = cards(PRIMARY, "test", "full")
    methods = (
        "literal",
        "edge",
        "unused",
        "divide",
        "again",
        "third",
        "topic_either",
        "gap_either",
    )
    ledger = {m: ranks(TEST / (m + ".ranks"), refs) for m in methods}
    with (CHECK / "changes.tsv").open("w", encoding="ascii") as f:
        print(
            "row",
            "clear",
            *(name + "_" + k for name in methods for k in ("ahead", "equal")),
            sep="\t",
            file=f,
        )
        for i, r in enumerate(refs):
            correct = ledger["again"][i].top() == 1
            if all((ledger[m][i].top() == 1) != correct for m in methods[1:4]):
                print(
                    r.row,
                    int(r.clear),
                    *(
                        n
                        for m in methods
                        for n in (ledger[m][i].ahead, ledger[m][i].equal)
                    ),
                    sep="\t",
                    file=f,
                )


def removals(excluded: set[str]) -> Iterator[tuple[Pair, ...]]:
    """Compare to a link with equal support and nearest combined exposures."""
    profile: dict[Pair, tuple[int, int]] = {}
    for line in (TRAIN / "first.counts").read_text(encoding="utf-8").splitlines():
        x, y, a, b, flag, _, _, n, *_ = line.split()
        if flag == "1":
            profile[(x, y)] = int(n), int(a) + int(b)
    yield ()
    for pair in EARLY:
        yield (pair,)
        hits, size = profile[pair]
        _, control = min(
            (abs(e - size), xy)
            for xy, (h, e) in profile.items()
            if h == hits and xy[0] not in excluded
        )
        yield (control,)


def rediscover(command: Path, removed: tuple[Pair, ...]) -> Path:
    """Repeat the original second round, first verifying a byte-identical replay."""
    dest = CHECK / ("-".join(removed[0]) if removed else "none")
    dest.mkdir(exist_ok=True)
    subprocess.run(
        [
            command,
            TRAIN / "bbe.txt",
            TRAIN / "ylt.txt",
            TRAIN / "edge.words",
            dest,
            *(w for pair in removed for w in pair),
        ],
        check=True,
    )
    if not removed:
        for name in ("again.words", "second.rows", "second.counts"):
            if (TRAIN / name).read_bytes() != (dest / name).read_bytes():
                raise ValueError(f"Original training result changed at {name}")
    return dest


@dataclass
class Case:
    """One query against every candidate. The score depends only on its own words."""

    query: Words
    offers: list[Words]
    answer: int
    weights: tuple[dict[str, int], int]

    def rank(self, links: Pairs) -> tuple[int, int]:
        """Return the number strictly ahead and the size of the reference tie."""
        rule = Rule("changed", links, *self.weights)
        gold = rule.compare(self.query, self.offers[self.answer])
        ahead = equal = 0
        for y in self.offers:
            other = rule.compare(self.query, y)
            diff = other.score * gold.total - gold.score * other.total
            ahead += diff > 0
            equal += diff == 0
        return ahead, equal

    def single(self, edge: Pairs) -> None:
        """Change just the later link at the point of use."""
        again = read(TRAIN / "again.words")
        variants: dict[str, Pairs] = {
            "literal": set(),
            "literal_plus": {LATER},
            "edge": edge,
            "edge_plus": edge | {LATER},
            "again": again,
            "again_minus": again - {LATER},
        }
        with (CHECK / "single.tsv").open("w", encoding="ascii") as f:
            print("rule", "ahead", "equal", sep="\t", file=f)
            for name, links in variants.items():
                print(name, *self.rank(links), sep="\t", file=f)


def run() -> None:
    """All intervention choices were made after inspection of the original results."""
    CHECK.mkdir(exist_ok=True)
    contrasts()
    a, b = source(TRAIN, PRIMARY)
    x, y = source(TEST, PRIMARY)
    i, answer = next(
        (i, r.right)
        for i, r in enumerate(cards(PRIMARY, "test", "full"))
        if r.row == JOB
    )
    test = Case(x[i], y, answer, importance(a, b))
    edge = read(TRAIN / "edge.words")
    test.single(edge)
    command = compile_study("audit_chain")
    common = broad("bbe", "ylt")
    with (CHECK / "chain.tsv").open("w", encoding="ascii") as f:
        print(
            "removed eligible target rival chosen links has_new ahead equal restored_ahead restored_equal".replace(
                " ", "\t"
            ),
            file=f,
        )
        for removed in removals(set(a[JER4] + a[JER5] + x[i])):
            dest = rediscover(command, removed)
            links = read(dest / "again.words")
            rule = Rule("edge", edge - set(removed), *test.weights)
            chosen = next(
                (v for u, v, _ in associations(dest / "second.rows") if u == JER5), -1
            )
            print(
                "-".join(removed[0]) if removed else "none",
                int(qualifies(a[JER5], b[CORRECT], rule, common)),
                rule.compare(a[JER5], b[CORRECT]).score,
                rule.compare(a[JER5], b[RIVAL]).score,
                chosen,
                len(links),
                int(LATER in links),
                *test.rank(links),
                *test.rank(links | {LATER}),
                sep="\t",
                file=f,
                flush=True,
            )


if __name__ == "__main__":
    run()
