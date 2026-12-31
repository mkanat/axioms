"""Prepare blind answer checks and recover support for each author's intended target."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.source import HERE, TRIO, WORK, fold, key, rows, validate

if TYPE_CHECKING:
    from collections.abc import Iterator

LABELS = HERE / "judgments" / "labels"
RECORDS = "roster"
PAIRS = "choice"
CHECKS = (PAIRS, RECORDS)
REVIEWERS = range(6)


class Question(NamedTuple):
    """The reader never sees the family, request index or expected answer."""

    family: str
    index: int
    target: str
    order: tuple[str, ...]
    display: str


def questions(kind: str, reader: int) -> list[Question]:
    """Balance versions within a family without showing any reader both."""
    out = []
    for item in rows(kind):
        s = item.fields
        q = sorted(REVIEWERS, key=lambda i, f=item.key: key("label", f, i)).index(
            reader
        )
        w = item.key, reader
        if kind == PAIRS:
            index = q % 2
            desired = [fold(x)[0] for x in s[2:]]
            title = s[index]
        else:
            index = q % 3
            desired = sorted(s[7].split(), key=lambda x, f=w: key("roles", f, x))
            text = s[0].format(**dict(zip(TRIO, desired, strict=True)))
            title = text + "\t" + s[4 + index]
        order = tuple(sorted(desired, key=lambda x, f=w: key("choices", f, x)))
        shown = (
            title
            + "\t"
            + "\t".join(f"{TRIO[k]} {word}" for k, word in enumerate(order))
        )
        out.append(Question(item.key, index, desired[index], order, shown))
    return sorted(out, key=lambda q: key("presentation", kind, reader, q.family))


def packet(kind: str, reader: int) -> str:
    """Keep only the displayed alternatives and the visible passage."""
    return "".join(
        f"{i}\t{q.display}\n" for i, q in enumerate(questions(kind, reader), 1)
    )


def prepare() -> None:
    """No writer, corpus or existing judgments are needed."""
    validate()
    folder = WORK / "labels"
    folder.mkdir(exist_ok=True, parents=True)
    LABELS.mkdir(exist_ok=True, parents=True)
    for k in CHECKS:
        for i in REVIEWERS:
            path = folder / f"{k}-{i}.tsv"
            path.write_text(packet(k, i), encoding="utf-8")


def marks(kind: str, reader: int) -> Iterator[tuple[Question, str]]:
    """Map a blinded verdict back to the option or role chosen."""
    raw = (LABELS / f"{kind}-{reader}.txt").read_text(encoding="utf-8")
    codes = "".join(raw.split())
    for letter, q in zip(codes, questions(kind, reader), strict=True):
        if letter in {"T", "N"}:
            yield q, letter
        elif letter in TRIO:
            if kind == PAIRS:
                yield (
                    q,
                    "correct" if q.order[TRIO.index(letter)] == q.target else "other",
                )
            else:
                # Identify the selected role, which can carry a different
                # spelling for each of the two readers.
                chosen = q.order[TRIO.index(letter)]
                record = fold(q.display.partition("\t")[0])
                labels = sorted(q.order, key=lambda n, t=record: t.index(n.casefold()))
                yield q, str(labels.index(chosen))
        else:
            raise ValueError((reader, letter))


class Support(NamedTuple):
    """Return whole supported families and the supported requests."""

    families: frozenset[str]
    prompts: frozenset[tuple[str, int]]
    checks: tuple[str, ...]


def vote(kind: str) -> Support:
    """Assess agreement without removing an author's item."""
    needed = 2
    versions = 2 if kind == PAIRS else 3
    counts = Counter[str]()
    grades: dict[tuple[str, int], list[str]] = defaultdict(list)
    for i in REVIEWERS:
        for q, label in marks(kind, i):
            grades[(q.family, q.index)].append(label)
    seen = Counter[str]()
    supported = set[tuple[str, int]]()
    for query, answers in grades.items():
        family, index = query
        if len(answers) * versions != 6:
            raise ValueError(query)
        target = "correct" if kind == PAIRS else str(index)
        good = answers.count(target)
        counts["answers"] += len(answers)
        counts["correct"] += good
        counts["both"] += answers.count("T")
        counts["neither"] += answers.count("N")
        counts["requests"] += 1
        counts["all readers agree"] += len(set(answers)) == 1
        counts["all readers correct"] += good == len(answers)
        if good >= needed:
            seen[family] += 1
            supported.add(query)
    confirmed = frozenset(k for k, v in seen.items() if v == versions)
    counts["majority correct"] += len(supported)
    counts["families"] += len(grades) // versions
    counts["all requests supported"] += len(confirmed)
    return Support(
        confirmed, frozenset(supported), tuple(f"{k}\t{v}" for k, v in counts.items())
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packets", action="store_true")
    if p.parse_args().packets:
        prepare()
    else:
        for group in CHECKS:
            result = vote(group)
            print(group, *result.checks, sep="\n")
            print("Remaining", sorted({i.key for i in rows(group)} - result.families))
