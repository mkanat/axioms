"""Grade individual sentence readings and the continuity of complete passages."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.ambiguous.openings import (
    FOLDER,
    PANELS,
    openings,
    prepare,
    question,
    read,
    valid,
)
from ai.training.ambiguous.positions import ARMS
from ai.training.ambiguous.repeat import ARMS as REPLICATION
from ai.training.ambiguous.run import RULES, prompts
from ai.training.beyond.judge import batches
from ai.training.beyond.score import register
from ai.training.beyond.study import Record
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from ai.training.ambiguous.openings import Displays, Opening, Scores
    from ai.training.beyond.judge import Grouped
    from ai.training.beyond.score import Rows


def rows(
    items: list[Opening], *, positions: bool = False, repeat: bool = False
) -> Rows:
    """Verify all attempted cells and the cues and origins recorded for them."""
    groups: Rows = defaultdict(list)
    methods = REPLICATION if repeat else (ARMS if positions else RULES)
    prefix = "new-" if repeat else ("positions-" if positions else "")
    for panel in PANELS:
        path = FOLDER / (prefix + panel + ".tsv.out")
        lines = iter(path.read_text(encoding="utf-8").splitlines())
        for q, other in prompts([i for i in items if i.case.startswith(panel + "/")]):
            for arm in methods:
                r = Record(*next(lines).split("\t"))
                cue = other if arm == "displaced" else q.cue
                if (r.case, r.method, r.prompt, r.x, r.y) != (
                    q.case,
                    arm,
                    q.text,
                    q.x,
                    cue,
                ):
                    raise ValueError("Mismatched opening or origin")
                if (
                    q.cue in (r.first + " " + r.second).split()
                    or q.x in r.second.split()
                ):
                    raise ValueError("Unexpected repeated noun or cue")
                if r.first and r.first.split().count(q.x) != 1:
                    raise ValueError("Wrong number of noun appearances")
                if arm == "shift" and r.first != groups["shared"][-1].first:
                    raise ValueError("Changed first sentence in direct cue control")
                groups[arm].append(r)
        if next(lines, None) is not None:
            raise ValueError("Unexpected ledger row")
    return groups


def displays(
    items: list[Opening],
    groups: Rows,
    previous: dict[str, list[Displays]] | None = None,
) -> dict[str, list[Displays]]:
    """Give a reader one version at most for a particular ambiguous word."""
    tasks: dict[str, Grouped] = {
        name: defaultdict(dict) for name in ("first", "second", "passages")
    }
    for group in groups.values():
        for i, r in zip(items, group, strict=True):
            if r.first:
                register(tasks["first"][i.x], question(i, r.first)[0])
            if r.second:
                register(tasks["second"][i.x], question(i, r.second)[0])
                register(tasks["passages"][i.x], r.display)
    if previous:
        for name, grouped in tasks.items():
            seen = {k for batch in previous[name] for k in batch}
            for batch in grouped.values():
                for k in seen.intersection(batch):
                    del batch[k]
    return {
        name: batches(grouped, n=max(map(len, grouped.values())))
        for name, grouped in tasks.items()
    }


class Status(NamedTuple):
    """One independent interpretation relative to the author's chosen meaning."""

    reading: str
    clean: bool


def interpret(
    item: Opening, other: Opening, text: str, grades: Scores, *, later: bool
) -> Status:
    """Evaluate each reading separately, even for identical outputs."""
    if not text:
        return Status("missing", clean=False)
    display, answer = question(item, text)
    a, b = grades[key(display)]
    label = "right" if a == b == answer else ("wrong" if a == b != "?" else "unclear")
    withheld = {item.cue, other.cue}
    if later:
        withheld.add(item.x)
    clean = not {w[:4] for w in withheld}.intersection(w[:4] for w in text.split())
    return Status(label, clean)


def wording(
    items: list[Opening], records: list[Record], grades: Scores, *, later: bool
) -> Counter[str]:
    """Separate attrition, identical outputs and identification of both senses."""
    counts: Counter[str] = Counter()
    for j in range(0, len(items), 2):
        status = []
        texts = []
        for k in (j, j + 1):
            r = records[k]
            text = r.second if later else r.first
            result = interpret(items[k], items[k ^ 1], text, grades, later=later)
            status.append(result)
            texts.append(text)
            counts[result.reading] += 1
            counts["clean"] += result.clean
            counts["clean right"] += result.clean and result.reading == "right"
            counts["other cue"] += items[k ^ 1].cue in text.split()
        if not all(texts):
            counts["incomplete pair"] += 1
        elif texts[0] == texts[1]:
            counts["identical"] += 1
        else:
            counts["different"] += 1
            counts["both senses"] += all(z.reading == "right" for z in status)
            counts["both clean"] += all(
                z.reading == "right" and z.clean for z in status
            )
            counts["both wrong"] += all(z.reading == "wrong" for z in status)
    return counts


