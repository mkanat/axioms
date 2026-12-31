"""Predeclare an independent expansion and a fresh set of blind validity checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.prompts.labels import Question, Support
from ai.training.prose.prompts.source import (
    ARCHIVE,
    HERE,
    SETS,
    TRIO,
    WORK,
    Item,
    fold,
    key,
    validate_choice,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

LABELS = HERE / "judgments" / "more"
READERS = range(18)
ORDERED = frozenset(
    {
        "order",
        "number3",
        "number4",
        "opposite3",
        "opposite4",
        "request3",
        "request4",
        "sense3",
        "sense4",
    }
)


def items() -> Iterator[Item]:
    """Original pairs remain a separate set throughout."""
    for topic in SETS["choice"]:
        for n in range(1, 5):
            name = topic + str(n)
            file = ARCHIVE / "more" / f"{name}.tsv"
            lines = file.read_text(encoding="utf-8").splitlines()
            if len(lines) != 12:
                raise ValueError(file)
            for i, line in enumerate(lines, 1):
                cells = tuple(line.split("\t"))
                if len(cells) != 4 or not all(x and x == x.strip() for x in cells):
                    raise ValueError((file, i))
                yield Item(name, i, cells)


def check_change(item: Item) -> frozenset[str]:
    """Each pair differs in just one position or swaps just two occupants."""
    a, b, u, v = map(fold, item.fields)
    changed = [(x, y) for x, y in zip(a, b, strict=True) if x != y]
    if item.topic[:-1] == "order" or item.topic in ORDERED:
        if len(changed) != 2 or Counter(a) != Counter(b):
            raise ValueError("swap")
    elif len(changed) != 1:
        raise ValueError("single")
    validate_choice(item._replace(topic=item.topic[:-1]))
    return frozenset((u[0], v[0]))


def validate() -> None:
    """Never filter any valid pair based on readers' reactions."""
    seen: dict[str, set[frozenset[str]]] = defaultdict(set)
    for item in items():
        try:
            pair = check_change(item)
        except ValueError as e:
            raise ValueError(item.key) from e
        if pair in seen[item.topic]:
            raise ValueError((item.key, "duplicate", pair))
        seen[item.topic].add(pair)


def packet(reader: int) -> list[Question]:
    """Each reader sees one side of each of 96 pairs, never the answer."""
    trial = sorted(items(), key=lambda t: key("extra pool", t.key))
    group, index = divmod(reader, 6)
    out = []
    for item in trial[group::3]:
        side = (
            sorted(range(6), key=lambda i, w=item.key: key("extra side", w, i)).index(
                index
            )
            % 2
        )
        opts = [fold(x)[0] for x in item.fields[2:]]
        order = tuple(
            sorted(opts, key=lambda x, w=item.key: key("extra order", w, reader, x))
        )
        display = (
            item.fields[side]
            + "\t"
            + "\t".join(f"{TRIO[i]} {x}" for i, x in enumerate(order))
        )
        out.append(Question(item.key, side, opts[side], order, display))
    return sorted(out, key=lambda q: key("extras", reader, q.family))


def prepare() -> None:
    """Write a single unrelated reader's packet to each file."""
    validate()
    target = WORK / "more"
    target.mkdir(parents=True, exist_ok=True)
    LABELS.mkdir(parents=True, exist_ok=True)
    for i in READERS:
        with (target / f"{i}.tsv").open("w", encoding="utf-8") as f:
            for j, q in enumerate(packet(i), 1):
                print(j, q.display, sep="\t", file=f)


def vote() -> Support:
    """Audit every judgement against the original text."""
    validate()
    counts = Counter[str]()
    grades: dict[tuple[str, int], list[str]] = defaultdict(list)
    for i in READERS:
        chars = "".join((LABELS / f"{i}.txt").read_text(encoding="utf-8").split())
        for c, q in zip(chars, packet(i), strict=True):
            if c in {"A", "B"}:
                v = "correct" if q.order[TRIO.index(c)] == q.target else "other"
            elif c in {"T", "N"}:
                v = c
            else:
                raise ValueError((i, c))
            grades[(q.family, q.index)].append(v)
    seen = Counter[str]()
    supported = set[tuple[str, int]]()
    for prompt, marks in grades.items():
        if len(marks) != 3:
            raise ValueError(prompt)
        counts.update(marks)
        counts["judgments"] += len(marks)
        counts["requests"] += 1
        counts["all readers correct"] += marks.count("correct") == 3
        if marks.count("correct") >= 2:
            supported.add(prompt)
            seen[prompt[0]] += 1
    confirmed = frozenset(k for k, n in seen.items() if n == 2)
    counts["majority correct"] = len(supported)
    counts["families"] = len(grades) // 2
    counts["all requests supported"] = len(confirmed)
    return Support(
        confirmed, frozenset(supported), tuple(f"{k}\t{v}" for k, v in counts.items())
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packets", action="store_true")
    if p.parse_args().packets:
        prepare()
    else:
        result = vote()
        print(*result.checks, sep="\n")
        print("Remaining", sorted({i.key for i in items()} - result.families))
