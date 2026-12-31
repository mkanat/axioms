"""Check the length, repetition and source support of complete free replies."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.decisions import articles
from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.recurrence.run import OUT, Prompt, invented
from ai.training.simple.write.recurrence.score import save
from ai.training.simple.write.run import path
from ai.training.simple.write.score import validate

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.write.recurrence.run import Text

FIELDS = (
    "n",
    "words",
    "match",
    "pass",
    "limit",
    "premature",
    "late",
    "issued6",
    "eligible6",
    "six",
    "six_gain",
    "six_loss",
    "through",
    "gain",
    "loss",
    "changed",
    "repeat",
    "author_repeat",
    "two",
    "author_two",
    "insert",
    "appeared",
    "outside",
    "outside_cases",
    "outside_number",
    "six_with_insertion",
)


class Draft(NamedTuple):
    """A reply stays separate from the references."""

    words: Text
    stop: str

    def agreement(self, goal: Text) -> int:
        """Count a continuous agreement from the start of the reply."""
        n = 0
        while n < min(len(goal), len(self.words)) and self.words[n] == goal[n]:
            n += 1
        return n

    def through(self, goal: Text) -> bool:
        """Require an exact early End or 36 exact real positions."""
        return self.words == goal[:36] and self.stop == (
            "limit" if len(goal) >= 36 else "end"
        )


def prompts(part: str) -> Iterator[Prompt]:
    """Reconstruct all visible positions without filtering on reply quality."""
    if part == "invented":
        for i, p in enumerate(invented()):
            yield p._replace(i=i)
    else:
        for page, a, t in articles(WORK / f"{part}.questions"):
            for k in (0, 4, 8):
                if k <= len(t):
                    yield Prompt(
                        str(k), page, tuple(a.split()), tuple(t[:k]), tuple(t[k:])
                    )


def drafts(file: Path) -> Iterator[tuple[int, int, str, Draft]]:
    """Require an explicit stop and prohibit passing after the full limit."""
    with file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            d = Draft(tuple(r["words"].split()), r["stop"])
            if (
                d.stop not in {"end", "limit", "pass"}
                or len(d.words) > 36
                or (d.stop == "limit") != (len(d.words) == 36)
            ):
                raise ValueError("Invalid free reply")
            yield int(r["page"]), int(r["cut"]), r["method"], d


def repeats(xs: Text, n: int) -> bool:
    """Detect overlap as well as nonadjacent recurrences."""
    return (
        len(xs) >= n
        and len({xs[i : i + n] for i in range(len(xs) - n + 1)}) < len(xs) - n + 1
    )


def recycled(prefix: Text, words: Text) -> bool:
    """Test if any newly completed pair has already occurred."""
    full = prefix + words
    seen = set(pairwise(prefix))
    for i in range(max(1, len(prefix)), len(full)):
        pair = full[i - 1], full[i]
        if pair in seen:
            return True
        seen.add(pair)
    return False


def count(t: Counter[str], q: Prompt, d: Draft, reference: Draft) -> None:
    """Record external words as a warning only. They can be legitimate."""
    goal = q.ending
    h = d.agreement(goal)
    allowed = set(q.source + q.prefix)
    extra = [w for w in d.words if w not in allowed]
    outside = [w for w in extra if w not in goal]
    correct = d.through(goal)
    old = reference.through(goal)
    r = len(d.words)
    t["n"] += 1
    t["words"] += r
    t["match"] += h
    t["pass"] += d.stop == "pass"
    t["limit"] += d.stop == "limit"
    t["premature"] += d.stop == "end" and r < len(goal)
    t["late"] += len(goal) < 36 and r > len(goal)
    t["issued6"] += r >= 6
    t["eligible6"] += len(goal) >= 6
    t["six"] += h >= 6
    t["six_gain"] += h >= 6 and reference.agreement(goal) < 6
    t["six_loss"] += h < 6 and reference.agreement(goal) >= 6
    t["through"] += correct
    t["gain"] += correct and not old
    t["loss"] += old and not correct
    t["changed"] += d != reference
    t["repeat"] += repeats(d.words, 6)
    t["author_repeat"] += repeats(goal[:36], 6)
    t["two"] += recycled(q.prefix, d.words)
    t["author_two"] += recycled(q.prefix, goal[:36])
    t["insert"] += len(extra)
    t["appeared"] += len(extra) - len(outside)
    t["outside"] += len(outside)
    t["outside_cases"] += bool(outside)
    t["outside_number"] += any(w.isdecimal() for w in outside)
    t["six_with_insertion"] += h >= 6 and any(x not in allowed for x in goal[:6])


def score(part: str) -> None:
    """Verify that neither original response changed during the extension."""
    root = OUT / part
    validate(root)
    methods = path(root, "labels").read_text(encoding="utf-8").split()
    stream = drafts(path(root, "free.tsv"))
    prior = None
    if part != "invented":
        prior = (
            item
            for item in drafts(path(WORK / part, "free.tsv"))
            if item[2] in {"copy", "paired"}
        )
    totals: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for q in prompts(part):
        result = {}
        for m in methods:
            packet = next(stream)
            if packet[:3] != (q.i, len(q.prefix), m):
                raise ValueError("Misordered draft")
            result[m] = packet[3]
            if prior is not None and m in {"copy", "paired"} and next(prior) != packet:
                raise ValueError("Changed original answer")
        for m, d in result.items():
            count(totals[(q.panel, m)], q, d, result["paired"])
    if next(stream, None) or (prior is not None and next(prior, None)):
        raise ValueError("Extra replies")
    save(path(root, "long.tsv"), FIELDS, totals)


def main() -> None:
    """Keep independent articles separate from invented questions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=(*PARTS, "invented"))
    for part in parser.parse_args().parts:
        score(part)


if __name__ == "__main__":
    main()