def complete(
    items: list[Opening], records: list[Record], grades: dict[str, Scores]
) -> Counter[str]:
    """Count individual and simultaneous successes under the four judgments."""
    counts: Counter[str] = Counter()
    recovered: set[int] = set()
    joint: set[int] = set()
    linked: set[int] = set()
    for j, r in enumerate(records):
        counts["n"] += 1
        counts["first"] += bool(r.first)
        if not r.second:
            continue
        counts["both written"] += 1
        a, b = grades["passages"][key(r.display)]
        counts["S1 readable"] += a[0] == b[0] == "1"
        counts["S2 readable"] += a[1] == b[1] == "1"
        counts["both readable"] += a[:2] == b[:2] == "11"
        counts["S1 continues"] += a[2] == b[2] == "1"
        counts["S2 continues"] += a[3] == b[3] == "1"
        approved = a == b == "11111"
        counts["whole"] += approved
        one = interpret(items[j], items[j ^ 1], r.first, grades["first"], later=False)
        two = interpret(items[j], items[j ^ 1], r.second, grades["second"], later=True)
        counts["S1 right readable"] += one.reading == "right" and a[0] == b[0] == "1"
        if one.reading == "right" and a[2] == b[2] == "1":
            linked.add(j)
            counts["S1 right continues"] += 1
        counts["S2 right continues"] += two.reading == "right" and a[3] == b[3] == "1"
        counts["S2 and whole"] += approved and two.reading == "right"
        if one.reading == two.reading == "right":
            recovered.add(j)
            if approved:
                joint.add(j)
            counts["both meanings"] += 1
            counts["joint"] += approved
            counts["clean joint"] += approved and one.clean and two.clean
    counts["both senses both stages"] = sum(
        j + 1 in recovered for j in recovered if not j % 2
    )
    counts["joint pairs"] = sum(j + 1 in joint for j in joint if not j % 2)
    counts["S1 right continues pairs"] = sum(
        j + 1 in linked for j in linked if not j % 2
    )
    return counts


def contrast(
    items: list[Opening],
    left: list[Record],
    right: list[Record],
    grades: Scores,
    *,
    later: bool,
) -> Counter[str]:
    """Compare two arms only where both wrote the requested sentence."""
    counts: Counter[str] = Counter()
    for j, (a, b) in enumerate(zip(left, right, strict=True)):
        u, v = (a.second, b.second) if later else (a.first, b.first)
        if not u or not v:
            continue
        p, q = (
            interpret(items[j], items[j ^ 1], t, grades, later=later) for t in (u, v)
        )
        counts["shared"] += 1
        counts["identical"] += u == v
        counts["gained"] += p.reading == "right" and q.reading != "right"
        counts["lost"] += q.reading == "right" and p.reading != "right"
    return counts


def earlier_additions() -> set[str]:
    """Collect both sentences across all primary and exploratory comparisons."""
    items = openings()
    return {
        text
        for arms in (rows(items), rows(items, positions=True))
        for records in arms.values()
        for r in records
        for text in (r.first, r.second)
        if text
    }


def transfer(items: list[Opening], groups: Rows, grades: Scores) -> Counter[str]:
    """Trace changes in both pieces of S1 and in the subsequent sentence."""
    counts: Counter[str] = Counter()
    for j, (a, b) in enumerate(
        zip(groups["together"], groups["flexible"], strict=True)
    ):
        if not a.second or not b.second:
            continue
        first_a, tail_a = a.first.split(" , and ")
        first_b, tail_b = b.first.split(" , and ")
        old, new = (
            interpret(items[j], items[j ^ 1], r.first, grades, later=False).reading
            for r in (a, b)
        )
        counts["common"] += 1
        counts["A changed"] += first_a != first_b
        counts["B changed"] += tail_a != tail_b
        counts["S2 changed"] += a.second != b.second
        counts["B fixed S2 changed"] += tail_a == tail_b and a.second != b.second
        if new == "right" and old != "right":
            counts["S1 gain"] += 1
            counts["S1 gain same B"] += tail_a == tail_b
            counts["S1 gain same S2"] += a.second == b.second
    return counts


