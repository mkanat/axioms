"""Run the transfer study on all document panels."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from functools import cache
from hashlib import sha256
from itertools import chain
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct import similarity
from ai.training.voynich.construct.conditional import corpus
from ai.training.voynich.construct.score import save

from .align import Stage, compare, counts, exchange
from .books import PARTS, batches
from .exam import TRANSITIONS, choices, evaluate, novel, separate

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Rows
    from ai.training.voynich.construct.score import Values

    from .align import Links, Scores

OUT = Path(__file__).parent
dictionary = cache(similarity.dictionary)


def split(docs: corpus.Docs) -> tuple[Rows, Rows]:
    """Alternate hash-ordered documents, leaving foldout pages together."""
    halves: tuple[Rows, Rows] = ([], [])

    def group(doc: str) -> str:
        return "f85" if doc in {"f85", "f86", "fRos"} else doc

    names = sorted(
        {group(doc) for doc in docs}, key=lambda d: sha256(d.encode()).digest()
    )
    index = {name: i % 2 for i, name in enumerate(names)}
    for name, doc in docs.items():
        halves[index[group(name)]].extend(doc)
    return halves


@dataclass
class Reports:
    """Aggregate records only, plus the token pairs actually licensed for use."""

    sample: str
    panel: str
    checks: list[Values] = field(default_factory=list)
    links: list[Values] = field(default_factory=list)
    evidence: list[Values] = field(default_factory=list)
    scores: list[Values] = field(default_factory=list)

    def license(self, name: str, stage: Stage, anchors: Links) -> Links:
        """Keep the three preliminary counts and every surviving pair."""
        found, sizes = stage.qualify(anchors)
        self.checks.append(
            (self.sample, self.panel, name, len(stage.groups), *sizes, len(found) // 2)
        )
        for x, y in sorted(found.items()):
            if x < y:
                self.links.append((self.sample, self.panel, name, x, y))
        return found

    def freeze(
        self, name: str, stage: Stage, arms: dict[str, Links]
    ) -> dict[str, Scores]:
        """Score placements before the held relationships or noun lists are read."""
        result: dict[str, Scores] = {"separate": separate(stage.groups)}
        existing: dict[tuple[tuple[str, str], ...], str] = {}
        for arm, anchors in arms.items():
            key = tuple(sorted(anchors.items()))
            if key in existing:
                other = existing[key]
                result[arm] = result[other]
                result[arm + "_one"] = result[other + "_one"]
                last = next(row for row in self.evidence if row[2:4] == (name, other))
                self.evidence.append((*last[:3], arm, *last[4:]))
                continue
            existing[key] = arm
            scores = compare(stage.groups, anchors)
            result.setdefault("literal", scores.literal)
            result[arm] = scores.full if scores.extra["pairs"] else result["literal"]
            result[arm + "_one"] = scores.single if scores.extra["two"] else result[arm]
            self.evidence.append(
                (
                    self.sample,
                    self.panel,
                    name,
                    arm,
                    len(anchors) // 2,
                    scores.extra["pairs"],
                    scores.extra["one"],
                    scores.extra["two"],
                )
            )
        return result

    def grade(
        self,
        name: str,
        stage: Stage,
        methods: dict[str, Scores],
        train: Rows,
        held: Rows,
    ) -> None:
        """Keep all nine paired outcomes, including unchanged errors and ties."""
        contrasts = [
            ("literal", "separate"),
            ("literal", "A"),
            ("A_one", "A"),
            ("exchanged", "A"),
        ]
        if name == "C":
            contrasts.extend(
                [
                    ("A", "AB"),
                    ("AB_literal", "AB"),
                    ("AB_one", "AB"),
                    ("AB_exchanged", "AB"),
                ]
            )
        pool = set(stage.groups)
        tests = {"fresh": novel(train, held, pool)}
        if self.sample not in {"eva", "joined"}:
            tests.update({kind: dictionary()[kind] for kind in ("close", "first")})
        for test, labels in tests.items():
            questions = choices(
                stage, labels, counts(held) if test == "fresh" else Counter()
            )
            for x, y, row in evaluate(questions, methods, contrasts):
                self.scores.append((self.sample, self.panel, name, test, x, y, *row))


def run(key: tuple[str, str]) -> Reports:
    """Learn in chronological order and evaluate on the outer withheld panel."""
    sample, panel = key

    def source(i: int) -> corpus.Docs:
        return corpus.load(sample, panel[0] + str((int(panel[1]) + i) % 5))[1]

    return study(
        key,
        (corpus.rows(source(1)), corpus.rows(source(2))),
        split(source(3)),
        corpus.rows(source(4)),
        corpus.rows(source(0)),
    )


def study(
    key: tuple[str, str],
    initial: tuple[Rows, Rows],
    middle: tuple[Rows, Rows],
    last: Rows,
    held: Rows,
) -> Reports:
    """Run identical tests on a single disjoint partition."""
    report = Reports(*key)
    a = Stage.build(initial, set())
    anchors = report.license("A", a, {})
    control = exchange(anchors, a.frequency)
    b = Stage.build(middle, set(anchors))
    direct = report.license("B_literal", b, {})
    replay = report.license("B", b, anchors)
    first = report.freeze("B", b, {"A": anchors, "exchanged": control})
    c = Stage.build((last, []), set(anchors) | set(direct) | set(replay))
    second = report.freeze(
        "C",
        c,
        {
            "A": anchors,
            "exchanged": control,
            "AB": anchors | replay,
            "AB_literal": anchors | direct,
            "AB_exchanged": control | exchange(replay, b.frequency),
        },
    )
    train = initial[0] + initial[1] + middle[0] + middle[1] + last
    report.grade("B", b, first, train, held)
    report.grade("C", c, second, train, held)
    print(*key, "complete", flush=True)
    return report


def main() -> None:
    """Write reports in deterministic source order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    args = parser.parse_args()
    reports: list[Reports] = []
    prefix = ""
    if args.books:
        prefix = "books-"
        source = batches()
        inventory: list[Values] = []
        for panel in ("p0", "p1", "p2"):
            batch = []
            for name in PARTS:
                rows, sizes = next(source)
                inventory.append((panel, name, *sizes))
                batch.append(rows)
            a, b, c, d, e, f = batch
            reports.append(study(("books", panel), (a, b), (c, d), e, f))
        save(OUT / "books.tsv", "panel part first last books rows tokens", inventory)
    else:
        with ProcessPoolExecutor(
            max_workers=3, mp_context=get_context("spawn")
        ) as pool:
            reports = list(pool.map(run, corpus.keys()))
    save(
        OUT / f"{prefix}checks.tsv",
        "sample panel source candidates pooled half1 half2 unanimous",
        chain.from_iterable(r.checks for r in reports),
    )
    save(
        OUT / f"{prefix}links.tsv",
        "sample panel source x y",
        chain.from_iterable(r.links for r in reports),
    )
    save(
        OUT / f"{prefix}evidence.tsv",
        "sample panel stage arm links pairs one two",
        chain.from_iterable(r.evidence for r in reports),
    )
    save(
        OUT / f"{prefix}scores.tsv",
        "sample panel stage test before after " + TRANSITIONS,
        chain.from_iterable(r.scores for r in reports),
    )


if __name__ == "__main__":
    main()
