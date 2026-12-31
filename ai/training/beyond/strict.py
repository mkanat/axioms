"""Check isolated endings and subject favorable readings to a stricter audit."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.beyond import order, score
from ai.training.beyond.judge import groups, readings
from ai.training.beyond.recheck import singles
from ai.training.beyond.score import changed, question, register
from ai.training.beyond.study import PAIRED, PANELS
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from ai.training.beyond.judge import Displays, Grouped
    from ai.training.beyond.score import Rows, Scores
    from ai.training.beyond.study import Record

PASS = ("11111", "11111")


def accepted(values: Displays, marks: Scores) -> Displays:
    """Combine all unanimous passes with the same number of other displays."""
    passed = {k for k, v in marks.items() if v == PASS}
    others = sorted(values.keys() - passed, key=lambda k: key("sensitivity" + k))
    return {k: values[k] for k in passed.union(others[: len(passed)])}


def subsets(items: Rows) -> Grouped:
    """Mix original and order passes and keep one opening per reader."""
    original = score.displays()[0]
    current = {key(r.display): r.display for g in items.values() for r in g if r.second}
    result: Grouped = defaultdict(dict)
    for name, values in (("whole", original), ("order-whole", current)):
        marks = score.ratings(name, values)
        for text in accepted(values, marks).values():
            register(result[text.split("\t")[0]], text)
    return result


def isolated(records: Rows) -> Grouped:
    """Give a reader at most one ending from a frame across all orders and arms."""
    result: Grouped = defaultdict(dict)
    for arm, group in records.items():
        for a, b in zip(group[::2], group[1::2], strict=True):
            if not question(a, b).text:
                continue
            for probe in singles(arm, (a, b)):
                register(result[a.case.rsplit("/", 2)[0]], probe.text)
    return result


def screen(records: list[Record], pair: Scores, confirmed: set[str]) -> Counter[str]:
    """Count whole-passage and joint successes after the additional review."""
    counts: Counter[str] = Counter()
    counts["n"] = len(records)
    counts["whole"] = sum(key(r.display) in confirmed for r in records)
    if pair:
        for a, b in zip(records[::2], records[1::2], strict=True):
            text, answer = question(a, b)
            if text and pair[key(text)] == (answer, answer):
                counts["with pair"] += sum(key(r.display) in confirmed for r in (a, b))
    return counts


def identify(
    group: list[Record], marks: Scores, whole: Scores, confirmed: set[str]
) -> Counter[str]:
    """Recover one ending, splitting on which opening word supplied the origin."""
    counts: Counter[str] = Counter()
    for a, b in zip(group[::2], group[1::2], strict=True):
        if not question(a, b).text:
            continue
        for word, probe in zip(changed(a, b), singles("", (a, b)), strict=True):
            (item,) = probe.sources
            named = "chosen" if item.x == word else "other"
            u, v = marks[key(probe.text)]
            status = (
                "right"
                if u == v == probe.correct
                else "wrong"
                if u == v != "?"
                else "?"
            )
            counts["shown"] += 1
            counts[status] += 1
            counts[named] += 1
            counts[f"{named} {status}"] += 1
            counts["screened"] += not probe.close
            if status == "right":
                counts["screened right"] += not probe.close
                counts["whole"] += whole[key(item.display)] == PASS
                counts["strict"] += key(item.display) in confirmed
    return counts


def report(records: Rows, strict: Scores, single: Scores) -> None:
    """Keep original labels fixed and count how many endure two more checks."""
    first, tests = score.displays()
    initial = score.ratings("whole", first)
    paired = score.ratings("match", tests)
    passages, questions = groups(records)
    full = readings("whole", passages, blind=False)
    match = readings("match", questions, blind=False)
    confirmed = {k for k, v in strict.items() if v == ("Y", "Y")}
    for name, marks in (("prior", initial), ("order", full)):
        print(
            name,
            Counter((marks[k] == PASS, k in confirmed) for k in marks if k in strict),
        )
    confirmed.intersection_update(k for k, v in (initial | full).items() if v == PASS)
    for panel in PANELS:
        for arm, group in score.rows(panel).items():
            print(
                panel,
                arm,
                dict(screen(group, paired if panel in PAIRED else {}, confirmed)),
            )
    for arm, group in records.items():
        print("order", arm, dict(screen(group, match, confirmed)))
        print("single", arm, dict(identify(group, single, full, confirmed)))
        for part in (*order.ORDERS, *order.AUTHORS):
            subset = [r for r in group if part in r.case.split("/")]
            print(part, arm, dict(identify(subset, single, full, confirmed)))


def main(*, blind: bool) -> None:
    """Read independent responses by exact display and report all exclusions."""
    items = order.rows()
    strict = readings("strict", subsets(items), blind=blind, n=6)
    single = readings("single", isolated(items), blind=blind, n=16)
    if not blind:
        report(items, strict, single)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    main(blind=parser.parse_args().blind)
