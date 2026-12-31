"""Read intended replacements independently of the other passages in each book."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import OUT, read
from ai.training.parallel.revision.errata.frequency import counts
from ai.training.parallel.revision.errata.run import (
    Evidence,
    Trial,
    compare,
    score,
)

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.errata.collect import Mention

HERE = Path(__file__).parent
PACKETS = OUT / "blind"
type Group = tuple[int, int]


class Excerpt(NamedTuple):
    """A display preserves the order of the two words in the notice."""

    row: Mention
    group: Group
    text: str

    def label(self) -> str:
        """Require the same underlying text and the same numbered occurrence."""
        return digest(f"{self.row.book}/{self.row.row}/{self.row.cut}/{self.text}")


def digest(text: str) -> str:
    """Use no features of the predicted positions to order a packet."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def sample(learned: Evidence) -> list[Excerpt]:
    """Keep fixed strata of visible evidence and matched whole phrases."""
    pool: dict[Group, list[Mention]] = defaultdict(list)
    known: set[tuple[str, str, Row]] = set()
    for q in read("check"):
        key = (q.x, q.y, q.bridge)
        if (
            key in known
            or frozenset((q.x, q.y)) in learned.seen
            or not all(w.isalpha() for w in q.bridge)
        ):
            continue
        known.add(key)
        pool[(q.seen, learned.predict(q.bridge)["whole"])].append(q)
    results = []
    for group, rows in sorted(pool.items()):
        subset = sorted(rows, key=lambda q: digest("read" + q.line()))[:48]
        print(group, len(rows), len(subset), len({q.book for q in subset}))
        for q in subset:
            words = (
                (DEST / "parts" / q.book)
                .read_text(encoding="utf-8")
                .splitlines()[q.row]
                .split()
            )
            i, j = q.cut + 1, q.cut + 4 + len(q.bridge)
            if (words[i], words[j]) != (q.x, q.y):
                raise ValueError("Lost the quoted words")
            words[i] = f"[[{q.x}]]"
            words[j] = f"[[{q.y}]]"
            results.append(Excerpt(q, group, " ".join(words[max(0, i - 22) : j + 23])))
    if len(results) != 552 or len({e.label() for e in results}) != 552:
        raise ValueError("Wrong number of blind items")
    return results


def packets(items: list[Excerpt], *, gather: bool) -> None:
    """Prepare shuffled displays, or collect their two independent codes."""
    PACKETS.mkdir(parents=True, exist_ok=True)
    pairs: dict[str, list[str]] = defaultdict(list)
    for team in ("a", "b"):
        sequence = sorted(items, key=lambda e: digest(team + e.label()))
        for pos in range(8):
            group = sequence[pos::8]
            name = f"{team}{pos}"
            data = "".join(f"{i:02d} {q.text}\n" for i, q in enumerate(group, 1))
            path = PACKETS / f"{name}.txt"
            if gather:
                if path.read_text(encoding="utf-8") != data:
                    raise ValueError("Edited display")
                labels = "".join(
                    path.with_suffix(".ratings").read_text(encoding="utf-8").split()
                )
                if len(labels) != 69 or set(labels) - set("FSNU"):
                    raise ValueError(f"Invalid ratings {name}")
                for item, mark in zip(group, labels, strict=True):
                    pairs[item.label()].append(mark)
            else:
                path.write_text(data, encoding="utf-8")
    if gather:
        with (HERE / "grades.tsv").open("w", encoding="utf-8") as f:
            for uid, (a, b) in sorted(pairs.items()):
                print(uid, a, b, sep="\t", file=f)


def review(items: list[Excerpt], learned: Evidence) -> None:
    """Evaluate the reading of each direction and whether it predicts the book."""
    with (HERE / "grades.tsv").open(encoding="utf-8") as f:
        grades = {uid: a + b for uid, a, b in (line.split() for line in f)}
    if set(grades) != {q.label() for q in items}:
        raise ValueError("Unexpected display")
    freq = counts({w for e in items for w in (e.row.x, e.row.y)})
    parts: dict[str, list[Trial]] = defaultdict(list)
    known: dict[Group, Counter[str]] = defaultdict(Counter)
    for e in items:
        mark = grades[e.label()]
        known[e.group][mark] += 1
        if mark not in {"FF", "SS"}:
            continue
        before = e.row
        q = before._replace(seen=1 if mark == "FF" else 2)
        a, b = freq[q.x], freq[q.y]
        guesses = {**learned.predict(q.bridge), "frequent": compare(a, b)}
        check = Trial(q, guesses, min(a, b), max(a, b), seen=False)
        parts["overall"].append(check)
        if before.seen in {1, 2}:
            parts["one"].append(check)
            if before.seen != q.seen:
                parts["did not follow"].append(check)
                print("Differs", before.book, before.x, before.y, before.bridge)
        else:
            parts["both or neither"].append(check)
        if q.bridge not in learned.full:
            parts["unseen"].append(check)
    print(len(items), len({q.row.book for q in items}), Counter(grades.values()))
    for k, v in sorted(known.items()):
        print(k, sorted(v.items()))
    for name, rows in parts.items():
        score(name, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode", nargs="?", choices=("make", "gather", "review"), default="review"
    )
    args = parser.parse_args()
    knowledge = Evidence(read("learn"))
    subjects = sample(knowledge)
    if args.mode == "review":
        review(subjects, knowledge)
    else:
        packets(subjects, gather=args.mode == "gather")