def common(items: list[Opening], groups: Rows, grades: dict[str, Scores]) -> None:
    """Check common coverage and entire nouns with no previously seen text."""
    seen = earlier_additions()
    dropped = {
        r.x for g in groups.values() for r in g if r.first in seen or r.second in seen
    }
    print("dropping reused nouns", sorted(dropped))
    for group, keep in (
        (
            "common",
            [j for j in range(len(items)) if all(g[j].second for g in groups.values())],
        ),
        ("fresh", [j for j, item in enumerate(items) if item.x not in dropped]),
    ):
        for name, records in groups.items():
            success: Counter[str] = Counter()
            for j in keep:
                for task in ("first", "second"):
                    text = records[j].first if task == "first" else records[j].second
                    vote = interpret(
                        items[j],
                        items[j ^ 1],
                        text,
                        grades[task],
                        later=task == "second",
                    )
                    success[task] += vote.reading == "right"
            print(group, name, len(keep), dict(success))


def report(
    items: list[Opening],
    groups: Rows,
    grades: dict[str, Scores],
    *,
    repeat: bool = False,
) -> None:
    """Keep all attempts, checks for overlap and the three replication panels."""
    accepted = valid(items, repeat=repeat)
    print("validated", len(accepted))
    keep = [
        j
        for j, item in enumerate(items)
        if item.case in accepted and items[j ^ 1].case in accepted
    ]
    for rule, records in groups.items():
        for task in ("first", "second"):
            print(
                rule,
                task,
                dict(wording(items, records, grades[task], later=task == "second")),
            )
        print(rule, "total", dict(complete(items, records, grades)))
        if repeat:
            print(
                rule,
                "validated S1",
                dict(
                    wording(
                        [items[j] for j in keep],
                        [records[j] for j in keep],
                        grades["first"],
                        later=False,
                    )
                ),
            )
        print(
            rule,
            "validated pairs",
            dict(
                complete([items[j] for j in keep], [records[j] for j in keep], grades)
            ),
        )
        for panel in PANELS:
            subset = [i for i in items if i.case.startswith(panel + "/")]
            sample = [r for r in records if r.case.startswith(panel + "/")]
            print(
                rule,
                panel,
                [
                    wording(subset, sample, grades[t], later=t == "second")["right"]
                    for t in ("first", "second")
                ],
                dict(complete(subset, sample, grades)),
            )
    pairs = (
        ("shared", "cue"),
        ("shared", "noun"),
        ("shared", "displaced"),
        ("together", "shared"),
        ("together", "cue"),
        ("together", "noun"),
        ("shift", "shared"),
        ("shift", "together"),
    )
    if "flexible" in groups:
        print("transfer", dict(transfer(items, groups, grades["first"])))
    if repeat:
        common(items, groups, grades)
        pairs = tuple(("flexible", arm) for arm in REPLICATION if arm != "flexible")
    elif "switch" in groups:
        pairs = (
            ("flexible", "together"),
            ("anchored", "flexible"),
            ("anchored", "together"),
            ("switch", "together"),
            ("switch", "shift"),
        )
    for a, b in pairs:
        for task in ("first", "second"):
            print(
                a,
                "vs",
                b,
                task,
                dict(
                    contrast(
                        items,
                        groups[a],
                        groups[b],
                        grades[task],
                        later=task == "second",
                    )
                ),
            )


def main(*, blind: bool, positions: bool = False, repeat: bool = False) -> None:
    """Freeze anonymous displays before reading decisions."""
    items = openings(repeat=repeat)
    groups = rows(items, repeat=repeat)
    tasks = displays(items, groups)
    if positions:
        extra = rows(items, positions=True)
        if [r.first for r in groups["together"]] != [r.first for r in extra["switch"]]:
            raise ValueError("Changed first sentence when switching origins")
        groups = {"together": groups["together"], "shift": groups["shift"], **extra}
        fresh = displays(items, extra, tasks)
    else:
        fresh = tasks
    prefix = "new-" if repeat else ""
    if blind:
        for name, parts in fresh.items():
            prepare(("extra-" if positions else prefix) + name, parts)
        return
    grades = {name: read(prefix + name, parts) for name, parts in tasks.items()}
    if positions:
        for name, parts in fresh.items():
            grades[name].update(read("extra-" + name, parts))
    report(items, groups, grades, repeat=repeat)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--positions", action="store_true")
    mode.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    main(blind=args.blind, positions=args.positions, repeat=args.repeat)
